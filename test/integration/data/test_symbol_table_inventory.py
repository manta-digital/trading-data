"""Every table that keeps per-symbol rows is accounted for (slice 176 D3).

``move_history`` renames a symbol in the tables of ``SYMBOL_MOVED_TABLES`` and in
the stored tables of ``SYMBOL_KEYED_ROLLUP_VIEWS``. A later migration that adds
a symbol-keyed table would be silently left behind by a move; this test fails
until the new table is put in one of the three lists.
"""

from __future__ import annotations

import psycopg

from manta_trading.constants import (
    SYMBOL_KEYED_ROLLUP_VIEWS,
    SYMBOL_MOVED_TABLES,
    SYMBOL_TABLES_NOT_MOVED,
)

_BASE_TABLES_WITH_SYMBOL = """
SELECT c.table_name
FROM information_schema.columns c
JOIN information_schema.tables t
  ON t.table_schema = c.table_schema AND t.table_name = c.table_name
WHERE c.table_schema = 'public'
  AND c.column_name = 'symbol'
  AND t.table_type = 'BASE TABLE'
"""

_CAGGS_WITH_SYMBOL = """
SELECT ca.view_name
FROM timescaledb_information.continuous_aggregates ca
JOIN information_schema.columns c
  ON c.table_schema = ca.view_schema AND c.table_name = ca.view_name
WHERE ca.view_schema = 'public' AND c.column_name = 'symbol'
"""


def _names(conn: psycopg.Connection, query: str) -> set[str]:
    return {row[0] for row in conn.execute(query).fetchall()}


def test_every_symbol_keyed_relation_is_listed_exactly_once(
    session_migrated_db: str,
) -> None:
    with psycopg.connect(session_migrated_db) as conn:
        found = _names(conn, _BASE_TABLES_WITH_SYMBOL) | _names(
            conn, _CAGGS_WITH_SYMBOL
        )
        existing = _names(
            conn,
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = 'public'",
        ) | _names(
            conn,
            "SELECT view_name FROM timescaledb_information.continuous_aggregates",
        )

    lists = (
        list(SYMBOL_MOVED_TABLES),
        list(SYMBOL_KEYED_ROLLUP_VIEWS),
        list(SYMBOL_TABLES_NOT_MOVED),
    )
    listed = [name for names in lists for name in names]

    assert len(listed) == len(set(listed)), "a name is in more than one list"
    assert set(listed) - existing == set(), "a listed name does not exist"
    assert found - set(listed) == set(), (
        "symbol-keyed relation missing from the three lists in constants.py: "
        f"{sorted(found - set(listed))}"
    )
    assert set(listed) - found == set(), (
        f"listed name has no symbol column: {sorted(set(listed) - found)}"
    )
