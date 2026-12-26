"""Seed, refresh and compress helpers for the symbol-move tests (slice 176).

Every helper takes the URL of a database a fixture created, never a production
URL. The bars they write are old (2015) so a scheduled cagg policy cannot race
the assertions.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from typing import Any

import psycopg

from manta_trading.constants import SYMBOL_KEYED_ROLLUP_VIEWS

#: Weekdays of one synthetic history: spans two weeks, three months, one quarter.
DAILY_START = date(2015, 1, 5)
DAILY_END = date(2015, 3, 27)

#: The cutoff the split tests use: the old company's last day, a Friday in the
#: middle of February, with E the New York midnight that ends it.
CUTOFF_DAY = date(2015, 2, 13)
CUTOFF_INSTANT = datetime(2015, 2, 14, 5, 0, tzinfo=UTC)


@dataclass(frozen=True)
class MovedTicker:
    """A seeded ticker ``old`` (and the free symbol ``new``) on the session DB."""

    db_url: str
    old: str
    new: str


def weekdays(start: date, end: date) -> list[date]:
    days = (start + timedelta(days=i) for i in range((end - start).days + 1))
    return [day for day in days if day.weekday() < 5]


def daily_time(day: date) -> datetime:
    """Daily bars are stored at 00:00 UTC."""
    return datetime(day.year, day.month, day.day, tzinfo=UTC)


def minute_times() -> list[datetime]:
    """Minute bars around the cutoff and one session after it (UTC)."""
    times: list[datetime] = []
    for day in (date(2015, 2, 10), CUTOFF_DAY):
        base = datetime(day.year, day.month, day.day, 15, 0, tzinfo=UTC)
        times += [base + timedelta(minutes=i) for i in range(6)]
    # The last post-market session runs past 00:00 UTC, still before E.
    times.append(datetime(2015, 2, 14, 0, 30, tzinfo=UTC))
    base = datetime(2015, 2, 17, 15, 0, tzinfo=UTC)
    times += [base + timedelta(minutes=i) for i in range(6)]
    return times


def seed_bars(
    conn: psycopg.Connection[Any],
    symbol: str,
    days: Iterable[date],
    minutes: Iterable[datetime],
) -> None:
    """Insert one flat bar per day and per minute under ``symbol``."""
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, "
            "volume) VALUES (%s, %s, 10.0, 11.0, 9.0, 10.5, 100)",
            [(daily_time(day), symbol) for day in days],
        )
        cur.executemany(
            "INSERT INTO minute_ohlcv (time, symbol, open, high, low, close, "
            "volume, provider) VALUES (%s, %s, 10.0, 11.0, 9.0, 10.5, 100, 'eodhd')",
            [(moment, symbol) for moment in minutes],
        )


def refresh_all_views(conn: psycopg.Connection[Any]) -> None:
    """Refresh every symbol-keyed view over all time, parents first."""
    for view in SYMBOL_KEYED_ROLLUP_VIEWS:
        conn.execute(f"CALL refresh_continuous_aggregate('{view}', NULL, NULL)")  # noqa: S608


def compress_everything(conn: psycopg.Connection[Any]) -> None:
    """Compress every chunk of both bar tables and of each compressible view."""
    targets = ["minute_ohlcv", "daily_ohlcv"]
    for (view,) in conn.execute(
        "SELECT view_name FROM timescaledb_information.continuous_aggregates "
        "WHERE compression_enabled"
    ).fetchall():
        targets.append(view)
    for target in targets:
        conn.execute(
            "SELECT compress_chunk(chunk, if_not_compressed => true) "
            f"FROM show_chunks('{target}') AS chunk"  # noqa: S608
        )


def compressed_views(conn: psycopg.Connection[Any]) -> set[str]:
    """Views whose stored table has at least one compressed chunk."""
    rows = conn.execute(
        "SELECT ca.view_name FROM timescaledb_information.continuous_aggregates ca "
        "JOIN timescaledb_information.chunks ch "
        "  ON ch.hypertable_schema = ca.materialization_hypertable_schema "
        " AND ch.hypertable_name = ca.materialization_hypertable_name "
        "WHERE ch.is_compressed GROUP BY ca.view_name"
    ).fetchall()
    return {row[0] for row in rows}


def view_rows(
    conn: psycopg.Connection[Any], view: str, symbol: str
) -> list[tuple[Any, ...]]:
    """The view's rows for ``symbol``, the symbol column dropped, by bucket."""
    cur = conn.execute(
        f"SELECT * FROM {view} WHERE symbol = %s ORDER BY time_bucket",  # noqa: S608
        (symbol,),
    )
    assert cur.description is not None
    drop = [col.name for col in cur.description].index("symbol")
    return [tuple(v for i, v in enumerate(row) if i != drop) for row in cur.fetchall()]


def bar_rows(
    conn: psycopg.Connection[Any], table: str, symbol: str
) -> list[tuple[Any, ...]]:
    """A bar table's rows for ``symbol``, the symbol column dropped, by time."""
    cur = conn.execute(
        f"SELECT time, open, high, low, close, volume FROM {table} "  # noqa: S608
        "WHERE symbol = %s ORDER BY time",
        (symbol,),
    )
    return [tuple(row) for row in cur.fetchall()]


def seed_instrument(
    conn: psycopg.Connection[Any], symbol: str, *, delisted: bool = False
) -> None:
    """An NYSE-calendar common stock row; ``canonical_id`` is ``{symbol}.US``."""
    conn.execute(
        "INSERT INTO instruments (canonical_id, symbol, asset_class, venue, "
        "trading_calendar_id, eodhd_type, eodhd_exchange, delisted_at_eodhd, "
        "name, first_listing_date, first_data_date) "
        "VALUES (%s, %s, 'equity', 'US', 'NYSE', 'Common Stock', 'NYSE', %s, "
        "%s, %s, %s)",
        (
            f"{symbol}.US",
            symbol,
            delisted,
            f"{symbol} Inc",
            DAILY_START,
            DAILY_START,
        ),
    )


def seed_state_and_gaps(conn: psycopg.Connection[Any], symbol: str) -> None:
    """Fetch state at both granularities and four gap rows around the cutoff.

    ``before`` ends before the cutoff, ``between`` lies after it and before the
    new company's first bar (March), ``spanning`` crosses the cutoff and that
    first bar, and ``minute`` is a minute gap before the cutoff instant.
    """
    for granularity in ("daily", "minute"):
        conn.execute(
            "INSERT INTO acquisition_state (symbol, granularity, provider, "
            "last_attempt_outcome) VALUES (%s, %s, 'eodhd', 'success')",
            (symbol, granularity),
        )
    gaps = [
        ("daily", date(2015, 1, 12), date(2015, 1, 14)),  # before
        ("daily", date(2015, 2, 16), date(2015, 2, 20)),  # after the cutoff
        ("daily", date(2015, 2, 9), date(2015, 3, 4)),  # spanning
        ("minute", date(2015, 2, 10), date(2015, 2, 11)),  # minute, before
    ]
    for granularity, start, end in gaps:
        conn.execute(
            "INSERT INTO data_gaps (symbol, granularity, gap_start, gap_end, "
            "fetch_status) VALUES (%s, %s, %s, %s, 'FAILED_RETRYABLE')",
            (symbol, granularity, daily_time(start), daily_time(end)),
        )


def twin_row(symbol: str) -> dict[str, Any]:
    """The twin's filtered EODHD list row, as ``fetch_v1_universe`` yields it."""
    return {
        "Code": symbol,
        "Name": f"{symbol} Old Co",
        "Type": "Common Stock",
        "Exchange": "NYSE",
        "Currency": "USD",
        "delisted_at_eodhd": True,
    }
