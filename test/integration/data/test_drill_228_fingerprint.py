"""The restore drill's row comparisons on real tick databases (228 TD3, 925).

Two migrated tick databases stand in for the two sides. Fingerprint: equal rows
give equal fingerprints even when ``unit_id`` differs; one changed price or one
missing row is named as a differing group. Per-unit counts (restored against
production): the units the restored side holds must have the same rows in
production, and the drill's job order follows the restored side.
"""

from __future__ import annotations

import sys
from collections.abc import Iterator
from datetime import date
from pathlib import Path
from typing import Any

import psycopg
import pytest

SCRIPTS = Path(__file__).resolve().parents[3] / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import drill_228_fingerprint as fp  # noqa: E402
import drill_228_rebuild as rebuild  # noqa: E402
from tick_support.rows import (  # noqa: E402
    BAR_1M_ROW,
    STATISTICS_ROW,
    TBBO_TRADE,
    insert_bar,
    insert_request,
    insert_statistics,
    insert_trade,
    insert_unit,
)

#: A second day's trade: one UTC day after the default.
_NEXT_DAY = TBBO_TRADE["ts_event"] + 86_400 * 1_000_000_000


def _seed(conn: psycopg.Connection[Any], unit_id: int) -> None:
    insert_trade(conn, unit_id)
    insert_trade(conn, unit_id, sequence=2, ts_event=TBBO_TRADE["ts_event"] + 5)
    insert_trade(conn, unit_id, ts_event=_NEXT_DAY, ts_recv=_NEXT_DAY + 1)


@pytest.fixture
def pair(
    migrated_tick_db: str, second_migrated_tick_db: str
) -> Iterator[tuple[psycopg.Connection[Any], psycopg.Connection[Any]]]:
    with (
        psycopg.connect(migrated_tick_db, autocommit=True) as first,
        psycopg.connect(second_migrated_tick_db, autocommit=True) as second,
    ):
        yield first, second


def test_identical_rows_give_equal_fingerprints(pair: Any) -> None:
    first, second = pair
    _seed(first, 1)
    _seed(second, 1)
    a, b = fp.fingerprint(first), fp.fingerprint(second)
    assert len(a) == 2
    assert fp.diff_fingerprints(a, b) == []


def test_only_unit_id_differing_gives_equal_fingerprints(pair: Any) -> None:
    first, second = pair
    _seed(first, 1)
    _seed(second, 77)
    assert fp.diff_fingerprints(fp.fingerprint(first), fp.fingerprint(second)) == []


def test_one_changed_price_is_named(pair: Any) -> None:
    first, second = pair
    _seed(first, 1)
    _seed(second, 1)
    second.execute("UPDATE tick_trade SET price = price + 1 WHERE sequence = 2")
    problems = fp.diff_fingerprints(fp.fingerprint(first), fp.fingerprint(second))
    assert len(problems) == 1
    assert "2024-09-01" in problems[0] and "md5" in problems[0]


def test_one_missing_row_is_named(pair: Any) -> None:
    first, second = pair
    _seed(first, 1)
    _seed(second, 1)
    second.execute("DELETE FROM tick_trade WHERE ts_event = %s", (_NEXT_DAY,))
    problems = fp.diff_fingerprints(fp.fingerprint(first), fp.fingerprint(second))
    assert problems == ["instrument 42035063 day 2024-09-02: missing (expected 1 rows)"]


_BAR_NEXT_DAY = BAR_1M_ROW["ts_event"] + 86_400 * 1_000_000_000


def _seed_bars(conn: psycopg.Connection[Any], unit_id: int) -> None:
    insert_bar(conn, unit_id)
    insert_bar(conn, unit_id, ts_event=BAR_1M_ROW["ts_event"] + 60_000_000_000)
    insert_bar(conn, unit_id, ts_event=_BAR_NEXT_DAY)


def test_bar_fingerprints_ignore_unit_id_and_name_a_changed_close(pair: Any) -> None:
    first, second = pair
    _seed_bars(first, 1)
    _seed_bars(second, 77)
    a, b = (
        fp.fingerprint(first, "tick_ohlcv_1m"),
        fp.fingerprint(second, "tick_ohlcv_1m"),
    )
    assert len(a) == 2
    assert fp.diff_fingerprints(a, b) == []
    second.execute(
        "UPDATE tick_ohlcv_1m SET close = close + 1 WHERE ts_event = %s",
        (_BAR_NEXT_DAY,),
    )
    problems = fp.diff_databases(first, second)
    assert len(problems) == 1
    assert problems[0].startswith("tick_ohlcv_1m: ") and "md5" in problems[0]


def test_a_missing_bar_day_is_named_with_its_table(pair: Any) -> None:
    first, second = pair
    _seed_bars(first, 1)
    _seed_bars(second, 1)
    second.execute("DELETE FROM tick_ohlcv_1m WHERE ts_event = %s", (_BAR_NEXT_DAY,))
    (problem,) = fp.diff_databases(first, second)
    assert problem.startswith(
        "tick_ohlcv_1m: instrument 42035063 day 2024-09-04: missing"
    )


_STAT_NEXT_DAY = STATISTICS_ROW["ts_recv"] + 86_400 * 1_000_000_000


def _seed_statistics(conn: psycopg.Connection[Any], unit_id: int) -> None:
    insert_statistics(conn, unit_id)
    insert_statistics(conn, unit_id, sequence=2)
    insert_statistics(conn, unit_id, ts_recv=_STAT_NEXT_DAY)


def test_statistics_fingerprints_group_by_receive_day_and_ignore_unit_id(
    pair: Any,
) -> None:
    first, second = pair
    _seed_statistics(first, 1)
    _seed_statistics(second, 77)
    a, b = (
        fp.fingerprint(first, "tick_statistics"),
        fp.fingerprint(second, "tick_statistics"),
    )
    assert len(a) == 2  # two receive days
    assert sorted(count for count, _ in a.values()) == [1, 2]
    assert fp.diff_fingerprints(a, b) == []


def test_a_changed_statistic_is_named_with_its_table(pair: Any) -> None:
    first, second = pair
    _seed_statistics(first, 1)
    _seed_statistics(second, 1)
    second.execute(
        "UPDATE tick_statistics SET price = price + 1 WHERE ts_recv = %s",
        (_STAT_NEXT_DAY,),
    )
    (problem,) = fp.diff_databases(first, second)
    assert problem.startswith("tick_statistics: ") and "md5" in problem


# --- Restored against production: rows per unit --------------------------------


def _hold(conn: psycopg.Connection[Any], unit_id: int) -> None:
    """Three trades, three bars and three statistics written by ``unit_id``."""
    _seed(conn, unit_id)
    _seed_bars(conn, unit_id)
    _seed_statistics(conn, unit_id)


def test_equal_units_pass(pair: Any) -> None:
    production, restored = pair
    for conn in (production, restored):
        _hold(conn, 1)
    result = fp.compare_unit_counts(production, restored)
    assert result.differences == []
    assert result.compared == dict.fromkeys(fp.FINGERPRINTED_KEYS, 1)


def test_a_unit_bought_after_the_base_passes(pair: Any) -> None:
    production, restored = pair
    for conn in (production, restored):
        _seed(conn, 1)
    # Old event times, a new unit: no time bound would separate these rows.
    insert_trade(production, 2, sequence=9)
    result = fp.compare_unit_counts(production, restored)
    assert result.differences == []
    assert result.compared["tick_trade"] == 1


def test_a_unit_superseded_in_production_is_skipped(pair: Any) -> None:
    production, restored = pair
    request = insert_request(production)
    old = insert_unit(production, request)
    new = insert_unit(production, request, unit_date=date(2024, 9, 4))
    production.execute(
        "UPDATE tick_archive_unit SET superseded_by_unit_id = %s WHERE unit_id = %s",
        (new, old),
    )
    _seed(restored, old)  # production no longer holds the old unit's rows
    result = fp.compare_unit_counts(production, restored)
    assert result.differences == []
    assert result.superseded["tick_trade"] == 1
    assert result.compared["tick_trade"] == 0


@pytest.mark.parametrize(
    ("short_side", "counts"),
    [(0, "restored 3 rows, production 2"), (1, "restored 2 rows, production 3")],
    ids=["production-short", "restored-short"],
)
def test_one_row_fewer_fails_naming_the_unit(
    pair: Any, short_side: int, counts: str
) -> None:
    production, restored = pair
    for conn in (production, restored):
        _hold(conn, 7)
    pair[short_side].execute(
        "DELETE FROM tick_ohlcv_1m WHERE ts_event = %s", (_BAR_NEXT_DAY,)
    )
    result = fp.compare_unit_counts(production, restored)
    assert result.differences == [f"tick_ohlcv_1m: unit 7: {counts}"]


def test_job_order_keeps_unknown_directories_apart(pair: Any, tmp_path: Path) -> None:
    restored, _ = pair
    insert_request(restored, provider_job_id="JOB-B", is_adopted=True)
    insert_request(restored, provider_job_id="JOB-A", is_adopted=True)
    insert_request(restored, provider_job_id="JOB-GONE", is_adopted=True)
    for name in ("JOB-A", "JOB-B", "JOB-NEWER-2", "JOB-NEWER-1"):
        (tmp_path / name).mkdir()
    assert rebuild.job_order(restored, tmp_path) == (
        ["JOB-B", "JOB-A"],
        ["JOB-NEWER-1", "JOB-NEWER-2"],
    )
