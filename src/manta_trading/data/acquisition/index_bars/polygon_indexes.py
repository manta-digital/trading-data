"""Indexes that Polygon publishes, and how several sessions are read (195 D5)."""

from __future__ import annotations

from collections.abc import Awaitable, Callable, Iterable, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime

from manta_trading.api.polygon import DailyBar, IndexDays, PolygonError
from manta_trading.data.acquisition.daemon.session_work import SessionToRead
from manta_trading.data.acquisition.index_bars.answers import index_bar
from manta_trading.data.acquisition.index_bars.sources import IndexSource
from manta_trading.logging import get_logger

_logger = get_logger(__name__)

Bars = dict[str, DailyBar]


async def read_polygon_indexes(
    polygon: IndexDays,
    sources: Iterable[IndexSource],
    session: date,
    closed_at: datetime,
) -> Bars | None:
    """The bars of ``session`` by our symbol; ``None`` while not published yet.

    An index that is not in Polygon's answer is not in the result either.
    """
    found = await polygon.read_indexes(session, closed_at)
    if found is None:
        return None
    return {
        one.symbol: index_bar(found[one.code], one.scale)
        for one in sources
        if one.code in found
    }


@dataclass
class PolygonDays:
    """What Polygon said about several sessions."""

    answers: dict[date, Bars] = field(default_factory=dict)
    unanswered: set[date] = field(default_factory=set)
    """Asked for, or meant to be, without an answer."""
    errors: list[PolygonError] = field(default_factory=list)

    def bars_of(self, key: str) -> dict[date, DailyBar]:
        """The bars of one index or currency by day."""
        return {day: bars[key] for day, bars in self.answers.items() if key in bars}


async def read_days(
    read: Callable[[date, datetime], Awaitable[Bars | None]],
    sessions: Sequence[SessionToRead],
    stored_until: date | None,
    should_continue: Callable[[], bool],
) -> PolygonDays:
    """Read ``sessions``, oldest first.

    The first refusal of a session after ``stored_until``, the newest one we hold of
    this source, ends the reading: with a later one stored, nothing would ask for it
    again. A refused session that we hold already costs only its correction.
    """
    days = PolygonDays()
    for place, session in enumerate(sessions):
        if not should_continue():
            days.unanswered.update(one.day for one in sessions[place:])
            break
        try:
            bars = await read(session.day, session.closed_at)
        except PolygonError as exc:
            _logger.error("the indexes of %s could not be read: %s", session.day, exc)
            days.errors.append(exc)
            days.unanswered.add(session.day)
            if stored_until is None or session.day > stored_until:
                days.unanswered.update(one.day for one in sessions[place:])
                break
            continue
        if bars is None:
            days.unanswered.add(session.day)
        else:
            days.answers[session.day] = bars
    return days


__all__ = ["Bars", "PolygonDays", "read_days", "read_polygon_indexes"]
