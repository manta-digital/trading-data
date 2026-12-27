"""Build one symbol's published sessions again (slice 180 D11).

Behind ``mt data pull 1m``. Only a session that the ledger lists with bars from
Alpaca can be rebuilt: the minute pass loads the others whole. Each session's trades
are fetched first; then its bars are staged and published in one transaction, so a
killed run leaves nothing staged.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime
from enum import StrEnum
from typing import Any

import psycopg

from manta_trading.constants import (
    ALPACA_LIVE_FIRST_SESSION,
    ALPACA_MINUTE_FIRST_SESSION,
    ALPACA_TRADES_DELAY,
)
from manta_trading.data.acquisition.alpaca_minutes.gap_rows import rewrite_gap_rows
from manta_trading.data.acquisition.alpaca_minutes.identity import (
    is_same_company,
    read_staged_symbols,
)
from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    PUBLISHED_STATUSES,
    PulledSymbol,
    SessionLoadStatus,
    StageResult,
    clear_staging,
    read_session_statuses,
    renew_session_load,
    stage_symbols,
)
from manta_trading.data.acquisition.alpaca_minutes.plan import read_instrument
from manta_trading.data.acquisition.alpaca_minutes.publish_steps import (
    begin_publish,
    delete_bars,
    drop_moved_symbols,
    insert_staged_bars,
)
from manta_trading.data.acquisition.alpaca_minutes.pull import (
    TradesClient,
    fetch_symbols,
)
from manta_trading.data.historical_minute.provider import MinuteProviderName
from manta_trading.data.quality.minute_volume import (
    SessionWindow,
    read_session_windows,
)
from manta_trading.logging import get_logger

_logger = get_logger(__name__)

_NAMED_SESSIONS = 5
"""Sessions an error names for each reason; it counts the others."""


class RebuildRefusedError(ValueError):
    """The rebuild cannot be done as asked. Nothing was fetched."""


class NoMinuteSymbolError(RebuildRefusedError):
    """The ticker is not one that has minute bars. Another one may be."""


class SymbolRebuild(StrEnum):
    """What became of the symbol's bars in one session."""

    REBUILT = "rebuilt"

    OTHER_COMPANY = "other_company"
    """The prices do not fit the stored daily bar, or there is none. In a session of
    the history the ticker may have been another company's. The stored bars stay."""

    NO_BARS = "no_bars"
    """Alpaca has no trades for the symbol, or is not asked for it. The stored bars,
    if any, stay."""


@dataclass(frozen=True, slots=True)
class RebuildReport:
    """What a rebuild did, by session, newest first."""

    sessions: Mapping[date, SymbolRebuild]
    requests: int

    def count(self, what: SymbolRebuild) -> int:
        return sum(1 for one in self.sessions.values() if one is what)


def run_minute_refetch(
    conn: psycopg.Connection[Any],
    client: TradesClient,
    ticker: str,
    *,
    first: date | None = None,
    last: date | None = None,
    now: datetime,
    should_continue: Callable[[], bool] = lambda: True,
) -> RebuildReport:
    """Rebuild ``ticker``'s bars from ``first`` through ``last``.

    Without either date, every session that can be rebuilt is. Raises
    :class:`RebuildRefusedError` before anything is fetched, and otherwise what the
    client and a publish raise. ``conn`` is one of ``connect_loader``.
    """
    symbol = read_instrument(conn, ticker)
    if symbol is None:
        raise NoMinuteSymbolError(f"{ticker} is not a symbol with minute bars")
    windows = read_rebuild_windows(conn, first, last, now)
    done: dict[date, SymbolRebuild] = {}
    requests = 0
    for window in reversed(windows):
        for batch in fetch_symbols(client, window, [symbol], should_continue):
            requests += batch.requests
            (pulled,) = batch.symbols
            done[window.session] = publish_symbol(conn, window, pulled)
    report = RebuildReport(done, requests)
    counts = ", ".join(f"{report.count(what)} {what}" for what in SymbolRebuild)
    _logger.info("%s: %s; %d requests", ticker, counts, requests)
    return report


def read_rebuild_windows(
    conn: psycopg.Connection[Any], first: date | None, last: date | None, now: datetime
) -> list[SessionWindow]:
    """The sessions to rebuild, oldest first.

    With a date, all sessions of the range have to be published ones; one that is
    not is named in the :class:`RebuildRefusedError`.
    """
    windows = read_session_windows(
        conn, first or ALPACA_MINUTE_FIRST_SESSION, last or now.astimezone(UTC).date()
    )
    if last is None:
        windows = [one for one in windows if one.end + ALPACA_TRADES_DELAY <= now]
    if not windows:
        raise RebuildRefusedError("there is no session between these dates")
    statuses = read_session_statuses(conn, windows[0].session, windows[-1].session)
    if first is None and last is None:
        listed = [w for w in windows if statuses.get(w.session) in PUBLISHED_STATUSES]
        if not listed:
            raise RebuildRefusedError("no session has been loaded from Alpaca yet")
        return listed
    refused: defaultdict[str, list[date]] = defaultdict(list)
    for window in windows:
        status = statuses.get(window.session)
        if status not in PUBLISHED_STATUSES:
            refused[_why_not(window.session, status)].append(window.session)
    if refused:
        raise RebuildRefusedError(
            "; ".join(f"{_name(them)}: {why}" for why, them in refused.items())
        )
    return windows


def _why_not(session: date, status: SessionLoadStatus | None) -> str:
    if session < ALPACA_MINUTE_FIRST_SESSION:
        return f"minute bars before {ALPACA_MINUTE_FIRST_SESSION} are not from Alpaca"
    if status is SessionLoadStatus.KEPT:
        return "kept the bars it had, which were closer to its daily volume"
    return "not loaded from Alpaca yet; the minute pass loads whole sessions"


def _name(sessions: list[date]) -> str:
    named = ", ".join(str(session) for session in sessions[:_NAMED_SESSIONS])
    more = len(sessions) - _NAMED_SESSIONS
    return f"{named} and {more} more" if more > 0 else named


def publish_symbol(
    conn: psycopg.Connection[Any], window: SessionWindow, pulled: PulledSymbol
) -> SymbolRebuild:
    """Replace one symbol's bars of a published session.

    One transaction under the publish lock, so it raises as ``publish_session`` does.
    A symbol without new bars keeps the stored ones: there is nothing to correct them
    with, and a ticker that is no longer listed must not lose its past.
    """
    if pulled.result is not StageResult.BARS:
        return SymbolRebuild.NO_BARS
    session, ticker = window.session, pulled.symbol.symbol
    with conn.transaction():
        begin_publish(conn)
        stage_symbols(conn, session, MinuteProviderName.ALPACA, [pulled])
        if drop_moved_symbols(conn, [session]) is not None:
            raise RuntimeError(f"{ticker} changed its ticker while it was fetched")
        taken = session >= ALPACA_LIVE_FIRST_SESSION or any(
            is_same_company(one) for one in read_staged_symbols(conn, window, [ticker])
        )
        if taken:
            delete_bars(conn, window.start, window.end, [ticker])
            insert_staged_bars(conn, session, [ticker])
            rewrite_gap_rows(conn, [window], [ticker])
            renew_session_load(conn, session)
        clear_staging(conn, session, [pulled.symbol.instrument_id])
    return SymbolRebuild.REBUILT if taken else SymbolRebuild.OTHER_COMPANY


__all__ = [
    "NoMinuteSymbolError",
    "RebuildRefusedError",
    "RebuildReport",
    "SymbolRebuild",
    "publish_symbol",
    "read_rebuild_windows",
    "run_minute_refetch",
]
