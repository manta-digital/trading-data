"""One daily cycle, two sources: EODHD one by one, Polygon by session (195 D2)."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from contextlib import nullcontext
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time
from functools import partial
from typing import Any, Self
from unittest.mock import MagicMock

import httpx
import psycopg
import pytest
from alpaca_minutes_support import add_instrument, emptied_database
from market_day_support import (
    NIGHT,
    WEEK,
    FakeDays,
    add_gap,
    answer_all_before,
    answered,
    bar,
    gaps,
    let_a_day_pass,
    read_before,
    stored_days,
)

from manta_trading.constants import CycleGranularity
from manta_trading.data.acquisition.daemon import daily
from manta_trading.data.acquisition.daemon.daily import CycleReport, run_daily_cycle
from manta_trading.data.acquisition.daemon.runner import (
    QUOTA_BUCKET_VAR,
    Runner,
    RunnerConfig,
)
from manta_trading.data.acquisition.pass_runs import PassRunOutcome
from manta_trading.data.acquisition.quota import QuotaBucket
from manta_trading.data.adjustment.split_refresh import (
    SplitRefreshReport,
    refresh_symbol,
)
from manta_trading.data.universe.eodhd_classification import EodhdType

MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY = WEEK
KNOWN, NEW, INDEX = "AAPL", "NEWS", "GSPC.INDX"


class Killed(BaseException):
    """The process ends here."""


class Night(datetime):
    """The clock of the pass."""

    @classmethod
    def now(cls, tz: Any = None) -> Self:
        return cls.fromtimestamp(NIGHT.timestamp(), tz)


@dataclass
class Eodhd:
    """EODHD's answers by ticker. An unknown one is a 404."""

    bars: Mapping[str, list[dict[str, Any]]] = field(default_factory=dict)
    splits: Mapping[str, list[dict[str, str]]] = field(default_factory=dict)
    killed_at: str | None = None
    status: int = 200
    asked: list[str] = field(default_factory=list)

    def answer(self, request: httpx.Request) -> httpx.Response:
        _, _api, kind, ticker = request.url.path.split("/")
        self.asked.append(f"{kind} {ticker}")
        if kind == self.killed_at:
            raise Killed
        body = (self.splits if kind == "splits" else self.bars).get(ticker)
        if self.status != httpx.codes.OK:
            return httpx.Response(self.status)
        return httpx.Response(404) if body is None else httpx.Response(200, json=body)


def eod(day: date, volume: int, price: int = 10) -> dict[str, Any]:
    prices = dict.fromkeys(("open", "high", "low", "close"), price)
    return {"date": day.isoformat(), "volume": volume, **prices}


@pytest.fixture
def conn(session_migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    for one in emptied_database(session_migrated_db):
        add_instrument(one, KNOWN)
        read_before(one, KNOWN)
        answer_all_before(one, FRIDAY)
        yield one
        one.execute("DELETE FROM splits WHERE symbol = %s", (NEW,))


type Cycle = Callable[..., CycleReport]


@pytest.fixture
def cycle(
    session_migrated_db: str,
    conn: psycopg.Connection[Any],
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[Cycle]:
    """One cycle over all active symbols with the given sources."""
    settings = MagicMock(timescale_db_url=session_migrated_db, eodhd_api_key="k")
    monkeypatch.setattr(daily, "Settings", lambda: settings)
    monkeypatch.setattr(daily, "datetime", Night)
    monkeypatch.setattr(
        daily,
        "_last_completed_session",
        lambda _conn, _symbol: datetime.combine(FRIDAY, time(14, 30), UTC),
    )
    client = httpx.Client

    def run(eodhd: Eodhd, days: FakeDays, **kwargs: Any) -> CycleReport:
        transport = httpx.MockTransport(eodhd.answer)
        monkeypatch.setattr(httpx, "Client", partial(client, transport=transport))
        return run_daily_cycle(**{"polygon": days, **kwargs})

    token = QUOTA_BUCKET_VAR.set(QuotaBucket(now=lambda: 0.0, sleep=lambda _s: None))
    yield run
    QUOTA_BUCKET_VAR.reset(token)


def state_rows(conn: psycopg.Connection[Any], symbol: str) -> list[tuple[str, str]]:
    return conn.execute(
        "SELECT provider, last_attempt_outcome FROM acquisition_state"
        " WHERE symbol = %s AND granularity = 'daily'",
        (symbol,),
    ).fetchall()


def volumes(conn: psycopg.Connection[Any], symbol: str) -> list[int]:
    rows = conn.execute(
        "SELECT volume FROM daily_ohlcv WHERE symbol = %s ORDER BY time", (symbol,)
    ).fetchall()
    return [row[0] for row in rows]


def test_a_new_stock_gets_its_history_from_eodhd_and_then_polygon(
    conn: psycopg.Connection[Any], cycle: Cycle
) -> None:
    add_instrument(conn, NEW)
    eodhd = Eodhd(
        bars={"NEWS.US": [eod(d, 500) for d in (MONDAY, WEDNESDAY, THURSDAY)]}
    )
    report = cycle(eodhd, FakeDays([KNOWN, NEW]))
    assert report.daily_pass_completed
    assert eodhd.asked == ["splits NEWS.US", "eod NEWS.US"]
    assert volumes(conn, NEW) == [500, 500, 500]
    # The first row is everything before the week.
    assert [row[1:] for row in gaps(conn, NEW)] == [
        (11, "PROVIDER_HOLE", 1),
        (15, "PROVIDER_HOLE", 1),
        (18, "PROVIDER_HOLE", 1),
    ]
    assert [row[0] for row in state_rows(conn, NEW)] == ["polygon"]

    let_a_day_pass(conn)
    cycle(eodhd, FakeDays([KNOWN, NEW]))
    assert len(eodhd.asked) == 2
    assert volumes(conn, NEW) == [100] * 5
    assert state_rows(conn, NEW) == [("polygon", "success")]


def test_a_split_in_a_new_history_does_not_change_eodhds_volume(
    conn: psycopg.Connection[Any], cycle: Cycle
) -> None:
    add_instrument(conn, NEW)
    eodhd = Eodhd(
        bars={"NEWS.US": [eod(d, 800, 40 if d < WEDNESDAY else 10) for d in WEEK]},
        splits={"NEWS.US": [{"date": str(WEDNESDAY), "split": "4.000000/1.000000"}]},
    )
    cycle(eodhd, FakeDays([KNOWN]))
    assert volumes(conn, NEW) == [800] * 5

    http = httpx.Client(transport=httpx.MockTransport(eodhd.answer))
    report = SplitRefreshReport()
    refresh_symbol(conn, http, NEW, report, api_key="k", today=FRIDAY)
    assert (report.added, report.changed, report.removed) == (0, 0, 0)
    assert volumes(conn, NEW) == [800] * 5


@pytest.mark.parametrize("killed_at", ["splits", "eod"])
def test_a_killed_history_read_is_repeated(
    killed_at: str, conn: psycopg.Connection[Any], cycle: Cycle
) -> None:
    add_instrument(conn, NEW)
    history = {"NEWS.US": [eod(d, 500) for d in WEEK]}
    with pytest.raises(Killed):
        cycle(Eodhd(bars=history, killed_at=killed_at), FakeDays([KNOWN]))
    assert state_rows(conn, NEW) == []

    eodhd = Eodhd(bars=history)
    cycle(eodhd, FakeDays([KNOWN]))
    assert eodhd.asked == ["splits NEWS.US", "eod NEWS.US"]
    assert volumes(conn, NEW) == [500] * 5


def test_a_stock_killed_while_its_bars_are_stored_has_none(
    conn: psycopg.Connection[Any], cycle: Cycle, monkeypatch: pytest.MonkeyPatch
) -> None:
    add_instrument(conn, NEW)
    eodhd = Eodhd(bars={"NEWS.US": [eod(d, 500) for d in WEEK]})
    with monkeypatch.context() as patched, pytest.raises(Killed):
        patched.setattr(daily, "update_data_gaps", MagicMock(side_effect=Killed))
        cycle(eodhd, FakeDays([KNOWN]))
    assert stored_days(conn, NEW) == []
    assert state_rows(conn, NEW) == []


def test_an_empty_history_is_an_answer(
    conn: psycopg.Connection[Any], cycle: Cycle
) -> None:
    add_instrument(conn, NEW)
    eodhd = Eodhd()
    cycle(eodhd, FakeDays([KNOWN]))
    assert state_rows(conn, NEW) == [("polygon", "empty")]

    let_a_day_pass(conn)
    cycle(eodhd, FakeDays([KNOWN, NEW]))
    assert eodhd.asked == ["splits NEWS.US", "eod NEWS.US"]
    assert stored_days(conn, NEW) == WEEK


def test_an_index_and_a_stock_use_their_own_source(
    conn: psycopg.Connection[Any], cycle: Cycle
) -> None:
    add_instrument(conn, INDEX, kind=EodhdType.INDEX)
    eodhd = Eodhd(bars={INDEX: [eod(d, 0) for d in WEEK]})
    days = FakeDays(bars={d: {KNOWN: bar(), INDEX: bar(7)} for d in WEEK})
    report = cycle(eodhd, days)
    assert eodhd.asked == [f"eod {INDEX}"]
    assert volumes(conn, INDEX) == [0] * 5
    assert volumes(conn, KNOWN) == [100] * 5
    assert state_rows(conn, INDEX) == [("eodhd", "success")]
    assert state_rows(conn, KNOWN) == [("polygon", "success")]
    assert report.symbol_outcomes == {INDEX: "success", KNOWN: "success"}


def test_without_new_stock_and_index_eodhd_is_not_needed(
    conn: psycopg.Connection[Any], cycle: Cycle
) -> None:
    add_gap(conn, KNOWN, date(2026, 11, 2), date(2026, 11, 3), "UNKNOWN", 1)
    eodhd = Eodhd(status=500)
    report = cycle(eodhd, FakeDays([KNOWN]))
    assert eodhd.asked == []
    assert report.daily_pass_completed and not report.nothing_actionable
    assert FRIDAY in answered(conn)


def test_an_error_in_one_way_does_not_stop_the_other(
    conn: psycopg.Connection[Any], cycle: Cycle, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        daily, "_read_one_by_one", MagicMock(side_effect=OSError("boom"))
    )
    with pytest.raises(OSError, match="boom"):
        cycle(Eodhd(), FakeDays([KNOWN]))
    assert stored_days(conn, KNOWN) == WEEK


def test_a_failed_session_does_not_stop_the_new_stock(
    conn: psycopg.Connection[Any], cycle: Cycle
) -> None:
    add_instrument(conn, NEW)
    eodhd = Eodhd(bars={"NEWS.US": [eod(d, 500) for d in WEEK]})
    with pytest.raises(RuntimeError, match=str(FRIDAY)):
        cycle(eodhd, FakeDays([KNOWN], refused=[FRIDAY]))
    assert volumes(conn, NEW) == [500] * 5


def test_an_unpublished_session_ends_the_process_as_incomplete(cycle: Cycle) -> None:
    connection = MagicMock()
    connection.__enter__.return_value = connection
    recorder = MagicMock()
    runner = Runner(
        RunnerConfig(
            granularities=frozenset({CycleGranularity.DAILY}),
            terminate_when_drained=True,
        ),
        QuotaBucket(now=lambda: 0.0, sleep=lambda _s: None),
        lambda: connection,
        run_daily_cycle=partial(cycle, Eodhd(), None),
        open_polygon=lambda: nullcontext(FakeDays([KNOWN], unpublished=[FRIDAY])),
        clock=lambda: NIGHT,
        sleep=lambda _s: pytest.fail("the process must end"),
        pass_run_recorder=recorder,
    )
    assert runner.start() == 0
    assert recorder.close.call_args.kwargs["outcome"] is PassRunOutcome.INCOMPLETE
