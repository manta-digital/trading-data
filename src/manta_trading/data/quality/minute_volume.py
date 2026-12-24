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

from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from enum import StrEnum
from statistics import median
from typing import Any

import psycopg

from manta_trading.constants import (
    HEALTH_MINUTE_SESSION_CALENDAR,
    MINUTE_VOLUME_LIQUID_MIN_SHARES,
    MINUTE_VOLUME_MAX_OUT_OF_BAND,
    MINUTE_VOLUME_MIN_SYMBOLS,
    MINUTE_VOLUME_RATIO_MAX,
    MINUTE_VOLUME_RATIO_MIN,
    OVERNIGHT_VOLUME_FIRST_SESSION,
)
from manta_trading.data.quality.off_tape_store import et_day_start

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
    close: datetime | None,
    extended_open: datetime | None,
    extended_close: datetime | None,
    previous_extended_close: datetime | None,
) -> SessionWindow:
    """Apply the span rule (178 D1) to one session's bounds.

    Before ``OVERNIGHT_VOLUME_FIRST_SESSION`` the span is the ET calendar day;
    from it on, the previous session's extended close to this session's. The
    previous *session's*, so Monday takes in Sunday night's trades.
    """
    own_extended_close = _bound(session, "extended close", extended_close)
    if session < OVERNIGHT_VOLUME_FIRST_SESSION:
        start = et_day_start(session).astimezone(UTC)
        end = et_day_start(session + timedelta(days=1)).astimezone(UTC)
    else:
        start = _bound(
            session, "the previous session's extended close", previous_extended_close
        )
        end = own_extended_close
    return SessionWindow(
        session=session,
        start=start,
        end=end,
        close=_bound(session, "session close", close),
        extended_open=_bound(session, "extended open", extended_open),
        extended_close=own_extended_close,
    )


_SESSION_BOUNDS = """
SELECT session_date
     , session_close_utc
     , extended_open_utc
     , extended_close_utc
     , previous_extended_close_utc
FROM (
    SELECT session_date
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
            close=close,
            extended_open=extended_open,
            extended_close=extended_close,
            previous_extended_close=previous_extended_close,
        )
        for session, close, extended_open, extended_close, previous_extended_close in (
            rows
        )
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
