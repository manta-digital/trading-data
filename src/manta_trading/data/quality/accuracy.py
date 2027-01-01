"""Hold each session's minute bars against independent sources (issue #1).

After the nightly pull, every session published since it was last checked:

- **volume** against Polygon's daily bars, by the rule of ``minute_volume``;
- **regular-hours prices** against their high and low, liquid symbols only;
- **extended-hours prices** against the bid and ask, on a sample of the bars.

One row a session goes to ``session_accuracy``, and ``mt data health`` judges the
newest ones. A republished session is due again. Nothing here changes a bar.
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any, Final

import httpx
import psycopg

from manta_trading.api.polygon import DailyBar, MarketDays
from manta_trading.constants import (
    ACCURACY_EXTENDED_SAMPLE,
    ACCURACY_FAR_OFF,
    ACCURACY_PRICE_BAND,
    MINUTE_VOLUME_LIQUID_MIN_SHARES,
    MINUTE_VOLUME_MIN_SYMBOLS,
    MINUTE_VOLUME_RATIO_MAX,
)
from manta_trading.data.historical_minute.alpaca_quotes import (
    QuoteRange,
    QuotesClient,
    QuotesError,
)
from manta_trading.data.quality.minute_volume import (
    SessionWindow,
    SymbolVolume,
    judge_session_volume,
    read_session_windows,
)
from manta_trading.data.universe.eodhd_classification import EodhdType
from manta_trading.logging import get_logger
from manta_trading.market.schema.eligible_sql import (
    eligible_high,
    eligible_low,
    has_eligible_price,
)

_logger = get_logger(__name__)

_CONCURRENT_REQUESTS: Final = 16
_EXAMPLES: Final = 5


@dataclass(frozen=True, slots=True)
class MinuteDay:
    """One symbol's session in the minute bars."""

    volume: int
    """Of every stored bar, in the span that the daily volume counts."""
    high: Decimal | None
    """In regular hours, as ``prints=eligible`` serves it; ``None`` without a price."""
    low: Decimal | None


@dataclass(frozen=True, slots=True)
class PricePair:
    """One symbol's regular-hours range in the minute bars, and its daily bar."""

    symbol: str
    minute_high: Decimal
    minute_low: Decimal
    daily_high: Decimal
    daily_low: Decimal
    daily_close: Decimal

    @property
    def distance(self) -> Decimal:
        """How far the high or the low is off, whichever is further, as a share.

        The closing auction trades just after the last regular minute and can set
        the day's high or low, so the daily close counts on the minute side too.
        """
        high = max(self.minute_high, self.daily_close)
        low = min(self.minute_low, self.daily_close)
        return max(abs(high / self.daily_high - 1), abs(low / self.daily_low - 1))


@dataclass(frozen=True, slots=True)
class ExtendedBar:
    """One bar before the open or after the close, as ``prints=eligible`` serves it."""

    symbol: str
    time: datetime
    high: Decimal
    low: Decimal

    def distance(self, quotes: QuoteRange) -> Decimal:
        """How far the bar reaches outside the bid and ask, as a share."""
        return max(self.high / quotes.ask - 1, 1 - self.low / quotes.bid, Decimal(0))


@dataclass(frozen=True, slots=True)
class SessionAccuracy:
    """What the check of one session found."""

    session: date
    checked_at: datetime
    volume_symbols: int
    volume_off: int
    price_symbols: int
    price_off: int
    extended_bars: int
    """Sampled bars that had a bid and ask to compare with."""
    extended_off: int
    extended_far_off: int
    examples: str
    """The worst cases, for whoever looks into a bad session."""


_REGULAR = f"time >= %(open)s AND time < %(close)s AND {has_eligible_price()}"

_DUE = """
SELECT loads.session_date
FROM minute_session_loads AS loads
LEFT JOIN session_accuracy AS checked USING (session_date)
WHERE checked.checked_at IS NULL OR checked.checked_at < loads.published_at
ORDER BY loads.session_date DESC
"""

_MINUTES = f"""
SELECT symbol
     , SUM(volume)::bigint
     , MAX({eligible_high()}) FILTER (WHERE {_REGULAR})
     , MIN({eligible_low()}) FILTER (WHERE {_REGULAR})
FROM minute_ohlcv
WHERE time >= %(start)s AND time < %(end)s
GROUP BY symbol
"""

# Ordered by a hash, so that a session's sample is random but always the same.
_EXTENDED_SAMPLE = f"""
SELECT symbol, time, {eligible_high()}, {eligible_low()}
FROM minute_ohlcv
WHERE time >= %(start)s AND time < %(end)s
  AND NOT (time >= %(open)s AND time < %(close)s)
  AND {has_eligible_price()}
  AND EXISTS (
      SELECT 1
      FROM instruments
      WHERE instruments.symbol = minute_ohlcv.symbol
        AND instruments.eodhd_type <> %(index_type)s
  )
ORDER BY hashtextextended(symbol, extract(epoch FROM time)::bigint), symbol, time
LIMIT %(sample)s
"""

_WRITE = """
INSERT INTO session_accuracy
    (session_date, checked_at, volume_symbols, volume_off, price_symbols, price_off,
     extended_bars, extended_off, extended_far_off, examples)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (session_date) DO UPDATE SET
    checked_at = EXCLUDED.checked_at,
    volume_symbols = EXCLUDED.volume_symbols,
    volume_off = EXCLUDED.volume_off,
    price_symbols = EXCLUDED.price_symbols,
    price_off = EXCLUDED.price_off,
    extended_bars = EXCLUDED.extended_bars,
    extended_off = EXCLUDED.extended_off,
    extended_far_off = EXCLUDED.extended_far_off,
    examples = EXCLUDED.examples
"""


_NEWEST = """
SELECT session_date, checked_at, volume_symbols, volume_off, price_symbols, price_off,
       extended_bars, extended_off, extended_far_off, examples
FROM session_accuracy
ORDER BY session_date DESC
LIMIT %s
"""


def read_newest_results(
    conn: psycopg.Connection[Any], sessions: int
) -> list[SessionAccuracy]:
    """The stored results of the newest checked sessions, newest first."""
    return [SessionAccuracy(*row) for row in conn.execute(_NEWEST, (sessions,))]


def read_due_sessions(conn: psycopg.Connection[Any]) -> list[date]:
    """Sessions published since their last check, newest first."""
    return [row[0] for row in conn.execute(_DUE)]


def check_accuracy(
    conn: psycopg.Connection[Any],
    quotes: QuotesClient,
    days: MarketDays,
    *,
    since: date | None,
    budget: timedelta | None,
    should_continue: Callable[[], bool] = lambda: True,
) -> list[SessionAccuracy]:
    """Check the due sessions from ``since`` on, newest first, and store each result.

    No session is begun once ``budget`` is used up; the others stay due. ``conn``
    must be in autocommit. Raises when the quotes or daily bars cannot be read.
    """
    done: list[SessionAccuracy] = []
    begun = time.monotonic()
    for session in read_due_sessions(conn):
        used = timedelta(seconds=time.monotonic() - begun)
        if not should_continue() or (budget is not None and used >= budget):
            break
        if since is not None and session < since:
            break
        result = check_session(conn, quotes, days, session)
        if result is None:
            _logger.info("accuracy: %s cannot be judged yet", session)
            continue
        _write(conn, result)
        done.append(result)
        _logger.info(
            "accuracy: %s: volume %d of %d off, prices %d of %d, extended hours"
            " %d of %d bars; %s",
            session,
            result.volume_off,
            result.volume_symbols,
            result.price_off,
            result.price_symbols,
            result.extended_off,
            result.extended_bars,
            result.examples,
        )
    return done


def check_session(
    conn: psycopg.Connection[Any],
    quotes: QuotesClient,
    days: MarketDays,
    session: date,
) -> SessionAccuracy | None:
    """Check one session; ``None`` while its daily bars are not published or too few."""
    checked_at = datetime.now(UTC)
    (window,) = read_session_windows(conn, session, session)
    daily = asyncio.run(days.read(session, window.close))
    if daily is None:
        return None
    minutes = _read_minutes(conn, window)
    volumes = [
        SymbolVolume(
            symbol, minutes[symbol].volume if symbol in minutes else None, bar.volume
        )
        for symbol, bar in daily.items()
    ]
    verdict = judge_session_volume(volumes)
    if verdict.with_bars < MINUTE_VOLUME_MIN_SYMBOLS:
        return None
    ratios = [
        (one.symbol, abs(one.minute_volume / one.daily_volume - 1))
        for one in volumes
        if one.minute_volume is not None
        and one.daily_volume >= MINUTE_VOLUME_LIQUID_MIN_SHARES
    ]
    prices = [(one.symbol, one.distance) for one in _pair(daily, minutes)]
    extended = [
        (f"{bar.symbol} {bar.time.astimezone(UTC):%H:%M}", distance)
        for bar, distance in asyncio.run(
            _judge_bars(quotes, _read_extended_sample(conn, window))
        )
    ]
    return SessionAccuracy(
        session=session,
        checked_at=checked_at,
        volume_symbols=verdict.with_bars,
        volume_off=verdict.above + verdict.below,
        price_symbols=len(prices),
        price_off=_count(prices, ACCURACY_PRICE_BAND),
        extended_bars=len(extended),
        extended_off=_count(extended, ACCURACY_PRICE_BAND),
        extended_far_off=_count(extended, ACCURACY_FAR_OFF),
        examples=(
            f"volume: {_worst(ratios, MINUTE_VOLUME_RATIO_MAX - 1)};"
            f" regular: {_worst(prices)}; extended: {_worst(extended)}"
        ),
    )


def _count(distances: Sequence[tuple[str, Decimal]], limit: Decimal) -> int:
    return sum(distance > limit for _, distance in distances)


def _worst(
    distances: Sequence[tuple[str, Decimal]], limit: Decimal = ACCURACY_PRICE_BAND
) -> str:
    """The furthest off, those within ``limit`` left out."""
    off = [one for one in distances if one[1] > limit]
    off.sort(key=lambda one: -one[1])
    return ", ".join(f"{name} {share:.1%}" for name, share in off[:_EXAMPLES]) or "none"


def _read_minutes(
    conn: psycopg.Connection[Any], window: SessionWindow
) -> dict[str, MinuteDay]:
    rows = conn.execute(
        _MINUTES,
        {
            "start": window.start,
            "end": window.end,
            "open": window.open,
            "close": window.close,
        },
    )
    return {symbol: MinuteDay(*rest) for symbol, *rest in rows}


def _pair(
    daily: Mapping[str, DailyBar], minutes: Mapping[str, MinuteDay]
) -> list[PricePair]:
    """The liquid symbols that have a price in regular hours on both sides."""
    return [
        PricePair(symbol, own.high, own.low, bar.high, bar.low, bar.close)
        for symbol, bar in daily.items()
        if bar.volume >= MINUTE_VOLUME_LIQUID_MIN_SHARES
        and bar.low > 0
        and (own := minutes.get(symbol)) is not None
        and own.high is not None
        and own.low is not None
    ]


def _read_extended_sample(
    conn: psycopg.Connection[Any], window: SessionWindow
) -> list[ExtendedBar]:
    rows = conn.execute(
        _EXTENDED_SAMPLE,
        {
            "start": window.extended_open,
            "end": window.extended_close,
            "open": window.open,
            "close": window.close,
            "index_type": EodhdType.INDEX,
            "sample": ACCURACY_EXTENDED_SAMPLE,
        },
    )
    return [ExtendedBar(*row) for row in rows]


async def _judge_bars(
    client: QuotesClient, bars: Sequence[ExtendedBar]
) -> list[tuple[ExtendedBar, Decimal]]:
    """Each bar's distance from the bid and ask; those without quotes left out."""
    places = asyncio.Semaphore(_CONCURRENT_REQUESTS)

    async def judge(http: httpx.AsyncClient, bar: ExtendedBar) -> QuoteRange | None:
        async with places:
            return await client.minute_range(http, bar.symbol, bar.time)

    async with client.open() as http:
        try:
            async with asyncio.TaskGroup() as group:
                tasks = [group.create_task(judge(http, bar)) for bar in bars]
        except* (httpx.HTTPError, QuotesError) as failed:
            raise QuotesError(f"no quotes: {failed.exceptions[0]!r}") from failed
    return [
        (bar, bar.distance(quotes))
        for bar, task in zip(bars, tasks, strict=True)
        if (quotes := task.result()) is not None
    ]


def _write(conn: psycopg.Connection[Any], result: SessionAccuracy) -> None:
    conn.execute(
        _WRITE,
        (
            result.session,
            result.checked_at,
            result.volume_symbols,
            result.volume_off,
            result.price_symbols,
            result.price_off,
            result.extended_bars,
            result.extended_off,
            result.extended_far_off,
            result.examples,
        ),
    )


__all__ = [
    "ExtendedBar",
    "PricePair",
    "SessionAccuracy",
    "check_accuracy",
    "check_session",
    "read_due_sessions",
    "read_newest_results",
]
