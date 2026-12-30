"""Pulling a session into the staging tables, as the application role (180 D4)."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterator
from typing import Any

import psycopg
import pytest
from alpaca_minutes_support import (
    SESSION,
    WINDOW,
    FakeTradesClient,
    filler_symbols,
    fixture_trades,
    staged_bar_counts,
    staged_results,
)

from manta_trading.constants import ALPACA_SYMBOLS_PER_REQUEST
from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    LoaderSymbol,
    PulledSymbol,
    StageResult,
    clear_staging,
    stage_symbols,
)
from manta_trading.data.acquisition.alpaca_minutes.pull import (
    PulledBatch,
    pull_session,
)
from manta_trading.data.historical_minute.alpaca_trades import (
    AlpacaPullStoppedError,
    AlpacaTradesError,
)
from manta_trading.data.historical_minute.trade_bars import (
    TradeBarBuilder,
    TradingHours,
)

SIF, TC, UG = (LoaderSymbol(i, s) for i, s in enumerate(("SIF", "TC", "UG"), 1))
# SIF is in the first batch; TC and UG are in the second.
TWO_BATCHES = [SIF, *filler_symbols(ALPACA_SYMBOLS_PER_REQUEST - 1, 100), TC, UG]


def go_on() -> bool:
    return True


@pytest.fixture
def conn(app_conn: psycopg.Connection[Any]) -> Iterator[psycopg.Connection[Any]]:
    """The staging of the fixtures' session, empty before and after."""
    clear_staging(app_conn, SESSION)
    yield app_conn
    clear_staging(app_conn, SESSION)


@pytest.fixture
def client(conn: psycopg.Connection[Any]) -> FakeTradesClient:
    """Fails a request made while a transaction is open."""

    def check(_: int) -> None:
        assert conn.info.transaction_status == psycopg.pq.TransactionStatus.IDLE

    return FakeTradesClient(fixture_trades(), on_request=check)


HOURS = TradingHours(WINDOW.extended_open, WINDOW.open, WINDOW.close)


def bars_built(symbol: str) -> int:
    builder = TradeBarBuilder(HOURS)
    builder.add(fixture_trades())
    return len(builder.bars(symbol))


def test_bars_are_staged_as_built(
    conn: psycopg.Connection[Any], client: FakeTradesClient
) -> None:
    pull_session(conn, client, WINDOW, [SIF, UG], go_on)

    builder = TradeBarBuilder(HOURS)
    builder.add(fixture_trades())
    rows = conn.execute(
        "SELECT instrument_id, time, open, high, low, close, volume, off_tape,"
        " provider FROM minute_stage_bars WHERE session_date = %s AND symbol = 'UG'"
        " ORDER BY time",
        (SESSION,),
    ).fetchall()
    assert rows == [
        (UG.instrument_id, b.time, b.open, b.high, b.low, b.close, b.volume)
        + (int(b.off_tape), "alpaca")
        for b in builder.bars("UG")
    ]
    assert staged_bar_counts(conn, SESSION)["SIF"] == bars_built("SIF")


def test_all_four_results(
    conn: psycopg.Connection[Any], client: FakeTradesClient
) -> None:
    client.refused = frozenset({"TC"})
    scope = [SIF, LoaderSymbol(4, "UUU"), LoaderSymbol(5, "AB1C"), TC]
    batches: list[PulledBatch] = []

    pull_session(conn, client, WINDOW, scope, go_on, on_batch=batches.append)

    assert staged_results(conn, SESSION) == {
        "SIF": StageResult.BARS,
        "UUU": StageResult.NO_TRADES,
        "AB1C": StageResult.NO_SPELLING,
        "TC": StageResult.REFUSED,
    }
    assert client.asked == [("SIF", "UUU", "TC")]
    assert staged_bar_counts(conn, SESSION) == {"SIF": bars_built("SIF")}
    told = Counter(one.result for batch in batches for one in batch.symbols)
    assert told == dict.fromkeys(StageResult, 1)
    assert sum(batch.requests for batch in batches) == client.requests


def test_one_spelling_for_two_symbols(conn: psycopg.Connection[Any]) -> None:
    client = FakeTradesClient({"UG.U": fixture_trades()["UG"]})
    scope = [LoaderSymbol(1, "UG-U"), LoaderSymbol(2, "UG-UN")]

    pull_session(conn, client, WINDOW, scope, go_on)

    assert client.asked == [("UG.U",)]
    count = bars_built("UG")
    assert staged_bar_counts(conn, SESSION) == {"UG-U": count, "UG-UN": count}


def test_stopped_inside_the_second_batch(
    conn: psycopg.Connection[Any], client: FakeTradesClient
) -> None:
    done: list[PulledBatch] = []
    later = FakeTradesClient(client.trades)

    def until_the_second_batch_has_a_page() -> bool:
        return not done or client.requests == done[0].requests

    with pytest.raises(AlpacaPullStoppedError):
        pull_session(
            conn,
            client,
            WINDOW,
            TWO_BATCHES,
            until_the_second_batch_has_a_page,
            on_batch=done.append,
        )
    assert client.requests == done[0].requests + 1
    assert len(staged_results(conn, SESSION)) == ALPACA_SYMBOLS_PER_REQUEST
    assert staged_bar_counts(conn, SESSION) == {"SIF": bars_built("SIF")}

    pull_session(conn, later, WINDOW, TWO_BATCHES, go_on)

    assert later.asked == [("TC", "UG")]
    assert len(staged_results(conn, SESSION)) == len(TWO_BATCHES)


def test_an_unreadable_answer_stages_nothing_of_its_batch(
    conn: psycopg.Connection[Any], client: FakeTradesClient
) -> None:
    def fail_on_second_page(request: int) -> None:
        if request == 2:
            raise AlpacaTradesError("not JSON")

    client.on_request = fail_on_second_page
    with pytest.raises(AlpacaTradesError, match="not JSON"):
        pull_session(conn, client, WINDOW, [SIF], go_on)
    assert staged_results(conn, SESSION) == {}
    assert staged_bar_counts(conn, SESSION) == {}


def test_emptied_staging_starts_the_session_over(
    conn: psycopg.Connection[Any], client: FakeTradesClient
) -> None:
    pull_session(conn, client, WINDOW, [SIF, TC], go_on)
    clear_staging(conn, SESSION)  # as a database crash does to unlogged tables

    pull_session(conn, client, WINDOW, [SIF, TC], go_on)

    assert client.asked == [("SIF", "TC")] * 2
    assert set(staged_bar_counts(conn, SESSION)) == {"SIF", "TC"}


def test_a_second_loader_fails(
    conn: psycopg.Connection[Any], client: FakeTradesClient
) -> None:
    def stage_first(_: int) -> None:
        with conn.transaction():
            stage_symbols(
                conn, SESSION, "alpaca", [PulledSymbol(SIF, StageResult.NO_TRADES)]
            )
        client.on_request = lambda _: None

    client.on_request = stage_first
    with pytest.raises(psycopg.errors.UniqueViolation):
        pull_session(conn, client, WINDOW, [SIF, TC], go_on)
    assert staged_results(conn, SESSION) == {"SIF": StageResult.NO_TRADES}
    assert staged_bar_counts(conn, SESSION) == {}


def test_an_open_transaction_is_refused(
    conn: psycopg.Connection[Any], client: FakeTradesClient
) -> None:
    with conn.transaction(), pytest.raises(ValueError, match="idle"):
        pull_session(conn, client, WINDOW, [SIF], go_on)
    assert client.asked == []
