"""Read the trading calendars and their sessions, one row per calendar date."""

from __future__ import annotations

from typing import Any

import psycopg
from psycopg.rows import dict_row

# Schema columns (migrations 004 and 057), aliased to the names the output
# uses — the same aliases TradingCalendar._ensure_loaded uses.
CALENDARS_LIST_SQL = (
    "SELECT calendar_id,"
    "  exchange_name AS calendar_name,"
    "  timezone,"
    "  market_open AS market_open_time,"
    "  market_close AS market_close_time,"
    "  has_extended_hours,"
    "  extended_open AS extended_open_time,"
    "  extended_close AS extended_close_time,"
    "  holidays_seeded_through "
    "FROM trading_calendars ORDER BY calendar_id"
)


def list_calendars(conn: psycopg.Connection[Any]) -> list[dict[str, Any]]:
    """Every calendar row, ordered by id, under the aliases of the statement."""
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(CALENDARS_LIST_SQL)
        return cur.fetchall()
