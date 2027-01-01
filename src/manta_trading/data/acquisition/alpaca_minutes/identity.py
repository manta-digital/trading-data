"""Which staged bars of a history session are taken (slice 180 D7).

Tickers are reused, so a symbol's staged bars are taken only when their prices fit
its stored daily bar. The session
is replaced unless that takes its minute volume further from its daily volume.
Nothing here writes.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, time
from decimal import Decimal
from typing import Any

import psycopg

from manta_trading.constants import (
    ALPACA_IDENTITY_FAR_TOLERANCE,
    ALPACA_IDENTITY_TOLERANCE,
)
from manta_trading.data.quality.minute_volume import (
    SessionVerdict,
    SessionWindow,
    SymbolVolume,
    VolumeStatus,
    judge_session_volume,
    read_symbol_volumes,
)


@dataclass(frozen=True, slots=True)
class PriceRange:
    """The highest and the lowest price of a symbol's session."""

    high: Decimal
    low: Decimal


@dataclass(frozen=True, slots=True)
class StagedSymbol:
    """A symbol's staged session next to its stored daily bar."""

    symbol: str
    volume: int
    """Of every staged bar in the session's span, marked ones included."""
    regular: PriceRange | None
    """Of the unmarked bars in regular hours; ``None`` when there are none."""
    daily: PriceRange | None
    """``None`` when no daily bar is stored."""


@dataclass(frozen=True, slots=True)
class SessionJudgement:
    """Whether a history session is replaced, and by which symbols' bars."""

    replaced: bool
    taken: tuple[str, ...]
    """The symbols whose staged bars belong to the same company."""
    share_before: Decimal | None
    """Share of symbols out of band with the stored minutes. ``None`` if there are
    too few to judge."""
    share_after: Decimal | None
    """The same once the taken bars are in."""


_JUDGED = frozenset({VolumeStatus.IN_BAND, VolumeStatus.OUT_OF_BAND})


def is_same_company(staged: StagedSymbol) -> bool:
    """Whether the staged price range is the daily bar's.

    One end has to fit closely. The other may lie further off: a single odd lot or a
    late report is enough for that, and would keep a whole day of older bars.
    """
    if staged.regular is None or staged.daily is None:
        return False
    if staged.daily.high <= 0 or staged.daily.low <= 0:
        return False
    near, far = sorted(
        (
            abs(staged.regular.high / staged.daily.high - 1),
            abs(staged.regular.low / staged.daily.low - 1),
        )
    )
    return near <= ALPACA_IDENTITY_TOLERANCE and far <= ALPACA_IDENTITY_FAR_TOLERANCE


def judge_replacement(
    stored: Sequence[SymbolVolume], taken: Mapping[str, int]
) -> SessionJudgement:
    """Judge a session with its stored volumes, then with those of the taken bars.

    ``taken`` maps each symbol whose staged bars are taken to their volume. A
    session without a single stored minute has nothing to keep, so there it is
    enough that the new bars can be judged.
    """
    before = judge_session_volume(stored)
    after = judge_session_volume(
        [
            replace(one, minute_volume=taken.get(one.symbol, one.minute_volume))
            for one in stored
        ]
    )
    share_before, share_after = _share(before), _share(after)
    if share_after is None:
        replaced = False
    elif share_before is None:
        replaced = before.status is VolumeStatus.NO_MINUTE_BARS
    else:
        # The same volume is no reason to keep the stored bars: a session is
        # loaded again when a rule for prices has changed (issue #114).
        replaced = bool(taken) and share_after <= share_before
    return SessionJudgement(replaced, tuple(sorted(taken)), share_before, share_after)


def _share(verdict: SessionVerdict) -> Decimal | None:
    return verdict.out_of_band_share if verdict.status in _JUDGED else None


_STAGED = """
WITH staged AS (
    SELECT symbol
         , SUM(volume)::bigint AS volume
         , MAX(high) FILTER (WHERE is_regular) AS high
         , MIN(low) FILTER (WHERE is_regular) AS low
    FROM (
        SELECT symbol
             , volume
             , high
             , low
             , off_tape = 0 AND time >= %(open)s AND time < %(close)s
                   AS is_regular
        FROM minute_stage_bars
        WHERE session_date = %(session)s
          AND (%(symbols)s::text[] IS NULL OR symbol = ANY(%(symbols)s))
    ) AS bars
    GROUP BY symbol
)
SELECT staged.symbol
     , staged.volume
     , staged.high
     , staged.low
     , daily.high
     , daily.low
FROM staged
LEFT JOIN daily_ohlcv AS daily
    ON daily.symbol = staged.symbol AND daily.time = %(daily_time)s
ORDER BY staged.symbol
"""


def read_staged_symbols(
    conn: psycopg.Connection[Any],
    window: SessionWindow,
    symbols: Sequence[str] | None = None,
) -> list[StagedSymbol]:
    """The symbols with staged bars for the session, or those of ``symbols``."""
    rows = conn.execute(
        _STAGED,
        {
            "session": window.session,
            "open": window.open,
            "close": window.close,
            "daily_time": datetime.combine(window.session, time(0), tzinfo=UTC),
            "symbols": None if symbols is None else list(symbols),
        },
    )
    return [
        StagedSymbol(
            symbol, volume, _price_range(high, low), _price_range(daily_high, daily_low)
        )
        for symbol, volume, high, low, daily_high, daily_low in rows
    ]


def _price_range(high: Decimal | None, low: Decimal | None) -> PriceRange | None:
    return None if high is None or low is None else PriceRange(high, low)


def judge_staged_session(
    conn: psycopg.Connection[Any], window: SessionWindow, *, today: date
) -> SessionJudgement:
    """Judge a fully staged history session. ``today`` bounds the splits applied."""
    taken = {
        staged.symbol: staged.volume
        for staged in read_staged_symbols(conn, window)
        if is_same_company(staged)
    }
    return judge_replacement(read_symbol_volumes(conn, window, today=today), taken)


__all__ = [
    "PriceRange",
    "SessionJudgement",
    "StagedSymbol",
    "is_same_company",
    "judge_replacement",
    "judge_staged_session",
    "read_staged_symbols",
]
