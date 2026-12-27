"""Move a session's staged bars to ``minute_ohlcv`` (slice 180 D4, D6).

A publish is one transaction. Readers see the session's old bars or its new ones,
and a publish that fails or is cancelled leaves the staged bars for the next try.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any

import psycopg

from manta_trading.data.acquisition.alpaca_minutes.gap_rows import (
    replace_minute_states,
    rewrite_gap_rows,
)
from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    LoaderSymbol,
    SessionLoad,
    SessionLoadStatus,
    StageResult,
    clear_staging,
    read_session_statuses,
    read_staged_results,
    write_session_load,
)
from manta_trading.data.acquisition.alpaca_minutes.publish_steps import (
    begin_publish,
    delete_bars,
    drop_moved_symbols,
    insert_staged_bars,
)
from manta_trading.data.historical_minute.provider import MinuteProviderName
from manta_trading.data.quality.minute_volume import SessionWindow
from manta_trading.logging import get_logger

_logger = get_logger(__name__)


class PublishOutcome(StrEnum):
    """How a publish ended when nothing went wrong."""

    PUBLISHED = "published"
    ALREADY_LISTED = "already_listed"
    """The ledger has the session; the leftover staging is cleared."""

    SYMBOLS_MOVED = "symbols_moved"
    """Some symbols have another ticker since they were staged. They are unstaged
    and have to be pulled again; nothing else changed."""


@dataclass(frozen=True, slots=True)
class PublishResult:
    """What a publish did."""

    outcome: PublishOutcome
    loads: tuple[SessionLoad, ...] = ()
    """The ledger rows written."""
    missing: tuple[LoaderSymbol, ...] = ()
    """Symbols to pull again, under their present ticker."""


def publish_session(
    conn: psycopg.Connection[Any], window: SessionWindow
) -> PublishResult:
    """Publish a fully staged session from 2026-12-07 on.

    Every staged symbol's bars in the session's span are replaced, whether it has
    new ones or not. Raises ``psycopg.errors.LockNotAvailable`` if another minute
    writer does not finish in time, and ``QueryCanceled`` if it is cancelled.
    """
    session = window.session
    with conn.transaction():
        begin_publish(conn)
        if read_session_statuses(conn, session, session):
            clear_staging(conn, session)
            return PublishResult(PublishOutcome.ALREADY_LISTED)
        missing = drop_moved_symbols(conn, [session])
        if missing is not None:
            return PublishResult(PublishOutcome.SYMBOLS_MOVED, missing=missing)

        results = read_staged_results(conn, session)
        if not results:
            raise ValueError(f"session {session} has no staged symbols")
        symbols = list(results)
        with_bars = [s for s in symbols if results[s] is StageResult.BARS]
        without_bars = [s for s in symbols if results[s] is not StageResult.BARS]
        delete_bars(conn, window.start, window.end, symbols)
        bars = insert_staged_bars(conn, session, with_bars)
        rewrite_gap_rows(conn, [window], symbols, without_bars)
        replace_minute_states(conn, with_bars, without_bars)
        load = SessionLoad(
            session=session,
            status=SessionLoadStatus.LOADED,
            provider=MinuteProviderName.ALPACA,
            span_start=window.start,
            span_end=window.end,
            symbols=len(symbols),
            symbols_kept=0,
            bars=bars,
        )
        write_session_load(conn, load)
        clear_staging(conn, session)
    _logger.info("published %s: %d symbols, %d bars", session, len(symbols), bars)
    return PublishResult(PublishOutcome.PUBLISHED, loads=(load,))


__all__ = ["PublishOutcome", "PublishResult", "publish_session"]
