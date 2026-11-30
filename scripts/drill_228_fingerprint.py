"""The row-table comparisons of the slice 228 restore drill (TD3).

Restored against production, rows are counted per ``unit_id``, for the units
the restored database holds (slice 925). A base backup is older than
production, and a purchase made since adds rows with old event times, so no
time bound separates them; every row carries the unit that wrote it. Units
production has since superseded are skipped.

Rebuilt against restored, a fingerprint is compared. Per
``(instrument_id, UTC day of ts_event)`` it returns the row count and the md5 of
the rows' text in key order. Two equal fingerprint sets mean the same rows in
every group; compression state is not part of the claim.

The hashed columns come from ``storage_columns.py``, never typed here, so a
column added to the contract is hashed automatically. ``unit_id`` is left
out: a rebuild numbers units in adopt order, so it is not comparable across
databases. TD4 checks which unit wrote each row, through the ledger.

Slice 302 adds ``tick_ohlcv_1m`` beside ``tick_trade``: the same query shape
over the bar table's columns (``BAR_1M_COLUMNS``) and key. Slice 303 adds
``tick_statistics`` the same way (``STATISTICS_COLUMNS``), grouped by the
record's receive time (``ts_recv``), the column the table is partitioned on.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Any

import psycopg
from drill_228_bookkeeping import pin_text_settings
from psycopg import sql

from manta_trading.data.tick.bar_constants import (
    BAR_1M_COLUMNS,
    BAR_1M_KEY,
    BAR_1M_TABLE,
)
from manta_trading.data.tick.statistics_constants import (
    STATISTICS_COLUMNS,
    STATISTICS_KEY,
    STATISTICS_TABLE,
)
from manta_trading.data.tick.storage_columns import (
    TICK_TRADE_COLUMNS,
    TICK_TRADE_DERIVED_COLUMNS,
    TICK_TRADE_KEY,
)
from manta_trading.market.schema.migrations.tick import interval_to_ns

TABLE = "tick_trade"
#: Every fingerprinted row table, each with its key (the hash's row order).
FINGERPRINTED_KEYS: dict[str, tuple[str, ...]] = {
    TABLE: tuple(TICK_TRADE_KEY),
    BAR_1M_TABLE: BAR_1M_KEY,
    STATISTICS_TABLE: STATISTICS_KEY,
}
#: The time column each table's day groups are cut from (integer ns, UTC).
TIME_COLUMNS: dict[str, str] = {
    TABLE: "ts_event",
    BAR_1M_TABLE: "ts_event",
    STATISTICS_TABLE: "ts_recv",
}
#: Identity values that differ between databases holding the same rows.
EXCLUDED_COLUMNS: frozenset[str] = frozenset({"unit_id"})
#: The column naming a group's instrument.
INSTRUMENT_COLUMN = "instrument_id"
_NS_PER_DAY = interval_to_ns(timedelta(days=1))
_EPOCH = date(1970, 1, 1)

Group = tuple[int, date]
Fingerprint = dict[Group, tuple[int, str]]


def hashed_columns(
    trade_columns: Mapping[str, str] = TICK_TRADE_COLUMNS,
    derived_columns: Iterable[str] = TICK_TRADE_DERIVED_COLUMNS,
) -> list[str]:
    """Every ``tick_trade`` column, in table order, except the excluded ones."""
    columns = [*trade_columns.values(), *derived_columns]
    return [c for c in columns if c not in EXCLUDED_COLUMNS]


def bar_hashed_columns() -> list[str]:
    """Every ``tick_ohlcv_1m`` column, in table order, except the excluded ones."""
    return [c for c in BAR_1M_COLUMNS if c not in EXCLUDED_COLUMNS]


def statistics_hashed_columns() -> list[str]:
    """Every ``tick_statistics`` column, in table order, except the excluded ones."""
    return [c for c in STATISTICS_COLUMNS if c not in EXCLUDED_COLUMNS]


def fingerprint_sql(columns: Iterable[str], table: str = TABLE) -> sql.Composed:
    """Per-group count and md5 over ``columns``, ordered by the table's key."""
    row = sql.SQL(", ").join(sql.Identifier(c) for c in columns)
    order = sql.SQL(", ").join(sql.Identifier(c) for c in FINGERPRINTED_KEYS[table])
    time = sql.Identifier(TIME_COLUMNS[table])
    instrument = sql.Identifier(INSTRUMENT_COLUMN)
    return sql.SQL(
        "SELECT {instrument}, {time} / {ns_per_day} AS day_index, count(*),"
        " md5(string_agg(ROW({row})::text, E'\\n' ORDER BY {order}))"
        " FROM {table} GROUP BY 1, 2 ORDER BY 1, 2"
    ).format(
        instrument=instrument,
        time=time,
        ns_per_day=sql.Literal(_NS_PER_DAY),
        row=row,
        order=order,
        table=sql.Identifier(table),
    )


#: The one fingerprint query (TD3).
FINGERPRINT_SQL = fingerprint_sql(hashed_columns())
BAR_FINGERPRINT_SQL = fingerprint_sql(bar_hashed_columns(), BAR_1M_TABLE)
STATISTICS_FINGERPRINT_SQL = fingerprint_sql(
    statistics_hashed_columns(), STATISTICS_TABLE
)

_QUERIES: dict[str, sql.Composed] = {
    TABLE: FINGERPRINT_SQL,
    BAR_1M_TABLE: BAR_FINGERPRINT_SQL,
    STATISTICS_TABLE: STATISTICS_FINGERPRINT_SQL,
}


def fingerprint(conn: psycopg.Connection[Any], table: str = TABLE) -> Fingerprint:
    """``{(instrument_id, UTC day): (row count, md5)}`` of ``table`` in one database."""
    pin_text_settings(conn)  # no text column today; keeps a future one stable
    rows = conn.execute(_QUERIES[table]).fetchall()
    return {
        (int(inst), _EPOCH + timedelta(days=int(day))): (int(count), str(digest))
        for inst, day, count, digest in rows
    }


def diff_fingerprints(expected: Fingerprint, seen: Fingerprint) -> list[str]:
    """Each group that differs or exists on one side only, named; ``[]`` if equal."""
    problems: list[str] = []
    for group in sorted(expected.keys() | seen.keys()):
        name = f"instrument {group[0]} day {group[1].isoformat()}"
        if group not in seen:
            problems.append(f"{name}: missing (expected {expected[group][0]} rows)")
        elif group not in expected:
            problems.append(f"{name}: unexpected ({seen[group][0]} rows)")
        elif expected[group] != seen[group]:
            (e_count, e_md5), (s_count, s_md5) = expected[group], seen[group]
            problems.append(
                f"{name}: expected {e_count} rows md5 {e_md5}, "
                f"seen {s_count} rows md5 {s_md5}"
            )
    return problems


def diff_databases(
    expected: psycopg.Connection[Any], seen: psycopg.Connection[Any]
) -> list[str]:
    """Differences of every fingerprinted table, each problem prefixed by its table."""
    return [
        f"{table}: {problem}"
        for table in FINGERPRINTED_KEYS
        for problem in diff_fingerprints(
            fingerprint(expected, table), fingerprint(seen, table)
        )
    ]


# --- Restored against production: rows per unit --------------------------------

SUPERSEDED_SQL = (
    "SELECT unit_id FROM tick_archive_unit"
    " WHERE superseded_by_unit_id IS NOT NULL AND unit_id = ANY(%s)"
)


@dataclass
class UnitComparison:
    differences: list[str] = field(default_factory=list)
    #: Units compared, and units skipped as superseded, per table.
    compared: dict[str, int] = field(default_factory=dict)
    superseded: dict[str, int] = field(default_factory=dict)


def unit_counts(
    conn: psycopg.Connection[Any],
    table: str,
    unit_ids: Sequence[int] | None = None,
) -> dict[int, int]:
    """Rows of ``table`` per ``unit_id``: of every unit, or of ``unit_ids``."""
    only = sql.SQL("" if unit_ids is None else " WHERE unit_id = ANY(%s)")
    query = sql.SQL("SELECT unit_id, count(*) FROM {}{} GROUP BY unit_id").format(
        sql.Identifier(table), only
    )
    params = None if unit_ids is None else (list(unit_ids),)
    return {int(u): int(n) for u, n in conn.execute(query, params).fetchall()}


def compare_unit_counts(
    production: psycopg.Connection[Any], restored: psycopg.Connection[Any]
) -> UnitComparison:
    """Every fingerprinted table: the units ``restored`` holds rows for must
    have the same row count in ``production``, unless superseded there."""
    result = UnitComparison()
    for table in FINGERPRINTED_KEYS:
        held = unit_counts(restored, table)
        rows = production.execute(SUPERSEDED_SQL, (list(held),)).fetchall()
        skipped = {int(r[0]) for r in rows}
        compared = sorted(held.keys() - skipped)
        current = unit_counts(production, table, compared)
        result.compared[table] = len(compared)
        result.superseded[table] = len(skipped)
        result.differences += [
            f"{table}: unit {unit}: restored {held[unit]} rows, "
            f"production {current.get(unit, 0)}"
            for unit in compared
            if held[unit] != current.get(unit, 0)
        ]
    return result
