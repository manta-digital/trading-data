"""The trading calendar a symbol's bars belong to (slice 174)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any
from zoneinfo import ZoneInfo

import psycopg


class UnknownSymbolError(ValueError):
    """``symbol`` has no instrument row: the serving API's "unknown symbol"
    (186 D5), mapped to 404. Bars stored under it cannot be dated."""

    def __init__(self, symbol: str) -> None:
        self.symbol = symbol
        super().__init__(f"Symbol '{symbol}' not found")


@dataclass(frozen=True)
class SymbolCalendar:
    """A symbol's calendar id, its timezone and its holiday bound."""

    calendar_id: str
    zone: ZoneInfo
    holidays_seeded_through: date


def symbol_calendar(conn: psycopg.Connection[Any], symbol: str) -> SymbolCalendar:
    """The calendar of ``symbol``'s instrument, in one query.

    Raises:
        UnknownSymbolError: no instrument row has this symbol.
        ValueError: its instruments have no calendar, or disagree.
    """
    rows = _calendar_rows(conn, symbol)
    if not rows:
        raise UnknownSymbolError(symbol)
    return _one_calendar(symbol, rows)


def symbol_calendar_or_none(
    conn: psycopg.Connection[Any], symbol: str
) -> SymbolCalendar | None:
    """:func:`symbol_calendar`, but ``None`` when ``symbol`` has no instrument
    row or its instruments name no calendar (slice 193 D5).

    Raises:
        ValueError: its instruments disagree.
    """
    rows = _calendar_rows(conn, symbol)
    if not rows or (len(rows) == 1 and rows[0][0] is None):
        return None
    return _one_calendar(symbol, rows)


def _calendar_rows(conn: psycopg.Connection[Any], symbol: str) -> list[tuple[Any, ...]]:
    """The distinct calendars of ``symbol``'s instruments, all ``NULL`` for an
    instrument that names none."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT DISTINCT c.calendar_id, c.timezone, c.holidays_seeded_through "
            "FROM instruments i "
            "LEFT JOIN trading_calendars c ON c.calendar_id = i.trading_calendar_id "
            "WHERE i.symbol = %s",
            (symbol,),
        )
        return cur.fetchall()


def _one_calendar(symbol: str, rows: list[tuple[Any, ...]]) -> SymbolCalendar:
    if len(rows) != 1 or rows[0][0] is None:
        raise ValueError(f"{symbol}: expected one trading calendar, found {rows}")
    calendar_id, zone, bound = rows[0]
    return SymbolCalendar(calendar_id, ZoneInfo(zone), bound)
