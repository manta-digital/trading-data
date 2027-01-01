"""Market breadth, calculated from our own daily bars (slice 195 D6).

Twelve series: for the common stocks listed on NYSE and for those on NASDAQ how many
closed up, down and unchanged, the volume of the first two, and the Arms index (TRIN).
A stock counts on a day when it has a bar of that session and of the one before,
whether or not it was delisted later.

Volumes are in millions of shares, as in EODHD's series: ``daily_ohlcv`` has room for
eight digits before the point, and NYSE alone trades some four billion shares a day.
"""

from __future__ import annotations

from collections.abc import Collection, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any, Final

from manta_trading.api.polygon import DailyBar
from manta_trading.constants import BREADTH_FIRST_SESSION, US_EQUITY_CALENDAR_ID
from manta_trading.data.acquisition.index_bars.answers import (
    IndexAnswer,
    close_only_bar,
)
from manta_trading.data.acquisition.index_bars.sources import IndexSource
from manta_trading.data.universe.eodhd_classification import EodhdType
from manta_trading.providers.types import ProviderType

if TYPE_CHECKING:
    import psycopg

_MILLION: Final = 1_000_000

_COUNTS_SQL: Final = f"""
WITH answered AS (
    SELECT session.session_date AS day, read.session_date IS NOT NULL AS answered
    FROM trading_sessions AS session
    LEFT JOIN daily_session_reads AS read USING (session_date)
    WHERE session.calendar_id = '{US_EQUITY_CALENDAR_ID}'
), pair AS (
    SELECT day, before
    FROM (SELECT day, answered,
                 lag(day) OVER earlier AS before,
                 lag(answered) OVER earlier AS before_answered
          FROM answered WINDOW earlier AS (ORDER BY day)) AS session
    WHERE answered AND before_answered
      AND day = ANY(%(days)s) AND day >= %(first)s
), counted AS (
    SELECT symbol, eodhd_exchange AS exchange FROM instruments
    WHERE eodhd_type = '{EodhdType.COMMON_STOCK}'
      AND eodhd_exchange = ANY(%(exchanges)s)
), bar AS MATERIALIZED (
    SELECT (time AT TIME ZONE 'UTC')::date AS day, symbol, exchange, close, volume
    FROM daily_ohlcv JOIN counted USING (symbol)
    WHERE time >= (SELECT min(before) FROM pair)::timestamp AT TIME ZONE 'UTC'
      AND time <= (SELECT max(day) FROM pair)::timestamp AT TIME ZONE 'UTC'
), move AS (
    SELECT today.exchange, pair.day,
           -- Stored volume is in today's shares; what traded is wanted.
           today.volume / coalesce(split.after, 1) AS volume,
           sign(today.close
                - round(yesterday.close / coalesce(split.between, 1), 4)) AS direction
    FROM pair
    JOIN bar AS today ON today.day = pair.day
    JOIN bar AS yesterday
      ON yesterday.day = pair.before AND yesterday.symbol = today.symbol
    LEFT JOIN LATERAL (
        SELECT exp(sum(ln(ratio_to::numeric / ratio_from))
                   FILTER (WHERE ex_date > pair.day)) AS after,
               exp(sum(ln(ratio_to::numeric / ratio_from))
                   FILTER (WHERE ex_date <= pair.day)) AS between
        FROM splits
        WHERE splits.symbol = today.symbol AND splits.ex_date > pair.before
    ) AS split ON true
)
SELECT exchange, day,
       count(*) FILTER (WHERE direction > 0), count(*) FILTER (WHERE direction < 0),
       count(*) FILTER (WHERE direction = 0),
       coalesce(sum(volume) FILTER (WHERE direction > 0), 0) / {_MILLION},
       coalesce(sum(volume) FILTER (WHERE direction < 0), 0) / {_MILLION}
FROM move
GROUP BY exchange, day
"""


@dataclass(frozen=True, slots=True)
class BreadthDay:
    """One exchange's day. Volumes are in millions of shares."""

    up: int
    down: int
    unchanged: int
    volume_up: Decimal
    volume_down: Decimal

    def trin(self) -> Decimal | None:
        """(up / down) / (volume up / volume down); ``None`` if a divisor is zero."""
        if not (self.down and self.volume_up and self.volume_down):
            return None
        return (Decimal(self.up) / self.down) / (self.volume_up / self.volume_down)

    def values(self) -> tuple[Decimal | None, ...]:
        """In the order of :data:`EXCHANGE_CODES`."""
        return (
            Decimal(self.up),
            Decimal(self.down),
            Decimal(self.unchanged),
            self.volume_up,
            self.volume_down,
            self.trin(),
        )


EXCHANGE_CODES: Final = {
    "NYSE": ("ADVN", "DECN", "UNCN", "AVVN", "DVCN", "TRIN"),
    "NASDAQ": ("ADVQ", "DECQ", "UNCQ", "AVVQ", "DVCQ", "TRINQ"),
}
"""By listing exchange, as ``instruments.eodhd_exchange`` has it, the codes of up, down
and unchanged stocks, volume up and down, and TRIN. ``NYSE ARCA``, ``NYSE MKT`` and
``AMEX`` are other exchanges."""

BREADTH_CODES: Final = frozenset(
    code for codes in EXCHANGE_CODES.values() for code in codes
)


def is_breadth(source: IndexSource) -> bool:
    """Whether ``source`` is a breadth series; what else we calculate is the dollar
    index."""
    return source.provider is ProviderType.CALCULATED and source.code in BREADTH_CODES


def count_breadth(
    conn: psycopg.Connection[Any], days: Collection[date]
) -> dict[tuple[str, date], BreadthDay]:
    """What the stocks of each exchange did on each of ``days``.

    A day is left out unless Polygon has answered for it and for the session before
    (``daily_session_reads``), and if it is before ``BREADTH_FIRST_SESSION``.
    """
    rows = conn.execute(
        _COUNTS_SQL,
        {
            "days": list(days),
            "first": BREADTH_FIRST_SESSION,
            "exchanges": list(EXCHANGE_CODES),
        },
    ).fetchall()
    return {(exchange, day): BreadthDay(*counts) for exchange, day, *counts in rows}


def breadth_days_to_do(
    conn: psycopg.Connection[Any], symbols: Sequence[str]
) -> list[date]:
    """The answered sessions on which one of ``symbols`` has neither a bar nor a gap
    row: new ones, and older ones whose stock bars came late."""
    rows = conn.execute(
        f"""
        WITH answered AS (
            SELECT session.session_date AS day, session.session_open_utc AS opened
            FROM trading_sessions AS session
            JOIN daily_session_reads USING (session_date)
            WHERE session.calendar_id = '{US_EQUITY_CALENDAR_ID}'
              AND session.session_date >= %(first)s
        ), bar AS (
            SELECT symbol, (time AT TIME ZONE 'UTC')::date AS day FROM daily_ohlcv
            WHERE symbol = ANY(%(symbols)s)
              AND time >= %(first)s::timestamp AT TIME ZONE 'UTC'
        )
        SELECT DISTINCT answered.day
        FROM answered CROSS JOIN unnest(%(symbols)s::text[]) AS series(symbol)
        LEFT JOIN bar ON bar.symbol = series.symbol AND bar.day = answered.day
        WHERE bar.symbol IS NULL
          AND NOT EXISTS (SELECT 1 FROM data_gaps AS gap
                          WHERE gap.symbol = series.symbol
                            AND gap.granularity = 'daily'
                            AND answered.opened BETWEEN gap.gap_start AND gap.gap_end)
        ORDER BY answered.day
        """,
        {"symbols": list(symbols), "first": BREADTH_FIRST_SESSION},
    ).fetchall()
    return [row[0] for row in rows]


def read_breadth(
    conn: psycopg.Connection[Any],
    sources: Sequence[IndexSource],
    days: Collection[date],
) -> dict[str, IndexAnswer]:
    """The breadth series among ``sources`` on ``days``, by our symbol."""
    values: dict[str, dict[date, DailyBar]] = {code: {} for code in BREADTH_CODES}
    for (exchange, day), counts in count_breadth(conn, days).items():
        for code, value in zip(EXCHANGE_CODES[exchange], counts.values(), strict=True):
            if value is not None:
                values[code][day] = close_only_bar(value)
    return {
        one.symbol: IndexAnswer(values[one.code], close_only=True)
        for one in sources
        if one.code in values
    }


__all__ = [
    "BREADTH_CODES",
    "EXCHANGE_CODES",
    "BreadthDay",
    "breadth_days_to_do",
    "count_breadth",
    "is_breadth",
    "read_breadth",
]
