"""A close look at one symbol and session's minutes (slice 178, D6).

:func:`build_scorecard` measures what a provider fault looks like: the ratio to
daily volume, the hours covered, and the same volume repeated after the close.
It reports and does not judge.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from manta_trading.constants import (
    SCORECARD_REPEAT_MIN_DAILY_SHARE,
    SCORECARD_REPEAT_VOLUME_TOLERANCE,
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
