"""What ends a run of the loader (slice 180 D10)."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from datetime import UTC, date, datetime, timedelta

import httpx
import psycopg
import pytest
from alpaca_minutes_support import WINDOW
from alpaca_trades_support import BATCH_PAGES, FIXTURES

from manta_trading.api.http_retry import RetryPolicy
from manta_trading.constants import MINUTE_PASS_FIRING_TIMES_UTC
from manta_trading.data.acquisition.alpaca_minutes import loader
from manta_trading.data.acquisition.alpaca_minutes.ledger import LoaderSymbol
from manta_trading.data.acquisition.alpaca_minutes.loader import (
    LoadRun,
    load_deadline,
    run_due_sessions,
)
from manta_trading.data.acquisition.alpaca_minutes.publish import (
    PublishOutcome,
    PublishResult,
)
from manta_trading.data.acquisition.alpaca_minutes.pull import fetch_symbols
from manta_trading.data.acquisition.daemon.stop_request import StopRequest
from manta_trading.data.acquisition.state import MinuteLoadOutcome
from manta_trading.data.historical_minute import alpaca_trades
from manta_trading.data.historical_minute.alpaca_trades import (
    AlpacaTradesClient,
    AlpacaTradesError,
    build_trades_client,
)

SYMBOL = LoaderSymbol(1, "SIF")
FIRST_PAGE = (FIXTURES / f"{BATCH_PAGES[0]}.json").read_bytes()
EMPTY_PAGE: dict[str, object] = {"trades": {}, "next_page_token": None}


async def no_wait(_: float) -> None:
    return None


class Database:
    """Stands in for the loader's database calls: one session is due."""

    def __init__(self) -> None:
        self.due = [WINDOW]
        self.publishes: Iterator[PublishResult | Exception] = iter(())
        self.on_publish: Callable[[], None] = lambda: None

    def publish(self, *_: object) -> PublishResult:
        self.on_publish()
        answer = next(self.publishes, PublishResult(PublishOutcome.PUBLISHED))
        if isinstance(answer, Exception):
            raise answer
        if answer.outcome is not PublishOutcome.SYMBOLS_MOVED:
            self.due.clear()
        return answer


@pytest.fixture
def database(monkeypatch: pytest.MonkeyPatch) -> Database:
    fake = Database()

    def pull(_conn, client, scopes, go_on, *, workers, on_batch) -> None:  # type: ignore[no-untyped-def]
        for window, scope in scopes:
            for batch in fetch_symbols(client, window, scope, go_on):
                on_batch(batch)

    monkeypatch.setattr(loader, "read_due_sessions", lambda *_: list(fake.due))
    monkeypatch.setattr(loader, "read_scope", lambda *_: [SYMBOL])
    monkeypatch.setattr(loader, "read_staged_instruments", lambda *_: set())
    monkeypatch.setattr(loader, "pull_sessions", pull)
    monkeypatch.setattr(loader, "publish_session", fake.publish)
    return fake


def run_with(
    answer: Callable[[httpx.Request], httpx.Response], stop: StopRequest | None = None
) -> LoadRun:
    client = AlpacaTradesClient(
        "key",
        "secret",
        policy=RetryPolicy(retries=1, backoff_seconds=[0.0]),
        transport=httpx.MockTransport(answer),
        clock=iter(range(0, 10**6, 100)).__next__,
        sleep=no_wait,
    )
    return LoadRun(
        conn=None,  # type: ignore[arg-type]
        client=client,
        stop=stop or StopRequest(),
    )


def always(status: int, **content: object) -> Callable[[httpx.Request], httpx.Response]:
    return lambda _: httpx.Response(status, **content)  # type: ignore[arg-type]


@pytest.mark.usefixtures("database")
def test_nothing_left_is_complete() -> None:
    seen: list[tuple[int, int]] = []

    result = run_due_sessions(
        run_with(always(200, json=EMPTY_PAGE)), lambda *counts: seen.append(counts)
    )

    assert (result.outcome, result.left) == (MinuteLoadOutcome.COMPLETE, 0)
    assert result.requests == 1
    assert seen[0] == (0, 1)


def unreachable(_: httpx.Request) -> httpx.Response:
    raise httpx.ConnectError("no route")


@pytest.mark.parametrize(
    ("answer", "outcome"),
    [
        (always(401), MinuteLoadOutcome.KEY_REFUSED),
        (always(403), MinuteLoadOutcome.KEY_REFUSED),
        (always(429), MinuteLoadOutcome.PROVIDER_UNAVAILABLE),
        (always(503), MinuteLoadOutcome.PROVIDER_UNAVAILABLE),
        (unreachable, MinuteLoadOutcome.PROVIDER_UNAVAILABLE),
        (
            always(200, content=b"<html>"),
            MinuteLoadOutcome.PROVIDER_UNAVAILABLE,
        ),
        (
            always(400, json={"message": "invalid start"}),
            MinuteLoadOutcome.PROVIDER_UNAVAILABLE,
        ),
        (
            # The first page again and again: its token repeats.
            always(200, content=FIRST_PAGE),
            MinuteLoadOutcome.PROVIDER_UNAVAILABLE,
        ),
    ],
    ids=["401", "403", "429", "503", "network", "unreadable", "400", "token"],
)
@pytest.mark.usefixtures("database")
def test_a_client_error_ends_the_run(
    answer: Callable[[httpx.Request], httpx.Response], outcome: MinuteLoadOutcome
) -> None:
    result = run_due_sessions(run_with(answer))

    assert (result.outcome, result.left, result.loads) == (outcome, 1, ())


@pytest.mark.usefixtures("database")
def test_the_page_limit_ends_the_run(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(alpaca_trades, "ALPACA_MAX_PAGES_PER_BATCH", 1)

    result = run_due_sessions(run_with(always(200, content=FIRST_PAGE)))

    assert result.outcome is MinuteLoadOutcome.PROVIDER_UNAVAILABLE


def test_a_busy_lock_ends_the_run(database: Database) -> None:
    database.publishes = iter([psycopg.errors.LockNotAvailable("timeout")])

    result = run_due_sessions(run_with(always(200, json=EMPTY_PAGE)))

    assert (result.outcome, result.left) == (MinuteLoadOutcome.LOCK_BUSY, 1)


def test_a_cancelled_statement_is_a_stop_only_when_one_was_asked_for(
    database: Database,
) -> None:
    run = run_with(always(200, json=EMPTY_PAGE))
    database.publishes = iter([psycopg.errors.QueryCanceled("cancelled")] * 2)

    with pytest.raises(psycopg.errors.QueryCanceled):
        run_due_sessions(run)

    database.on_publish = run.stop.request
    assert run_due_sessions(run).outcome is MinuteLoadOutcome.STOPPED


def test_any_other_error_is_raised(database: Database) -> None:
    database.publishes = iter([psycopg.errors.UniqueViolation("twice")])

    with pytest.raises(psycopg.errors.UniqueViolation):
        run_due_sessions(run_with(always(200, json=EMPTY_PAGE)))


def test_nothing_is_published_after_the_deadline(database: Database) -> None:
    now = datetime(2026, 12, 9, tzinfo=UTC)
    stop = StopRequest(clock=lambda: now)
    stop.deadline = now + timedelta(seconds=1)

    def answer(_: httpx.Request) -> httpx.Response:
        stop.deadline = now
        return httpx.Response(200, json=EMPTY_PAGE)

    result = run_due_sessions(run_with(answer, stop))

    assert (result.outcome, result.left) == (MinuteLoadOutcome.STOPPED, 1)
    assert database.due == [WINDOW]


def test_tickers_that_keep_changing_are_an_error(database: Database) -> None:
    moved = PublishResult(PublishOutcome.SYMBOLS_MOVED)
    run = run_with(always(200, json=EMPTY_PAGE))
    database.publishes = iter([moved] * 4)
    assert run_due_sessions(run).outcome is MinuteLoadOutcome.COMPLETE
    assert run.requests == 5

    database.due, database.publishes = [WINDOW], iter([moved] * 5)
    with pytest.raises(RuntimeError, match="tickers changed"):
        run_due_sessions(run)


def test_the_deadline_is_half_an_hour_before_the_next_firing() -> None:
    [firing_time] = MINUTE_PASS_FIRING_TIMES_UTC
    firing = datetime.combine(date(2026, 12, 9), firing_time, tzinfo=UTC)
    deadline = firing + timedelta(days=1) - timedelta(minutes=30)

    # A run started by a firing has until the one after it.
    assert load_deadline(firing) == deadline
    assert load_deadline(firing + timedelta(minutes=1)) == deadline


@pytest.mark.parametrize(
    ("key", "secret", "setting"),
    [(None, "s", "MT_ALPACA_API_KEY"), ("k", "", "MT_ALPACA_API_SECRET")],
)
def test_a_missing_key_is_named(
    key: str | None, secret: str | None, setting: str
) -> None:
    with pytest.raises(AlpacaTradesError, match=f"{setting} is not set"):
        build_trades_client(key, secret)
