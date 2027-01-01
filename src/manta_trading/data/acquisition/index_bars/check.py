"""Compare what each index's source says with the stored closes (slice 195 D5).

``mt data indexes check`` decides with it whether an index may enter ``sources.yaml``.
The breadth we calculate has nothing to be compared with and is left out.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING, Any

import httpx

from manta_trading.api.http_retry import RetryPolicy
from manta_trading.api.polygon import DailyBar, IndexDays
from manta_trading.constants import (
    INDEX_CLOSE_AGREES,
    INDEX_YIELD_AGREES,
    US_EQUITY_CALENDAR_ID,
)
from manta_trading.data.acquisition.daemon.session_work import SessionToRead
from manta_trading.data.acquisition.index_bars.answers import (
    THREE_TRIES,
    IndexSourceError,
)
from manta_trading.data.acquisition.index_bars.breadth import BREADTH_CODES
from manta_trading.data.acquisition.index_bars.cboe import read_cboe_indexes
from manta_trading.data.acquisition.index_bars.dollar_index import dollar_bars
from manta_trading.data.acquisition.index_bars.polygon_indexes import (
    Bars,
    PolygonDays,
    read_days,
    read_polygon_indexes,
)
from manta_trading.data.acquisition.index_bars.sources import (
    IndexSource,
    IndexSources,
)
from manta_trading.data.acquisition.index_bars.treasury import read_treasury_yields
from manta_trading.data.universe.eodhd_classification import EodhdType
from manta_trading.providers.types import ProviderType

if TYPE_CHECKING:
    import psycopg

type Closes = Mapping[date, Decimal]
type Ask = Callable[[date, datetime], Awaitable[Bars | None]]


@dataclass(frozen=True, slots=True)
class Difference:
    """The session on which source and stored close are furthest apart."""

    source: IndexSource
    day: date
    stored: Decimal
    offered: Decimal

    @property
    def size(self) -> str:
        apart = abs(self.offered - self.stored)
        if _is_yield(self.source):
            return f"{apart:.3f} points"
        return f"{apart / abs(self.stored):.3%}" if self.stored else f"{apart}"


@dataclass
class SourceReport:
    """The indexes of one source."""

    compared: int = 0
    differing: list[Difference] = field(default_factory=list)
    not_stored: list[str] = field(default_factory=list)
    """We hold no close of the sessions compared, so there is nothing to compare."""
    not_offered: list[str] = field(default_factory=list)
    """The source has no value of these sessions."""

    @property
    def unexplained(self) -> list[Difference]:
        return [one for one in self.differing if one.source.differs is None]


@dataclass
class SourceCloses:
    """The closes of every source by our symbol."""

    closes: dict[str, Closes] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)


def checked_sources(kept: IndexSources) -> list[IndexSource]:
    """All but the breadth series."""
    return [
        one
        for one in kept.values()
        if not (one.provider is ProviderType.CALCULATED and one.code in BREADTH_CODES)
    ]


async def read_source_closes(
    polygon: IndexDays,
    sources: Sequence[IndexSource],
    sessions: Sequence[SessionToRead],
    *,
    transport: httpx.AsyncBaseTransport | None = None,
    policy: RetryPolicy = THREE_TRIES,
) -> SourceCloses:
    """Ask every source for ``sessions``. One that fails is in ``errors``."""
    read = SourceCloses()

    def of(provider: ProviderType) -> list[IndexSource]:
        return [one for one in sources if one.provider is provider]

    def add(symbol: str, bars: Mapping[date, DailyBar]) -> None:
        read.closes[symbol] = {day: bar.close for day, bar in bars.items()}

    def to_the_end(ask: Ask) -> Awaitable[PolygonDays]:
        """A session without an answer costs only its own comparison."""
        last = sessions[-1]
        return read_days(ask, sessions, last.day, lambda: True, last.closed_at)

    if group := of(ProviderType.POLYGON):
        ask = partial(read_polygon_indexes, polygon, group)
        days = await to_the_end(ask)
        read.errors.extend(f"Polygon: {error}" for error in days.errors)
        for one in group:
            add(one.symbol, days.bars_of(one.symbol))
    if group := of(ProviderType.CALCULATED):
        days = await to_the_end(polygon.read_currencies)
        read.errors.extend(f"Polygon's currencies: {error}" for error in days.errors)
        for one in group:
            add(one.symbol, dollar_bars(days.answers))
    if group := of(ProviderType.CBOE):
        answers = await read_cboe_indexes(group, policy=policy, transport=transport)
        for symbol, answer in answers.items():
            if isinstance(answer, IndexSourceError):
                read.errors.append(f"{symbol}: {answer}")
            else:
                add(symbol, answer.bars)
    if group := of(ProviderType.TREASURY):
        try:
            yields = await read_treasury_yields(
                group, [one.day for one in sessions], policy=policy, transport=transport
            )
        except IndexSourceError as exc:
            # Named with the other failed sources; the command exits 1 for it.
            read.errors.append(f"the Treasury: {exc}")
        else:
            for symbol, answer in yields.items():
                add(symbol, answer.bars)
    return read


def compare(
    sources: Sequence[IndexSource],
    offered: Mapping[str, Closes],
    stored: Mapping[str, Closes],
    days: Sequence[date],
) -> dict[ProviderType, SourceReport]:
    """Each index's closes of ``days``. One whose source failed is not in it."""
    reports: dict[ProviderType, SourceReport] = {}
    for one in sources:
        report = reports.setdefault(one.provider, SourceReport())
        if one.symbol not in offered:
            continue
        theirs = {
            day: offered[one.symbol][day] for day in days if day in offered[one.symbol]
        }
        ours = stored.get(one.symbol, {})
        both = [day for day in theirs if day in ours]
        if not theirs:
            report.not_offered.append(one.symbol)
        elif not both:
            report.not_stored.append(one.symbol)
        else:
            report.compared += 1
            worst = max(both, key=lambda day: _apart(one, ours[day], theirs[day]))
            if _apart(one, ours[worst], theirs[worst]) > 1:
                report.differing.append(
                    Difference(one, worst, ours[worst], theirs[worst])
                )
    return reports


def _is_yield(source: IndexSource) -> bool:
    return source.provider is ProviderType.TREASURY


def _apart(source: IndexSource, stored: Decimal, offered: Decimal) -> Decimal:
    """How far apart the two are, in units of what still agrees."""
    allowed = (
        INDEX_YIELD_AGREES if _is_yield(source) else abs(stored) * INDEX_CLOSE_AGREES
    )
    apart = abs(offered - stored)
    if not allowed:
        return Decimal("Infinity") if apart else Decimal(0)
    return apart / allowed


def newest_sessions(
    conn: psycopg.Connection[Any], now: datetime, count: int
) -> list[SessionToRead]:
    """The last ``count`` sessions that have closed, oldest first.

    From the calendar alone, so the check also runs before migration 081.
    """
    rows = conn.execute(
        "SELECT session_date, session_close_utc FROM trading_sessions"
        " WHERE calendar_id = %s AND session_close_utc <= %s"
        " ORDER BY session_date DESC LIMIT %s",
        (US_EQUITY_CALENDAR_ID, now, count),
    ).fetchall()
    return [SessionToRead(day, closed_at, owed=False) for day, closed_at in rows[::-1]]


def stored_closes(
    conn: psycopg.Connection[Any], symbols: Sequence[str], since: date
) -> dict[str, dict[date, Decimal]]:
    rows = conn.execute(
        "SELECT symbol, (time AT TIME ZONE 'UTC')::date, close FROM daily_ohlcv"
        " WHERE symbol = ANY(%s) AND time >= %s::timestamp AT TIME ZONE 'UTC'",
        (list(symbols), since),
    ).fetchall()
    closes: dict[str, dict[date, Decimal]] = {}
    for symbol, day, close in rows:
        closes.setdefault(symbol, {})[day] = close
    return closes


def ending_indexes(conn: psycopg.Connection[Any], kept: IndexSources) -> list[str]:
    """The active indexes ``kept`` has no source for. The cutover ends them."""
    rows = conn.execute(
        "SELECT symbol FROM instruments"
        " WHERE eodhd_type = %s AND NOT delisted_at_eodhd AND delisted_date IS NULL"
        " AND symbol <> ALL(%s) ORDER BY symbol",
        (str(EodhdType.INDEX), list(kept)),
    ).fetchall()
    return [row[0] for row in rows]


__all__ = [
    "Difference",
    "SourceCloses",
    "SourceReport",
    "checked_sources",
    "compare",
    "ending_indexes",
    "newest_sessions",
    "read_source_closes",
    "stored_closes",
]
