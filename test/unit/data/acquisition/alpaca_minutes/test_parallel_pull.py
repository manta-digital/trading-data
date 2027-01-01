"""Batches pulled by several processes at once, on a paid Alpaca plan."""

from __future__ import annotations

import asyncio
import os
import pickle
import signal
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date, datetime

import httpx
import pytest
from alpaca_minutes_support import WINDOW, FakeTradesClient, fixture_trades

from manta_trading.constants import ALPACA_MAX_WORKERS, ALPACA_SYMBOLS_PER_REQUEST
from manta_trading.data.acquisition.alpaca_minutes.ledger import LoaderSymbol
from manta_trading.data.acquisition.alpaca_minutes.pull import (
    BatchTask,
    PulledBatch,
    choose_workers,
    fetch_batch,
    fetch_in_parallel,
    fetch_symbols,
    plan_batches,
)
from manta_trading.data.historical_minute.alpaca_trades import (
    AlpacaKeyRefusedError,
    AlpacaPullStoppedError,
    AlpacaTradesClient,
    AlpacaTradesError,
    BatchResult,
    TradesBySymbol,
)

SYMBOLS = [
    LoaderSymbol(i, name)
    for i, name in enumerate(["SIF", "TC", "UG", "UUU", "QA", "QB", "QC"])
]


def one_symbol_tasks() -> list[BatchTask]:
    return [plan_batches(WINDOW, [symbol])[1][0] for symbol in SYMBOLS]


def go_on() -> bool:
    return True


@dataclass
class SlowClient:
    """Never finishes a batch. Asks whether to go on as the real client does."""

    async def fetch_batch(
        self,
        symbols: Sequence[str],
        start: datetime,
        end: datetime,
        *,
        on_page: Callable[[TradesBySymbol], None],
        should_continue: Callable[[], bool],
        asof: date | None = None,
    ) -> BatchResult:
        while should_continue():  # noqa: ASYNC110 - the real client polls too
            await asyncio.sleep(0.01)
        raise AlpacaPullStoppedError("the pull was asked to stop")


@dataclass
class FailingClient:
    """Fails each batch in one way."""

    how: str

    async def fetch_batch(
        self,
        symbols: Sequence[str],
        start: datetime,
        end: datetime,
        *,
        on_page: Callable[[TradesBySymbol], None],
        should_continue: Callable[[], bool],
        asof: date | None = None,
    ) -> BatchResult:
        if self.how == "key":
            raise AlpacaKeyRefusedError("Alpaca refuses the key (HTTP 401)")
        request = httpx.Request("GET", "https://data.alpaca.markets")
        httpx.Response(503, request=request).raise_for_status()
        raise AssertionError


@dataclass
class SignalledClient(FakeTradesClient):
    """Its process gets the signals that systemd and Ctrl-C send to all of them."""

    async def fetch_batch(self, *args: object, **kwargs: object) -> BatchResult:  # type: ignore[override]
        os.kill(os.getpid(), signal.SIGTERM)
        os.kill(os.getpid(), signal.SIGINT)
        return await super().fetch_batch(*args, **kwargs)  # type: ignore[arg-type]


def by_symbol(batches: Sequence[PulledBatch]) -> dict[str, object]:
    return {
        one.symbol.symbol: (one.result, list(one.bars))
        for batch in batches
        for one in batch.symbols
    }


@pytest.mark.parametrize("client_type", [FakeTradesClient, SignalledClient])
def test_the_same_bars_as_one_at_a_time(client_type: type[FakeTradesClient]) -> None:
    trades = fixture_trades()
    alone = list(fetch_symbols(FakeTradesClient(trades), WINDOW, SYMBOLS, go_on))

    found = list(
        fetch_in_parallel(client_type(trades), one_symbol_tasks(), go_on, workers=2)
    )

    assert len(found) == len(SYMBOLS)
    for task, batch in found:
        assert [one.symbol.symbol for one in batch.symbols] == list(task.symbols)
    assert by_symbol([batch for _, batch in found]) == by_symbol(alone)


def test_a_stop_ends_the_workers_soon() -> None:
    asked = 0

    def three_times() -> bool:
        nonlocal asked
        asked += 1
        return asked <= 3

    with pytest.raises(AlpacaPullStoppedError):
        list(fetch_in_parallel(SlowClient(), one_symbol_tasks(), three_times, 2))


@pytest.mark.parametrize(
    ("how", "error", "message"),
    [
        ("key", AlpacaKeyRefusedError, "HTTP 401"),
        ("status", AlpacaTradesError, "HTTPStatusError"),
    ],
)
def test_an_error_in_a_worker_is_raised(
    how: str, error: type[Exception], message: str
) -> None:
    with pytest.raises(error, match=message):
        list(fetch_in_parallel(FailingClient(how), one_symbol_tasks(), go_on, 2))


def test_the_real_client_can_be_sent_to_a_worker() -> None:
    copy = pickle.loads(pickle.dumps(AlpacaTradesClient("key", "secret")))  # noqa: S301

    assert isinstance(copy, AlpacaTradesClient)


def test_nothing_to_pull() -> None:
    assert list(fetch_in_parallel(SlowClient(), [], go_on, 2)) == []


def test_batches_hold_as_many_symbols_as_alpaca_takes() -> None:
    many = [
        LoaderSymbol(i, f"Q{chr(65 + i // 26)}{chr(65 + i % 26)}") for i in range(250)
    ]

    unspelled, tasks = plan_batches(WINDOW, many)

    assert unspelled is None
    assert [len(task.symbols) for task in tasks] == [
        ALPACA_SYMBOLS_PER_REQUEST,
        ALPACA_SYMBOLS_PER_REQUEST,
        50,
    ]


@pytest.mark.parametrize(
    ("allowed", "workers"),
    [(1, 1), (200, 1), (1_000, 3), (10_000, 35), (10**6, ALPACA_MAX_WORKERS)],
)
def test_workers_use_up_the_allowance(allowed: int, workers: int) -> None:
    assert choose_workers(allowed) == workers


def test_a_former_and_the_present_holder_are_asked_apart() -> None:
    former = LoaderSymbol(1, "TEN_old", date(2022, 11, 16))
    present = LoaderSymbol(2, "TEN")

    _, tasks = plan_batches(WINDOW, [former, present])

    assert [(task.asof, task.symbols) for task in tasks] == [
        (former.held_until, {"TEN": (former,)}),
        (None, {"TEN": (present,)}),
    ]


def test_a_batch_is_asked_as_of_its_day() -> None:
    former = LoaderSymbol(1, "TEN_old", date(2022, 11, 16))
    client = FakeTradesClient({})
    _, (task,) = plan_batches(WINDOW, [former])

    fetch_batch(client, task, go_on)

    assert client.asked_asof == [former.held_until]
