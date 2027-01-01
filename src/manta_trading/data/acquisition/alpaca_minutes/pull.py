"""Pull a session's trades and stage their bars (slice 180 D1, D4).

:func:`fetch_symbols` asks Alpaca, a batch at a time, and builds the bars.
:func:`pull_sessions` stages each finished batch and starts where the last pull
stopped. With more than one worker its batches run in parallel processes.
"""

from __future__ import annotations

import asyncio
import multiprocessing
import signal
from collections import defaultdict
from collections.abc import Callable, Coroutine, Iterable, Iterator, Sequence
from concurrent.futures import FIRST_COMPLETED, Future, ProcessPoolExecutor, wait
from dataclasses import dataclass
from datetime import date, datetime
from itertools import batched, islice
from multiprocessing.synchronize import Event
from typing import Any, Final, Protocol

import httpx
import psycopg

from manta_trading.constants import (
    ALPACA_MAX_WORKERS,
    ALPACA_REQUESTS_PER_WORKER,
    ALPACA_SYMBOLS_PER_REQUEST,
)
from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    LoaderSymbol,
    PulledSymbol,
    StageResult,
    read_staged_instruments,
    stage_symbols,
)
from manta_trading.data.historical_minute.alpaca_symbols import to_alpaca_symbol
from manta_trading.data.historical_minute.alpaca_trades import (
    AlpacaPullStoppedError,
    AlpacaTradesError,
    BatchResult,
    TradesBySymbol,
)
from manta_trading.data.historical_minute.provider import MinuteProviderName
from manta_trading.data.historical_minute.trade_bars import (
    TradeBarBuilder,
    TradingHours,
)
from manta_trading.data.quality.minute_volume import SessionWindow


class TradesClient(Protocol):
    """What the pull needs of ``AlpacaTradesClient``."""

    def fetch_batch(
        self,
        symbols: Sequence[str],
        start: datetime,
        end: datetime,
        *,
        on_page: Callable[[TradesBySymbol], None],
        should_continue: Callable[[], bool],
        asof: date | None = None,
    ) -> Coroutine[Any, Any, BatchResult]: ...


@dataclass(frozen=True, slots=True)
class PulledBatch:
    """Symbols that are finished, and the requests they took."""

    symbols: tuple[PulledSymbol, ...]
    requests: int


@dataclass(frozen=True, slots=True)
class BatchTask:
    """Symbols to ask Alpaca for in one batch: ours, by Alpaca's spelling."""

    window: SessionWindow
    symbols: dict[str, tuple[LoaderSymbol, ...]]
    asof: date | None = None
    """The day on which the tickers were these companies'; ``None`` for today."""


def plan_batches(
    window: SessionWindow, symbols: Iterable[LoaderSymbol]
) -> tuple[PulledBatch | None, list[BatchTask]]:
    """The batches to ask for, and a finished one of the symbols that Alpaca
    cannot be asked for, if there are any."""
    unspelled: list[LoaderSymbol] = []
    # Two of ours may share a spelling. If both mean the same holder of the ticker, it
    # is asked for once and serves both.
    ours: defaultdict[date | None, defaultdict[str, list[LoaderSymbol]]] = defaultdict(
        lambda: defaultdict(list)
    )
    for symbol in symbols:
        spelling = to_alpaca_symbol(symbol.symbol)
        if spelling is None:
            unspelled.append(symbol)
        else:
            ours[symbol.held_until][spelling].append(symbol)
    finished = None
    if unspelled:
        finished = PulledBatch(
            tuple(PulledSymbol(one, StageResult.NO_SPELLING) for one in unspelled), 0
        )
    tasks = [
        BatchTask(window, {spelling: tuple(held[spelling]) for spelling in some}, asof)
        for asof, held in ours.items()
        for some in batched(held, ALPACA_SYMBOLS_PER_REQUEST)
    ]
    return finished, tasks


def fetch_batch(
    client: TradesClient, task: BatchTask, should_continue: Callable[[], bool]
) -> PulledBatch:
    """The bars of one batch. The client's errors pass through."""
    window = task.window
    builder = TradeBarBuilder(
        TradingHours(window.extended_open, window.open, window.close)
    )
    answer = asyncio.run(
        client.fetch_batch(
            tuple(task.symbols),
            task.window.start,
            task.window.end,
            on_page=builder.add,
            should_continue=should_continue,
            asof=task.asof,
        )
    )
    return PulledBatch(
        tuple(
            pulled
            for spelling, symbols in task.symbols.items()
            for pulled in _finish(spelling, symbols, builder, answer)
        ),
        answer.requests,
    )


def fetch_symbols(
    client: TradesClient,
    window: SessionWindow,
    symbols: Iterable[LoaderSymbol],
    should_continue: Callable[[], bool],
) -> Iterator[PulledBatch]:
    """The bars of ``symbols`` over the session's span, batch by batch.

    Symbols that Alpaca cannot be asked for come first, in a batch of their own.
    The client's errors pass through, ``AlpacaPullStoppedError`` among them.
    """
    unspelled, tasks = plan_batches(window, symbols)
    if unspelled is not None:
        yield unspelled
    for task in tasks:
        yield fetch_batch(client, task, should_continue)


def _finish(
    spelling: str,
    symbols: Iterable[LoaderSymbol],
    builder: TradeBarBuilder,
    answer: BatchResult,
) -> Iterator[PulledSymbol]:
    """What one spelling's answer means for each of our symbols."""
    bars = builder.bars(spelling)
    if spelling in answer.refused:
        result = StageResult.REFUSED
    elif bars:
        result = StageResult.BARS
    else:
        result = StageResult.NO_TRADES
    for symbol in symbols:
        yield PulledSymbol(symbol, result, bars)


def pull_session(
    conn: psycopg.Connection[Any],
    client: TradesClient,
    window: SessionWindow,
    scope: Iterable[LoaderSymbol],
    should_continue: Callable[[], bool],
    *,
    on_batch: Callable[[PulledBatch], None] | None = None,
) -> None:
    """:func:`pull_sessions` for one session, one batch at a time."""
    pull_sessions(conn, client, [(window, scope)], should_continue, on_batch=on_batch)


def pull_sessions(
    conn: psycopg.Connection[Any],
    client: TradesClient,
    scopes: Iterable[tuple[SessionWindow, Iterable[LoaderSymbol]]],
    should_continue: Callable[[], bool],
    *,
    workers: int = 1,
    on_batch: Callable[[PulledBatch], None] | None = None,
) -> None:
    """Stage the bars of every symbol in a session's scope that is not staged yet.

    The sessions are complete once this returns. If it raises, whole batches are
    staged and the next call goes on after them. ``on_batch`` is told of each
    batch once it is stored. ``conn`` must be in autocommit mode and outside a
    transaction, so that none is open during the requests. More than one of
    ``workers`` needs a client that can be pickled.
    """
    idle = conn.info.transaction_status == psycopg.pq.TransactionStatus.IDLE
    if not (conn.autocommit and idle):
        raise ValueError("pull_sessions needs an idle connection in autocommit mode")

    def store(session: date, batch: PulledBatch) -> None:
        with conn.transaction():
            stage_symbols(conn, session, MinuteProviderName.ALPACA, batch.symbols)
        if on_batch is not None:
            on_batch(batch)

    tasks: list[BatchTask] = []
    for window, scope in scopes:
        staged = read_staged_instruments(conn, window.session)
        missing = [symbol for symbol in scope if symbol.instrument_id not in staged]
        unspelled, more = plan_batches(window, missing)
        if unspelled is not None:
            store(window.session, unspelled)
        tasks += more
    if workers > 1:
        finished = fetch_in_parallel(client, tasks, should_continue, workers)
        for task, batch in finished:
            store(task.window.session, batch)
    else:
        for task in tasks:
            store(task.window.session, fetch_batch(client, task, should_continue))


# --- parallel processes -------------------------------------------------------

_STOP_POLL_S: Final = 0.5
"""How often the parent looks whether to go on while it waits for a batch."""

_TASKS_PER_WORKER: Final = 2
"""Batches handed out per process. A bound, because finished bars wait in memory."""


@dataclass
class _Worker:
    """What a worker process holds from its start."""

    client: TradesClient
    stop: Event


_worker: _Worker | None = None


def _start_worker(client: TradesClient, stop: Event) -> None:
    # systemd and Ctrl-C signal every process. The parent decides, and tells the
    # workers through the event; one that died would break the pool instead.
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    global _worker
    _worker = _Worker(client, stop)


def _work(task: BatchTask) -> PulledBatch:
    if _worker is None:
        raise RuntimeError("the worker process was not started by _start_worker")
    stop = _worker.stop
    try:
        return fetch_batch(_worker.client, task, lambda: not stop.is_set())
    except httpx.HTTPError as exc:
        # httpx's status errors cannot be unpickled, which would break the pool.
        raise AlpacaTradesError(f"{type(exc).__name__}: {exc}") from None


def fetch_in_parallel(
    client: TradesClient,
    tasks: Iterable[BatchTask],
    should_continue: Callable[[], bool],
    workers: int,
) -> Iterator[tuple[BatchTask, PulledBatch]]:
    """Every task with its batch, in the order they finish.

    Raises the first error of a batch, and :class:`AlpacaPullStoppedError` once
    ``should_continue`` says no. The processes have ended when this does.
    """
    waiting = iter(tasks)
    # Not forked: the parent has threads and a database connection.
    context = multiprocessing.get_context("spawn")
    stop = context.Event()
    pool = ProcessPoolExecutor(
        workers,
        mp_context=context,
        initializer=_start_worker,
        initargs=(client, stop),
    )
    running: dict[Future[PulledBatch], BatchTask] = {}
    try:
        while True:
            if not should_continue():
                raise AlpacaPullStoppedError("the pull was asked to stop")
            for task in islice(waiting, workers * _TASKS_PER_WORKER - len(running)):
                running[pool.submit(_work, task)] = task
            if not running:
                return
            done, _ = wait(running, _STOP_POLL_S, FIRST_COMPLETED)
            for future in done:
                yield running.pop(future), future.result()
    finally:
        stop.set()
        pool.shutdown(cancel_futures=True)


def choose_workers(requests_per_minute: int) -> int:
    """How many processes it takes to use up a plan's allowance."""
    wanted = requests_per_minute // ALPACA_REQUESTS_PER_WORKER
    return max(1, min(wanted, ALPACA_MAX_WORKERS))


__all__ = [
    "BatchTask",
    "PulledBatch",
    "TradesClient",
    "choose_workers",
    "fetch_in_parallel",
    "fetch_symbols",
    "pull_session",
    "pull_sessions",
]
