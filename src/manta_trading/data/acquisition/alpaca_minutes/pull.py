"""Pull a session's trades and stage their bars (slice 180 D1, D4).

:func:`fetch_symbols` asks Alpaca, a batch at a time, and builds the bars.
:func:`pull_session` stages each finished batch and starts where the last pull
stopped.
"""

from __future__ import annotations

import asyncio
from collections import defaultdict
from collections.abc import Callable, Coroutine, Iterable, Iterator, Sequence
from dataclasses import dataclass
from datetime import datetime
from itertools import batched
from typing import Any, Protocol

import psycopg

from manta_trading.constants import ALPACA_SYMBOLS_PER_REQUEST
from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    LoaderSymbol,
    PulledSymbol,
    StageResult,
    read_staged_instruments,
    stage_symbols,
)
from manta_trading.data.historical_minute.alpaca_symbols import to_alpaca_symbol
from manta_trading.data.historical_minute.alpaca_trades import (
    BatchResult,
    TradesBySymbol,
)
from manta_trading.data.historical_minute.provider import MinuteProviderName
from manta_trading.data.historical_minute.trade_bars import TradeBarBuilder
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
    ) -> Coroutine[Any, Any, BatchResult]: ...


@dataclass(frozen=True, slots=True)
class PulledBatch:
    """Symbols that are finished, and the requests they took."""

    symbols: tuple[PulledSymbol, ...]
    requests: int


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
    unspelled: list[LoaderSymbol] = []
    # Two of ours may share a spelling: it is asked for once and serves both.
    ours: defaultdict[str, list[LoaderSymbol]] = defaultdict(list)
    for symbol in symbols:
        spelling = to_alpaca_symbol(symbol.symbol)
        if spelling is None:
            unspelled.append(symbol)
        else:
            ours[spelling].append(symbol)
    if unspelled:
        yield PulledBatch(
            tuple(PulledSymbol(one, StageResult.NO_SPELLING) for one in unspelled), 0
        )
    for spellings in batched(ours, ALPACA_SYMBOLS_PER_REQUEST):
        builder = TradeBarBuilder()
        answer = asyncio.run(
            client.fetch_batch(
                spellings,
                window.start,
                window.end,
                on_page=builder.add,
                should_continue=should_continue,
            )
        )
        yield PulledBatch(
            tuple(
                pulled
                for spelling in spellings
                for pulled in _finish(spelling, ours[spelling], builder, answer)
            ),
            answer.requests,
        )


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
    """Stage the bars of every symbol in ``scope`` that is not staged yet.

    The session is complete once this returns. If it raises, whole batches are
    staged and the next call goes on after them. ``on_batch`` is told of each
    batch once it is stored. ``conn`` must be in autocommit mode and outside a
    transaction, so that none is open during the requests.
    """
    idle = conn.info.transaction_status == psycopg.pq.TransactionStatus.IDLE
    if not (conn.autocommit and idle):
        raise ValueError("pull_session needs an idle connection in autocommit mode")
    staged = read_staged_instruments(conn, window.session)
    missing = [symbol for symbol in scope if symbol.instrument_id not in staged]
    for batch in fetch_symbols(client, window, missing, should_continue):
        with conn.transaction():
            stage_symbols(
                conn, window.session, MinuteProviderName.ALPACA, batch.symbols
            )
        if on_batch is not None:
            on_batch(batch)


__all__ = ["PulledBatch", "TradesClient", "fetch_symbols", "pull_session"]
