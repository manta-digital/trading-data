"""The daily pass stores the indexes after the stock bars (slice 195 D5)."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import nullcontext
from datetime import timedelta
from functools import partial
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock

import httpx
import psycopg
import pytest
from alpaca_minutes_support import emptied_database
from daily_cycle_support import Cycle, Eodhd, open_cycle
from index_step_support import (
    FRIDAY_BEFORE,
    KEPT,
    FakeIndexes,
    Web,
    add_kept_indexes,
    complete,
    pages,
)
from index_support import NO_PAUSE, web
from market_day_support import (
    NIGHT,
    WEEK,
    FakeDays,
    answer_all_before,
    bar,
    read_before,
    stored_days,
)

from manta_trading.constants import CycleGranularity
from manta_trading.data.acquisition.daemon import index_pass
from manta_trading.data.acquisition.daemon.index_pass import make_index_step_fn
from manta_trading.data.acquisition.daemon.runner import Runner, RunnerConfig
from manta_trading.data.acquisition.index_bars.index_step import run_index_step
from manta_trading.data.acquisition.pass_runs import PassRunOutcome
from manta_trading.data.acquisition.quota import QuotaBucket

STOCKS = ("UPP", "DWN")
NOON = NIGHT + timedelta(hours=12)

# One rises every day and the other one falls, as the stored bars do.
BARS = {
    day: {"UPP": bar(close=51 + place), "DWN": bar(close=49 - place)}
    for place, day in enumerate(WEEK)
}

type Pass = Callable[..., MagicMock]


@pytest.fixture
def conn(session_migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    for one in emptied_database(session_migrated_db):
        answer_all_before(one, FRIDAY_BEFORE)
        add_kept_indexes(one)
        read_before(one, *STOCKS)
        yield one


@pytest.fixture
def cycle(
    session_migrated_db: str,
    conn: psycopg.Connection[Any],
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[Cycle]:
    yield from open_cycle(session_migrated_db, monkeypatch)


@pytest.fixture
def daily_pass(
    session_migrated_db: str, cycle: Cycle, monkeypatch: pytest.MonkeyPatch
) -> Pass:
    """One process with ``--daily --stop-when-done``; the recorder of its pass row."""

    def run(
        *,
        eodhd: Eodhd | None = None,
        days: FakeDays | None = None,
        indexes: FakeIndexes | None = None,
        web_pages: Web | None = None,
        now: Any = NIGHT,
        price_check: MagicMock | None = None,
    ) -> MagicMock:
        monkeypatch.setattr(
            index_pass,
            "run_index_step",
            partial(
                run_index_step,
                sources=KEPT,
                transport=httpx.MockTransport(web(web_pages or pages())),
                policy=NO_PAUSE,
            ),
        )
        kinds = indexes or FakeIndexes()
        polygon = SimpleNamespace(
            read=(days or FakeDays(bars=BARS)).read,
            read_indexes=kinds.read_indexes,
            read_currencies=kinds.read_currencies,
        )
        connection, recorder = MagicMock(), MagicMock()
        connection.__enter__.return_value = connection
        # The corporate actions were read today.
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value = (now,)
        runner = Runner(
            RunnerConfig(
                granularities=frozenset({CycleGranularity.DAILY}),
                terminate_when_drained=True,
            ),
            QuotaBucket(now=lambda: 0.0, sleep=lambda _s: None),
            lambda: connection,
            run_daily_cycle=lambda polygon, **kwargs: cycle(
                eodhd or Eodhd(status=500), polygon, **kwargs
            ),
            run_index_step=make_index_step_fn(session_migrated_db),
            run_price_check=price_check,
            open_polygon=lambda: nullcontext(polygon),
            clock=lambda: now,
            sleep=lambda _s: pytest.fail("the process must end"),
            pass_run_recorder=recorder,
        )
        assert runner.start() == 0
        recorder.open.assert_called_once()
        return recorder

    return run


def outcome(recorder: MagicMock) -> tuple[PassRunOutcome, str | None]:
    closed = recorder.close.call_args.kwargs
    return closed["outcome"], closed["detail"]


def test_a_whole_pass_needs_no_index_from_eodhd(
    conn: psycopg.Connection[Any], daily_pass: Pass
) -> None:
    eodhd = Eodhd(status=500)
    assert outcome(daily_pass(eodhd=eodhd))[0] is PassRunOutcome.COMPLETE
    assert eodhd.asked == []
    assert complete(conn) == set(KEPT)


def test_the_indexes_are_read_when_no_stock_is_left(
    conn: psycopg.Connection[Any], daily_pass: Pass
) -> None:
    daily_pass(indexes=FakeIndexes(unpublished=[WEEK[-1]]))
    assert WEEK[-1] not in stored_days(conn, "NDX.INDX")

    days = FakeDays(bars=BARS)
    check = MagicMock()
    recorder = daily_pass(days=days, now=NOON, price_check=check)
    assert days.asked == []
    assert outcome(recorder)[0] is PassRunOutcome.COMPLETE
    assert complete(conn) == set(KEPT)
    check.assert_called_once()


def test_a_failed_index_step_costs_neither_the_stocks_nor_the_checks(
    conn: psycopg.Connection[Any], daily_pass: Pass
) -> None:
    conn.execute(
        "DELETE FROM daily_ohlcv WHERE symbol = 'UPP' AND time > '2026-12-12Z'"
    )
    check = MagicMock()
    dead = pages(VIX=httpx.ConnectError("refused"))
    recorder = daily_pass(web_pages=dead, price_check=check)
    assert outcome(recorder) == (PassRunOutcome.FAILED, "indexes: IndexStepError")
    assert stored_days(conn, "UPP") == [FRIDAY_BEFORE, *WEEK]
    assert complete(conn) == set(KEPT) - {"VIX.INDX"}
    check.assert_called_once()


def test_before_the_cutover_only_the_indexes_are_missing(
    conn: psycopg.Connection[Any], daily_pass: Pass
) -> None:
    conn.execute(
        "DELETE FROM daily_ohlcv WHERE symbol = 'UPP' AND time > '2026-12-12Z'"
    )
    conn.execute(
        "UPDATE acquisition_state SET provider = 'eodhd' WHERE symbol = 'VIX.INDX'"
    )
    check = MagicMock()
    recorder = daily_pass(price_check=check)
    assert outcome(recorder) == (
        PassRunOutcome.FAILED,
        "indexes: IndexesNotCutOverError",
    )
    assert stored_days(conn, "UPP") == [FRIDAY_BEFORE, *WEEK]
    assert complete(conn) == set()
    check.assert_called_once()
