"""What a daily read writes about one symbol besides its gap rows: bars and dates."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

import psycopg

from manta_trading.constants import DAILY_BAR_REVISION_DAYS, DAILY_OHLCV_TABLE
from manta_trading.data.acquisition.daemon.bar_prices import (
    UNUSABLE_BAR_ERRORS,
    parse_ohlc_prices,
)
from manta_trading.logging import get_logger

_logger = get_logger(__name__)


def insert_daily_bars(
    conn: psycopg.Connection,
    symbol: str,
    bars: list[dict],
    *,
    zero_is_a_value: bool = False,
) -> set[date]:
    """Store daily bars via COPY; a recent stored bar takes the provider's new values.

    A session's bar is preliminary when first fetched, so within
    ``DAILY_BAR_REVISION_DAYS`` of the newest bar in ``bars`` the provider's
    later answer wins. Older stored bars are never rewritten, and only rows
    whose values differ are. Returns the days with a usable bar.
    """
    by_time: dict[datetime, tuple] = {}
    for bar in bars:
        try:
            bar_date = date.fromisoformat(bar["date"])
            bar_ts = datetime(bar_date.year, bar_date.month, bar_date.day, tzinfo=UTC)
            prices = parse_ohlc_prices(bar, zero_is_a_value=zero_is_a_value)
            # Keyed by session: one statement may not write a row twice.
            by_time[bar_ts] = (
                bar_ts,
                symbol,
                prices["open"],
                prices["high"],
                prices["low"],
                prices["close"],
                int(bar.get("volume") or 0),
            )
        except UNUSABLE_BAR_ERRORS:
            _logger.warning("Skipping malformed daily bar for %s: %r", symbol, bar)

    rows = list(by_time.values())
    if not rows:
        return set()
    revise_from = max(by_time) - timedelta(days=DAILY_BAR_REVISION_DAYS)

    with conn.cursor() as cur:
        cur.execute("""
            CREATE TEMP TABLE IF NOT EXISTS _daily_stage (
                time    TIMESTAMPTZ NOT NULL,
                symbol  TEXT        NOT NULL,
                open    NUMERIC,
                high    NUMERIC,
                low     NUMERIC,
                close   NUMERIC,
                volume  BIGINT
            ) ON COMMIT DROP
        """)
        with cur.copy(
            "COPY _daily_stage (time, symbol, open, high, low, close, volume)"
            " FROM STDIN"
        ) as copy:
            for row in rows:
                copy.write_row(row)
        cur.execute(
            """
            INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume)
            SELECT time, symbol, open, high, low, close, volume FROM _daily_stage
            ON CONFLICT (symbol, time) DO UPDATE
               SET open = EXCLUDED.open,
                   high = EXCLUDED.high,
                   low = EXCLUDED.low,
                   close = EXCLUDED.close,
                   volume = EXCLUDED.volume
             WHERE daily_ohlcv.time >= %s
               AND (daily_ohlcv.open, daily_ohlcv.high, daily_ohlcv.low,
                    daily_ohlcv.close, daily_ohlcv.volume)
                   IS DISTINCT FROM
                   (EXCLUDED.open, EXCLUDED.high, EXCLUDED.low,
                    EXCLUDED.close, EXCLUDED.volume)
            """,
            (revise_from,),
        )
    return {time.date() for time in by_time}


def former_holder_end(conn: psycopg.Connection, symbol: str) -> date | None:
    """The last day on which another company had the ticker, if one is stored.

    It is kept as ``X_old``, ``X_old1`` and so on (176). Every provider may still
    answer for its days under ``X`` (issue #123).
    """
    if "_old" in symbol:
        return None
    former = [f"{symbol}_old", *(f"{symbol}_old{n}" for n in range(1, 10))]
    row = conn.execute(
        "SELECT max(delisted_date) FROM instruments WHERE symbol = ANY(%s)", (former,)
    ).fetchone()
    return None if row is None else row[0]


def own_bars(conn: psycopg.Connection, symbol: str, bars: list[dict]) -> list[dict]:
    """``bars`` without the days of the ticker's former holder."""
    end = former_holder_end(conn, symbol)
    if end is None:
        return bars
    # A bar without a date is left for ``insert_daily_bars`` to report.
    return [bar for bar in bars if bar.get("date", "9999") > end.isoformat()]


def update_first_data_date(
    conn: psycopg.Connection, symbol: str, bars: list[dict]
) -> None:
    dates = [bar["date"] for bar in bars if "date" in bar]
    if not dates:
        return
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE instruments SET first_data_date = %s"
            " WHERE symbol = %s AND first_data_date IS NULL",
            (date.fromisoformat(min(dates)), symbol),
        )


def update_delisted_date_if_needed(
    conn: psycopg.Connection, symbol: str, bars: list[dict]
) -> None:
    """Set ``delisted_date`` on a delisted row that has none.

    The date is the last bar the provider returned; with no bars (it returned
    nothing) it is the last stored daily bar, the column's definition (D5). A
    row with no bar at all keeps a NULL date.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT delisted_at_eodhd FROM instruments WHERE symbol = %s", (symbol,)
        )
        row = cur.fetchone()
    if row is None or not row[0]:
        return
    dates = [bar["date"] for bar in bars if "date" in bar]
    if dates:
        last_bar: date | None = date.fromisoformat(max(dates))
    elif bars:
        return
    else:
        last_bar = last_stored_daily_bar(conn, symbol)
    if last_bar is None:
        return
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE instruments SET delisted_date = %s"
            " WHERE symbol = %s AND delisted_date IS NULL",
            (last_bar, symbol),
        )


def last_stored_daily_bar(conn: psycopg.Connection, symbol: str) -> date | None:
    """The day of the newest daily bar we hold of ``symbol``."""
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT (time AT TIME ZONE 'UTC')::date FROM {DAILY_OHLCV_TABLE} "
            "WHERE symbol = %s ORDER BY time DESC LIMIT 1",
            (symbol,),
        )
        row = cur.fetchone()
    return None if row is None else row[0]
