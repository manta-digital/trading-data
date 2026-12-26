"""Map the backup's symbols to production's (slice 179, design D3).

Since the backup, the daily pass has moved the bars of reused tickers to
``_old`` symbols. The backup's bars still carry the old names, so the restore
renames them as it copies. The map comes from the two ``instruments`` tables:

- *rename*: an instrument has another symbol in production; all its bars take it;
- *split*: an instrument kept its symbol but its data starts later in
  production; its earlier bars take the symbol of the ``_old`` twin that is new
  there.

What fits neither rule is refused before anything is written.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Any

import psycopg
from cutover_172_build import BuildRefused
from psycopg import sql
from psycopg.rows import class_row

from manta_trading.constants import MINUTE_COVERAGE_VIEW, OFF_TAPE_DAY_TZ
from manta_trading.data.universe.symbol_list_diff import twin_base


class MinuteRestoreRefused(BuildRefused):
    """The restore will not write from this state. A ``BuildRefused``, so
    ``run_steps`` records it as a failed step."""


@dataclass(frozen=True)
class Instrument:
    """The columns of ``instruments`` the map is made from."""

    instrument_id: int
    symbol: str
    first_data_date: date | None
    delisted_date: date | None


@dataclass(frozen=True)
class BarDates:
    """First and last ET date on which a symbol has bars in the backup."""

    symbol: str
    first: date
    last: date


@dataclass(frozen=True)
class SymbolMove:
    """The bars of ``old_symbol`` that production holds under ``new_symbol``."""

    old_symbol: str
    new_symbol: str
    before: datetime | None = None
    """For a split, only bars before this instant move. None for a rename."""


@dataclass(frozen=True)
class SymbolMap:
    renames: tuple[SymbolMove, ...]
    splits: tuple[SymbolMove, ...]

    @property
    def moves(self) -> tuple[SymbolMove, ...]:
        return self.renames + self.splits


def build_map(
    backup: Iterable[Instrument],
    production: Iterable[Instrument],
    unlisted: Iterable[BarDates],
) -> SymbolMap:
    """The renames and splits between the two databases.

    ``unlisted`` are the backup's symbols with bars but no instrument. Raises
    :class:`MinuteRestoreRefused` naming every symbol no rule covers.
    """
    before = {i.instrument_id: i for i in backup}
    after = {i.instrument_id: i for i in production}
    new_twins: dict[str, list[Instrument]] = {}
    for instrument in after.values():
        base = twin_base(instrument.symbol)
        if base is not None and instrument.instrument_id not in before:
            new_twins.setdefault(base, []).append(instrument)

    renames: list[SymbolMove] = []
    splits: list[SymbolMove] = []
    refused: list[str] = []
    for old in sorted(before.values(), key=lambda i: i.symbol):
        new = after.get(old.instrument_id)
        if new is None:
            refused.append(f"{old.symbol}: its instrument is gone from production")
        elif new.symbol != old.symbol:
            if twin_base(new.symbol) == old.symbol:
                renames.append(SymbolMove(old.symbol, new.symbol))
            else:
                refused.append(f"{old.symbol}: renamed to {new.symbol}, not an _old")
        elif _starts_later(old, new):
            twins = _twins_between(old, new, new_twins.get(old.symbol, []))
            if len(twins) == 1:
                splits.append(twins[0])
            else:
                names = ", ".join(t.new_symbol for t in twins) or "none"
                refused.append(f"{old.symbol}: split needs one twin, found {names}")
    refused += _outside_their_instrument(
        unlisted, {i.symbol: i for i in after.values()}
    )
    if refused:
        raise MinuteRestoreRefused(
            f"{len(refused)} symbol(s) cannot be mapped: " + "; ".join(refused)
        )
    return SymbolMap(tuple(renames), tuple(splits))


def _starts_later(old: Instrument, new: Instrument) -> bool:
    return (
        old.first_data_date is not None
        and new.first_data_date is not None
        and new.first_data_date > old.first_data_date
    )


def _twins_between(
    old: Instrument, new: Instrument, candidates: list[Instrument]
) -> list[SymbolMove]:
    """The twins whose last day lies between the instrument's two first days.
    Another new ``_old`` row, of a still older company, ends before both."""
    assert old.first_data_date is not None and new.first_data_date is not None
    return [
        SymbolMove(old.symbol, twin.symbol, _end_of_day(twin.delisted_date))
        for twin in candidates
        if twin.delisted_date is not None
        and old.first_data_date <= twin.delisted_date < new.first_data_date
    ]


def _end_of_day(day: date) -> datetime:
    """The midnight ET that ends ``day``: the boundary the daily pass's own
    split uses. The evening session runs past 00:00 UTC."""
    return datetime.combine(day + timedelta(days=1), time(0), tzinfo=OFF_TAPE_DAY_TZ)


def _outside_their_instrument(
    unlisted: Iterable[BarDates], production: Mapping[str, Instrument]
) -> list[str]:
    """Symbols whose bars, without an instrument in the backup, may belong to
    another company than the one production now holds under the name."""
    refused: list[str] = []
    for bars in sorted(unlisted, key=lambda b: b.symbol):
        holder = production.get(bars.symbol)
        if holder is None:
            continue
        starts = holder.first_data_date
        ends = holder.delisted_date
        if starts is None or bars.first < starts or (ends and bars.last > ends):
            refused.append(
                f"{bars.symbol}: bars {bars.first}..{bars.last} lie outside its "
                f"instrument's {starts}..{ends or 'today'}"
            )
    return refused


def read_instruments(conn: psycopg.Connection[Any]) -> list[Instrument]:
    with conn.cursor(row_factory=class_row(Instrument)) as cur:
        return cur.execute(
            "SELECT instrument_id, symbol, first_data_date, delisted_date"
            " FROM instruments"
        ).fetchall()


def read_unlisted(backup: psycopg.Connection[Any]) -> list[BarDates]:
    """The backup's symbols with bars but no instrument, from its coverage view:
    the raw table would have to be read whole."""
    query = sql.SQL(
        "SELECT symbol, (min(first_bucket) AT TIME ZONE {zone})::date AS first,"
        " (max(last_bucket) AT TIME ZONE {zone})::date AS last"
        " FROM {view} c"
        " WHERE NOT EXISTS (SELECT 1 FROM instruments i WHERE i.symbol = c.symbol)"
        " GROUP BY symbol"
    ).format(
        zone=sql.Literal(OFF_TAPE_DAY_TZ.key), view=sql.Identifier(MINUTE_COVERAGE_VIEW)
    )
    with backup.cursor(row_factory=class_row(BarDates)) as cur:
        return cur.execute(query).fetchall()


def read_map(
    backup: psycopg.Connection[Any], production: psycopg.Connection[Any]
) -> SymbolMap:
    return build_map(
        read_instruments(backup), read_instruments(production), read_unlisted(backup)
    )


@dataclass(frozen=True)
class MappedSymbol:
    """SQL that gives a backup row its production symbol: put ``join`` after
    ``FROM <table> <alias>`` and select ``symbol``."""

    symbol: sql.Composed
    join: sql.Composed


def mapped_symbol(symbols: SymbolMap, alias: str, time_column: str) -> MappedSymbol:
    """The map as SQL over the rows of ``alias``. Its values are literals,
    because ``COPY (query)`` takes no parameters."""
    rows = [
        sql.SQL("({}, {}, {}::timestamptz)").format(
            sql.Literal(m.old_symbol), sql.Literal(m.new_symbol), sql.Literal(m.before)
        )
        for m in symbols.moves
    ]
    source = (
        sql.SQL("VALUES ") + sql.SQL(", ").join(rows)
        if rows
        else sql.SQL("SELECT NULL::text, NULL::text, NULL::timestamptz WHERE false")
    )
    old_symbol = sql.Identifier(alias, "symbol")
    return MappedSymbol(
        symbol=sql.SQL(
            "CASE WHEN moved.new_symbol IS NOT NULL"
            " AND (moved.before IS NULL OR {time} < moved.before)"
            " THEN moved.new_symbol ELSE {symbol} END"
        ).format(time=sql.Identifier(alias, time_column), symbol=old_symbol),
        join=sql.SQL(
            " LEFT JOIN ({source}) AS moved(old_symbol, new_symbol, before)"
            " ON moved.old_symbol = {symbol} "
        ).format(source=source, symbol=old_symbol),
    )
