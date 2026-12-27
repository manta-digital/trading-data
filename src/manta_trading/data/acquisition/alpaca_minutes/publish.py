"""Move staged bars to ``minute_ohlcv`` (slice 180 D4, D6, D7).

A session from 2026-12-07 on is published by itself, the history a week at a time.
A publish is one transaction. Readers see the old bars or the new ones, and a
publish that fails or is cancelled leaves the staged bars for the next try.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from typing import Any

import psycopg

from manta_trading.data.acquisition.alpaca_minutes.gap_rows import (
    replace_minute_states,
    rewrite_gap_rows,
)
from manta_trading.data.acquisition.alpaca_minutes.identity import (
    SessionJudgement,
    judge_staged_session,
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
from manta_trading.data.acquisition.alpaca_minutes.plan import HistoryWeek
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
    """The ledger has the session, or one of the week's. Its leftover staging is
    cleared; nothing else changed."""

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
        refused = _refuse(conn, [session])
        if refused is not None:
            return refused
        results = _read_results(conn, session)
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


def publish_week(
    conn: psycopg.Connection[Any], week: HistoryWeek, *, today: date
) -> PublishResult:
    """Replace the week's sessions whose staged bars are better, all at once.

    Every session of ``week`` must be fully staged. Each is judged under the lock,
    so that the bars it is compared with are those it replaces. A symbol whose bars
    are not taken keeps its stored bars and gap rows. Raises as
    :func:`publish_session` does. ``today`` bounds the splits applied to volumes.
    """
    sessions = [window.session for window in week.windows]
    with conn.transaction():
        begin_publish(conn)
        refused = _refuse(conn, sessions)
        if refused is not None:
            return refused
        pulled = {session: len(_read_results(conn, session)) for session in sessions}
        judgements = {
            window.session: judge_staged_session(conn, window, today=today)
            for window in week.windows
        }
        _delete_replaced(conn, week, judgements)
        loads = [
            _load_judged(
                conn, window, judgements[window.session], pulled[window.session]
            )
            for window in week.windows
        ]
        for load in loads:
            write_session_load(conn, load)
            clear_staging(conn, load.session)
    for load in loads:
        _logger.info(
            "%s %s: %d symbols, %d of them unchanged, %d bars",
            load.status,
            load.session,
            load.symbols,
            load.symbols_kept,
            load.bars,
        )
    return PublishResult(PublishOutcome.PUBLISHED, loads=tuple(loads))


def _refuse(
    conn: psycopg.Connection[Any], sessions: Sequence[date]
) -> PublishResult | None:
    """Why the sessions cannot be published now, if so. Clears what is stale."""
    listed = [
        session
        for session in read_session_statuses(conn, min(sessions), max(sessions))
        if session in sessions
    ]
    if listed:
        for session in listed:
            clear_staging(conn, session)
        return PublishResult(PublishOutcome.ALREADY_LISTED)
    missing = drop_moved_symbols(conn, sessions)
    if missing is not None:
        return PublishResult(PublishOutcome.SYMBOLS_MOVED, missing=missing)
    return None


def _read_results(
    conn: psycopg.Connection[Any], session: date
) -> dict[str, StageResult]:
    results = read_staged_results(conn, session)
    if not results:
        raise ValueError(f"session {session} has no staged symbols")
    return results


def _delete_replaced(
    conn: psycopg.Connection[Any],
    week: HistoryWeek,
    judgements: Mapping[date, SessionJudgement],
) -> None:
    """Delete the bars that the taken ones replace, and cut their gap rows.

    One statement over a whole week writes a third to a quarter of the database log
    of one per session, so symbols taken in all its sessions go that way. It would
    also delete a session that is not replaced, so then there is no such group.
    """
    taken = {
        window.session: set(judgements[window.session].taken)
        for window in week.windows
        if judgements[window.session].replaced
    }
    all_week: set[str] = set()
    if week.whole and len(taken) == len(week.windows):
        all_week = set.intersection(*taken.values())
    if all_week:
        start = min(window.start for window in week.windows)
        end = max(window.end for window in week.windows)
        delete_bars(conn, start, end, all_week)
        rewrite_gap_rows(conn, week.windows, all_week)
    for window in week.windows:
        rest = taken.get(window.session, set()) - all_week
        if rest:
            delete_bars(conn, window.start, window.end, rest)
            rewrite_gap_rows(conn, [window], rest)


def _load_judged(
    conn: psycopg.Connection[Any],
    window: SessionWindow,
    judgement: SessionJudgement,
    pulled: int,
) -> SessionLoad:
    """Insert the taken bars of a replaced session; the ledger row either way."""
    if judgement.replaced:
        status, taken = SessionLoadStatus.REPLACED, judgement.taken
    else:
        status, taken = SessionLoadStatus.KEPT, ()
    before, after = judgement.share_before, judgement.share_after
    return SessionLoad(
        session=window.session,
        status=status,
        provider=MinuteProviderName.ALPACA,
        span_start=window.start,
        span_end=window.end,
        symbols=pulled,
        symbols_kept=pulled - len(taken),
        bars=insert_staged_bars(conn, window.session, taken) if taken else 0,
        out_of_band_before=None if before is None else float(before),
        out_of_band_after=None if after is None else float(after),
    )


__all__ = ["PublishOutcome", "PublishResult", "publish_session", "publish_week"]
