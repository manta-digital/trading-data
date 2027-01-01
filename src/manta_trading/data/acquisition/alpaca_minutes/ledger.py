"""``minute_session_loads`` and the staging tables (slice 180 D4).

The ledger says which sessions are done. The staging tables hold the bars of a
session that is being pulled, and a mark for each symbol that is finished. Every
function runs in the caller's transaction and commits nothing.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable, Sequence
from dataclasses import dataclass
from datetime import date, datetime
from enum import StrEnum
from typing import TYPE_CHECKING, Any

import psycopg

if TYPE_CHECKING:
    from manta_trading.data.historical_minute.trade_bars import TradeBar


class SessionLoadStatus(StrEnum):
    """What became of a session.

    SQL cross-reference: ``minute_session_loads.status``. Migration 074 renders
    the CHECK constraint from this enum.
    """

    LOADED = "loaded"
    """From 2026-12-07 on: there were no other bars worth keeping."""

    REPLACED = "replaced"
    """History: the trade-built bars took the stored ones' place."""

    KEPT = "kept"
    """History: the volume of the stored bars is better. Not tried again."""


PUBLISHED_STATUSES = frozenset({SessionLoadStatus.LOADED, SessionLoadStatus.REPLACED})
"""The session's stored bars are the trade-built ones."""


class StageResult(StrEnum):
    """What the pull of one symbol for one session gave.

    SQL cross-reference: ``minute_stage_symbols.result``. Migration 074 renders
    the CHECK constraint from this enum.
    """

    BARS = "bars"
    NO_TRADES = "no_trades"
    NO_SPELLING = "no_spelling"
    """The ticker has no valid spelling at Alpaca (D8), so it was not asked for."""

    REFUSED = "refused"
    """Alpaca calls the ticker malformed."""


@dataclass(frozen=True, slots=True)
class LoaderSymbol:
    """One of our symbols, by the instrument that holds the ticker now."""

    instrument_id: int
    symbol: str
    held_until: date | None = None
    """For a delisted one the day its listing ended. The ticker may be another
    company's today."""


@dataclass(frozen=True, slots=True)
class PulledSymbol:
    """A finished symbol of a session, ready to be staged."""

    symbol: LoaderSymbol
    result: StageResult
    bars: Sequence[TradeBar] = ()


@dataclass(frozen=True, slots=True)
class SessionLoad:
    """A ledger row, without the time it is written and the refresh stamp."""

    session: date
    status: SessionLoadStatus
    provider: str
    span_start: datetime
    span_end: datetime
    symbols: int
    """Symbols pulled."""
    symbols_kept: int
    """Symbols that kept the bars they had."""
    bars: int
    """Bars written; 0 for a kept session."""
    out_of_band_before: float | None = None
    out_of_band_after: float | None = None


# ---------------------------------------------------------------------------
# The ledger
# ---------------------------------------------------------------------------


def read_session_statuses(
    conn: psycopg.Connection[Any], first: date, last: date
) -> dict[date, SessionLoadStatus]:
    """The sessions from ``first`` through ``last`` that have a ledger row."""
    rows = conn.execute(
        """
        SELECT session_date, status
        FROM minute_session_loads
        WHERE session_date BETWEEN %s AND %s
        """,
        (first, last),
    )
    return {session: SessionLoadStatus(status) for session, status in rows}


def write_session_load(conn: psycopg.Connection[Any], load: SessionLoad) -> None:
    """Add a session's ledger row, dated with this transaction's time.

    A session that has one already is an error: it is loaded only once.
    """
    conn.execute(
        """
        INSERT INTO minute_session_loads
            (session_date, status, provider, span_start, span_end, symbols,
             symbols_kept, bars, out_of_band_before, out_of_band_after, published_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, now())
        """,
        (
            load.session,
            load.status,
            load.provider,
            load.span_start,
            load.span_end,
            load.symbols,
            load.symbols_kept,
            load.bars,
            load.out_of_band_before,
            load.out_of_band_after,
        ),
    )


def renew_session_load(conn: psycopg.Connection[Any], session: date) -> None:
    """Have the refresh job run again for a session whose stored bars changed.

    What the row says about the load stays. Raises :class:`LookupError` if the
    session is not listed with bars from Alpaca.
    """
    renewed = conn.execute(
        "UPDATE minute_session_loads"
        " SET published_at = now(), rollups_refreshed_at = NULL"
        " WHERE session_date = %s AND status = ANY(%s)",
        (session, list(PUBLISHED_STATUSES)),
    ).rowcount
    if renewed != 1:
        raise LookupError(f"session {session} is not listed as published")


# ---------------------------------------------------------------------------
# Staging
# ---------------------------------------------------------------------------


def read_staged_instruments(conn: psycopg.Connection[Any], session: date) -> set[int]:
    """The instruments that are finished for the session."""
    rows = conn.execute(
        "SELECT instrument_id FROM minute_stage_symbols WHERE session_date = %s",
        (session,),
    )
    return {instrument_id for (instrument_id,) in rows}


def read_staged_results(
    conn: psycopg.Connection[Any], session: date
) -> dict[str, StageResult]:
    """The result of each finished symbol of the session, by our ticker."""
    rows = conn.execute(
        """
        SELECT symbol, result
        FROM minute_stage_symbols
        WHERE session_date = %s
        ORDER BY symbol
        """,
        (session,),
    )
    return {symbol: StageResult(result) for symbol, result in rows}


def stage_symbols(
    conn: psycopg.Connection[Any],
    session: date,
    provider: str,
    pulled: Iterable[PulledSymbol],
) -> None:
    """Write the marks and bars of finished symbols.

    Raises ``psycopg.errors.UniqueViolation`` if one is staged already, so a
    second loader cannot add a second set. Call it in a transaction, so that the
    marks and the bars stand or fall together.
    """
    finished = list(pulled)
    with conn.cursor() as cur:
        with cur.copy(
            "COPY minute_stage_symbols (session_date, instrument_id, symbol, result)"
            " FROM STDIN"
        ) as copy:
            for one in finished:
                key = one.symbol
                copy.write_row((session, key.instrument_id, key.symbol, one.result))
        with cur.copy(
            "COPY minute_stage_bars (session_date, instrument_id, time, symbol, open,"
            " high, low, close, volume, off_tape, provider) FROM STDIN"
        ) as copy:
            for one in finished:
                key = one.symbol
                for bar in one.bars:
                    copy.write_row(
                        (
                            session,
                            key.instrument_id,
                            bar.time,
                            key.symbol,
                            bar.open,
                            bar.high,
                            bar.low,
                            bar.close,
                            bar.volume,
                            int(bar.off_tape),
                            provider,
                        )
                    )


def clear_staging(
    conn: psycopg.Connection[Any],
    session: date,
    instrument_ids: Collection[int] | None = None,
) -> None:
    """Delete a session's staged bars and marks, or only those of some instruments."""
    chosen = None if instrument_ids is None else list(instrument_ids)
    for table in ("minute_stage_bars", "minute_stage_symbols"):
        conn.execute(
            f"""
            DELETE FROM {table}
            WHERE session_date = %(session)s
              AND (%(chosen)s::bigint[] IS NULL
                   OR instrument_id = ANY(%(chosen)s::bigint[]))
            """,  # noqa: S608
            {"session": session, "chosen": chosen},
        )


__all__ = [
    "PUBLISHED_STATUSES",
    "LoaderSymbol",
    "PulledSymbol",
    "SessionLoad",
    "SessionLoadStatus",
    "StageResult",
    "clear_staging",
    "read_session_statuses",
    "read_staged_instruments",
    "read_staged_results",
    "renew_session_load",
    "stage_symbols",
    "write_session_load",
]
