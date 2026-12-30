"""Compare a session's minute volume with its daily volume (slice 178).

For one symbol and session the ratio is

    sum of minute volume over the session's span / as-traded daily volume

and it is 1 when the minute bars hold every trade once. :class:`SessionWindow`
says which minutes belong to a session, :func:`read_symbol_volumes` reads both
sides for the whole market, and :func:`judge_session_volume` gives the verdict.
``mt data health`` and ``mt data minute-volume`` both go through these three.

Sums take every stored bar, off-tape marks included: the check judges what was
stored. Nothing here writes; :func:`open_read_only` is the commands' connection.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from enum import StrEnum
from statistics import median
from typing import Any

import psycopg

from manta_trading.constants import (
    HEALTH_MINUTE_SESSION_CALENDAR,
    HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT,
    MINUTE_VOLUME_LIQUID_MIN_SHARES,
    MINUTE_VOLUME_MAX_OUT_OF_BAND,
    MINUTE_VOLUME_MIN_SYMBOLS,
    MINUTE_VOLUME_RATIO_MAX,
    MINUTE_VOLUME_RATIO_MIN,
    OVERNIGHT_VOLUME_FIRST_SESSION,
    OVERNIGHT_VOLUME_LAST_SESSION_BEFORE,
)
from manta_trading.data.adjustment.k_factor import Split, compute_k_factor
from manta_trading.data.kalshi.constants import DB_CONNECT_TIMEOUT_SECONDS
from manta_trading.data.quality.off_tape_store import et_day_start
from manta_trading.data.universe.eodhd_classification import EodhdType

# ---------------------------------------------------------------------------
# Which minutes belong to a session
# ---------------------------------------------------------------------------


class SessionWindowError(ValueError):
    """A session's calendar row lacks a bound its window needs."""


@dataclass(frozen=True)
class SessionWindow:
    """One session's bounds in UTC, and the span its daily volume counts."""

    session: date
    start: datetime
    """Start of the span; a bar at this time is inside."""
    end: datetime
    """End of the span; a bar at this time belongs to the next session."""
    open: datetime
    close: datetime
    extended_open: datetime
    extended_close: datetime

    def contains(self, when: datetime) -> bool:
        return self.start <= when < self.end


def _bound(session: date, name: str, value: datetime | None) -> datetime:
    if value is None:
        raise SessionWindowError(f"session {session}: {name} is missing")
    return value.astimezone(UTC)


def build_session_window(
    session: date,
    *,
    open: datetime | None,
    close: datetime | None,
    extended_open: datetime | None,
    extended_close: datetime | None,
    previous_extended_close: datetime | None,
) -> SessionWindow:
    """Apply the span rule (178 D1) to one session's bounds.

    Before ``OVERNIGHT_VOLUME_FIRST_SESSION`` the span is the ET calendar day;
    from it on, the previous session's extended close to this session's. The
    previous *session's*, so Monday takes in Sunday night's trades. The session
    before it ends at its extended close: its evening is the next one's (180 D4).
    """
    own_extended_close = _bound(session, "extended close", extended_close)
    if session < OVERNIGHT_VOLUME_FIRST_SESSION:
        start = et_day_start(session).astimezone(UTC)
        end = et_day_start(session + timedelta(days=1)).astimezone(UTC)
        if session == OVERNIGHT_VOLUME_LAST_SESSION_BEFORE:
            end = own_extended_close
    else:
        start = _bound(
            session, "the previous session's extended close", previous_extended_close
        )
        end = own_extended_close
    return SessionWindow(
        session=session,
        start=start,
        end=end,
        open=_bound(session, "session open", open),
        close=_bound(session, "session close", close),
        extended_open=_bound(session, "extended open", extended_open),
        extended_close=own_extended_close,
    )


_SESSION_BOUNDS = """
SELECT session_date
     , session_open_utc
     , session_close_utc
     , extended_open_utc
     , extended_close_utc
     , previous_extended_close_utc
FROM (
    SELECT session_date
         , session_open_utc
         , session_close_utc
         , extended_open_utc
         , extended_close_utc
         , LAG(extended_close_utc) OVER (ORDER BY session_date)
               AS previous_extended_close_utc
    FROM trading_sessions
    WHERE calendar_id = %(calendar)s AND session_date <= %(last)s
) AS bounds
WHERE session_date >= %(first)s
ORDER BY session_date
"""


def read_session_windows(
    conn: psycopg.Connection[Any], first: date, last: date
) -> list[SessionWindow]:
    """Windows of every session dated ``first`` through ``last``, oldest first.

    Empty when the range holds no session. The previous session is found even
    when it lies before ``first``.
    """
    rows = conn.execute(
        _SESSION_BOUNDS,
        {"calendar": HEALTH_MINUTE_SESSION_CALENDAR, "first": first, "last": last},
    ).fetchall()
    return [
        build_session_window(
            session,
            open=open_,
            close=close,
            extended_open=extended_open,
            extended_close=extended_close,
            previous_extended_close=previous_extended_close,
        )
        for (
            session,
            open_,
            close,
            extended_open,
            extended_close,
            previous_extended_close,
        ) in rows
    ]


# ---------------------------------------------------------------------------
# The rule
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SymbolVolume:
    """Both volumes of one symbol and session, in shares as traded that day."""

    symbol: str
    minute_volume: int | None
    """``None`` when the symbol has no minute bars in the span."""
    daily_volume: Decimal


class VolumeStatus(StrEnum):
    """Outcome of judging a session; the first that applies, in this order."""

    NO_DAILY_BARS = "no_daily_bars"
    NO_MINUTE_BARS = "no_minute_bars"
    TOO_FEW_SYMBOLS = "too_few_symbols"
    OUT_OF_BAND = "out_of_band"
    IN_BAND = "in_band"


@dataclass(frozen=True)
class SessionVerdict:
    """A session's status and the counts behind it, liquid symbols only."""

    status: VolumeStatus
    with_bars: int = 0
    above: int = 0
    below: int = 0
    without_bars: int = 0
    median_ratio: Decimal | None = None
    """``None`` when no liquid symbol has minute bars."""

    @property
    def out_of_band_share(self) -> Decimal:
        """Share of the judged symbols outside the band. Needs ``with_bars``."""
        return Decimal(self.above + self.below) / self.with_bars


def judge_session_volume(volumes: Sequence[SymbolVolume]) -> SessionVerdict:
    """Judge one session from both volumes of each of its symbols (178 D2, D3).

    Pure, and blind to where the minutes came from.
    """
    if not volumes:
        return SessionVerdict(VolumeStatus.NO_DAILY_BARS)
    if all(volume.minute_volume is None for volume in volumes):
        return SessionVerdict(VolumeStatus.NO_MINUTE_BARS)

    liquid = [v for v in volumes if v.daily_volume >= MINUTE_VOLUME_LIQUID_MIN_SHARES]
    ratios = [
        v.minute_volume / v.daily_volume for v in liquid if v.minute_volume is not None
    ]
    counts = SessionVerdict(
        VolumeStatus.TOO_FEW_SYMBOLS,
        with_bars=len(ratios),
        above=sum(ratio > MINUTE_VOLUME_RATIO_MAX for ratio in ratios),
        below=sum(ratio < MINUTE_VOLUME_RATIO_MIN for ratio in ratios),
        without_bars=len(liquid) - len(ratios),
        median_ratio=median(ratios) if ratios else None,
    )
    if counts.with_bars < MINUTE_VOLUME_MIN_SYMBOLS:
        return counts
    in_band = counts.out_of_band_share <= MINUTE_VOLUME_MAX_OUT_OF_BAND
    return replace(
        counts, status=VolumeStatus.IN_BAND if in_band else VolumeStatus.OUT_OF_BAND
    )


# ---------------------------------------------------------------------------
# Reading both volumes
# ---------------------------------------------------------------------------


def open_read_only(db_url: str) -> psycopg.Connection[Any]:
    """A connection that cannot write, with a bounded connect and statement time.

    Both limits are session options, so they hold in autocommit too.
    """
    return psycopg.connect(
        db_url,
        autocommit=True,
        connect_timeout=DB_CONNECT_TIMEOUT_SECONDS,
        options=(
            "-c default_transaction_read_only=on "
            f"-c statement_timeout={HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT}"
        ),
    )


# EXISTS, not a join: instruments.symbol is not unique.
_MARKET_VOLUMES = """
WITH minute_sum AS (
    SELECT symbol
         , SUM(volume)::bigint AS volume
    FROM minute_ohlcv
    WHERE time >= %(start)s AND time < %(end)s
    GROUP BY symbol
)
SELECT daily.symbol
     , minute_sum.volume
     , daily.volume
FROM daily_ohlcv AS daily
LEFT JOIN minute_sum ON minute_sum.symbol = daily.symbol
WHERE daily.time = %(daily_time)s
  AND EXISTS (
      SELECT 1
      FROM instruments
      WHERE instruments.symbol = daily.symbol
        AND instruments.eodhd_type <> %(index_type)s
  )
ORDER BY daily.symbol
"""

_DAILY_VOLUME = """
SELECT volume
FROM daily_ohlcv
WHERE symbol = %(symbol)s AND time = %(daily_time)s
"""

_LATER_SPLITS = """
SELECT symbol
     , ex_date
     , ratio_to
     , ratio_from
FROM splits
WHERE ex_date > %(session)s
  AND ex_date <= %(today)s
  AND (%(symbol)s::text IS NULL OR symbol = %(symbol)s)
"""


def daily_bar_time(session: date) -> datetime:
    """The timestamp a session's daily bar is stored under."""
    return datetime.combine(session, time(0), tzinfo=UTC)


def _read_later_splits(
    conn: psycopg.Connection[Any],
    session: date,
    today: date,
    symbol: str | None = None,
) -> dict[str, list[Split]]:
    """Splits after the session and up to ``today``, by symbol."""
    splits: defaultdict[str, list[Split]] = defaultdict(list)
    params = {"session": session, "today": today, "symbol": symbol}
    for name, ex_date, ratio_to, ratio_from in conn.execute(_LATER_SPLITS, params):
        splits[name].append(Split(name, ex_date, ratio_to, ratio_from))
    return splits


def _as_traded(
    symbol: str, session: date, stored: int, splits: Iterable[Split]
) -> Decimal:
    """Stored daily volume, which is in current shares, in that day's shares."""
    return stored * compute_k_factor(symbol, session, splits, [], {})


def read_symbol_volumes(
    conn: psycopg.Connection[Any], window: SessionWindow, *, today: date
) -> list[SymbolVolume]:
    """Both volumes of every stock and ETF with a daily bar for the session."""
    rows = conn.execute(
        _MARKET_VOLUMES,
        {
            "start": window.start,
            "end": window.end,
            "daily_time": daily_bar_time(window.session),
            "index_type": EodhdType.INDEX,
        },
    ).fetchall()
    splits = _read_later_splits(conn, window.session, today)
    return [
        SymbolVolume(
            symbol,
            minute_volume,
            _as_traded(symbol, window.session, stored, splits.get(symbol, ())),
        )
        for symbol, minute_volume, stored in rows
    ]


def read_daily_volume(
    conn: psycopg.Connection[Any], symbol: str, session: date, *, today: date
) -> Decimal | None:
    """One symbol's as-traded daily volume; ``None`` without a daily bar."""
    row = conn.execute(
        _DAILY_VOLUME, {"symbol": symbol, "daily_time": daily_bar_time(session)}
    ).fetchone()
    if row is None:
        return None
    splits = _read_later_splits(conn, session, today, symbol)
    return _as_traded(symbol, session, row[0], splits.get(symbol, ()))
