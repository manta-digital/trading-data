"""A close look at one symbol and session's minutes (slice 178, D6).

:func:`build_scorecard` measures what a provider fault looks like: the ratio to
daily volume, the hours covered, and the same volume repeated after the close.
It reports and does not judge.

The minutes come from a :class:`MinuteSource`. Each source has a function here
that returns its :data:`MinuteReader`.
"""

from __future__ import annotations

import asyncio
from collections import defaultdict
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from functools import partial
from typing import Any

import psycopg

from manta_trading.constants import (
    SCORECARD_REPEAT_MIN_DAILY_SHARE,
    SCORECARD_REPEAT_VOLUME_TOLERANCE,
)
from manta_trading.data.historical_minute.alpaca_trades import (
    AlpacaTradesClient,
    volume_by_minute,
)
from manta_trading.data.historical_minute.data_structures import MinuteVolumeBar
from manta_trading.data.quality.minute_volume import SessionWindow

_AFTER_CLOSE_SHOWN = 3
"""How many of the largest after-close minutes a scorecard holds."""


@dataclass(frozen=True)
class ScorecardRow:
    """The metrics of one symbol and session. Minutes without volume are not in it."""

    minute_volume: int
    daily_volume: Decimal
    minutes: int
    first_minute: datetime
    last_minute: datetime
    outside_extended_hours: int
    after_close: tuple[MinuteVolumeBar, ...]
    """The largest minutes at or after the session close, largest first."""
    repeated_block: tuple[MinuteVolumeBar, ...]
    """Copies of one after-close minute, oldest first; empty when there are none."""

    @property
    def ratio(self) -> Decimal:
        return self.minute_volume / self.daily_volume


def _largest_first(bar: MinuteVolumeBar) -> tuple[int, datetime]:
    return -bar.volume, bar.minute


def _find_repeated_block(
    after_close: Sequence[MinuteVolumeBar], daily_volume: Decimal
) -> tuple[MinuteVolumeBar, ...]:
    """The largest group of after-close minutes that look like one volume repeated.

    Every minute is tried as the largest of a block, so a bigger real print at
    the same price does not hide the copies below it.
    """
    by_price: defaultdict[Decimal, list[MinuteVolumeBar]] = defaultdict(list)
    for bar in after_close:
        if bar.volume >= SCORECARD_REPEAT_MIN_DAILY_SHARE * daily_volume:
            by_price[bar.first_price].append(bar)

    blocks: list[tuple[int, int, list[MinuteVolumeBar]]] = []
    for group in by_price.values():
        for largest in group:
            floor = largest.volume * (1 - SCORECARD_REPEAT_VOLUME_TOLERANCE)
            block = [bar for bar in group if floor <= bar.volume <= largest.volume]
            if len(block) > 1:
                blocks.append((len(block), largest.volume, block))
    if not blocks:
        return ()
    _, _, best = max(blocks, key=lambda found: found[:2])
    return tuple(sorted(best, key=lambda bar: bar.minute))


def build_scorecard(
    window: SessionWindow, daily_volume: Decimal, bars: Sequence[MinuteVolumeBar]
) -> ScorecardRow:
    """Measure one symbol's minutes over ``window``.

    ``daily_volume`` is as traded and above 0, and at least one bar has volume.
    """
    traded = [bar for bar in bars if bar.volume > 0]
    after_close = [bar for bar in traded if bar.minute >= window.close]
    return ScorecardRow(
        minute_volume=sum(bar.volume for bar in traded),
        daily_volume=daily_volume,
        minutes=len(traded),
        first_minute=min(bar.minute for bar in traded),
        last_minute=max(bar.minute for bar in traded),
        outside_extended_hours=sum(
            not window.extended_open <= bar.minute < window.extended_close
            for bar in traded
        ),
        after_close=tuple(sorted(after_close, key=_largest_first)[:_AFTER_CLOSE_SHOWN]),
        repeated_block=_find_repeated_block(after_close, daily_volume),
    )


# ---------------------------------------------------------------------------
# Where the minutes come from
# ---------------------------------------------------------------------------


class MinuteSource(StrEnum):
    """What ``--source`` offers."""

    STORED = "stored"
    ALPACA = "alpaca"


MinuteReader = Callable[[str, SessionWindow], list[MinuteVolumeBar]]
"""Reads one symbol's minutes over a window; empty when it has none."""

_STORED_MINUTES = """
SELECT time
     , volume
     , open
FROM minute_ohlcv
WHERE symbol = %(symbol)s AND time >= %(start)s AND time < %(end)s
ORDER BY time
"""


def stored_reader(conn: psycopg.Connection[Any]) -> MinuteReader:
    """Reads ``minute_ohlcv``; the first price of a bar is its open."""

    def read(symbol: str, window: SessionWindow) -> list[MinuteVolumeBar]:
        rows = conn.execute(
            _STORED_MINUTES,
            {"symbol": symbol, "start": window.start, "end": window.end},
        )
        return [MinuteVolumeBar(*row) for row in rows]

    return read


def alpaca_reader(
    client: AlpacaTradesClient, on_progress: Callable[[str, date, int], None]
) -> MinuteReader:
    """Sums Alpaca's trades. ``on_progress`` gets the trades so far, per page."""

    def read(symbol: str, window: SessionWindow) -> list[MinuteVolumeBar]:
        trades = asyncio.run(
            client.fetch(
                symbol,
                window.start,
                window.end,
                on_page=partial(on_progress, symbol, window.session),
            )
        )
        return volume_by_minute(trades)

    return read
