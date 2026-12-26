"""Shared throwaway-database helpers for the coverage cagg tests (slices 169, 175).

Every helper takes the URL (or a connection) of a database created by the
``ephemeral_db`` fixture. None of them reads a production variable.

States the helpers build, in order:

- :func:`seed_coverage_history`: raw bars for one symbol, one per bucket, over
  :data:`SPAN` from :data:`START`, with the 4h parent refreshed and both
  coverage caggs emptied (migration 051's WITH NO DATA state);
- :func:`refresh_coverage`: both coverage caggs fully refreshed, their jobs
  paused (the "matching" starting state);
- :func:`strand_one_window`: one bucket of the seeded span gains source rows
  the coverage cagg never counted (the issue #18 shape).
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any, cast

import psycopg
from psycopg.rows import dict_row

from manta_trading.constants import (
    COVERAGE_BUCKET_INTERVAL,
    DAILY_COVERAGE_VIEW,
    GRANULARITY_SOURCE,
    MINUTE_COVERAGE_VIEW,
    Granularity,
)
from manta_trading.market.maintenance.coverage_jobs import coverage_repair_lock_key
from manta_trading.market.maintenance.coverage_rebuild import CoverageFamily

SYMBOL = "ZZREB"
"""The seeded symbol."""

STRANDED_SYMBOL = "ZZSTR"
"""The symbol :func:`strand_one_window` adds to one bucket."""

STRANDED_BARS = 3
"""Source bars :func:`strand_one_window` inserts: the expected shortfall."""

STRANDED_BUCKET_INDEX = 5
"""Which bucket of the seeded span :func:`strand_one_window` strands."""

# Enough buckets that a single sub-window cannot cover the span by accident:
# the sweep must actually loop, or "it materialized everything" proves nothing
# about the windowing.
SPAN = COVERAGE_BUCKET_INTERVAL * 12
SUBWINDOW = COVERAGE_BUCKET_INTERVAL * 3

# A settled historical window, far from the policies' trailing edge, so a
# scheduled refresh cannot race the assertions. It is also older than any real
# ``now - 365 d``, so it lies inside the parity check's judged range.
START = datetime(2015, 3, 2, tzinfo=UTC)

_BUCKETS = SPAN // COVERAGE_BUCKET_INTERVAL
_MINUTE_PARENT = GRANULARITY_SOURCE[Granularity.H4]
_COVERAGE_VIEWS = (MINUTE_COVERAGE_VIEW, DAILY_COVERAGE_VIEW)


def apply_minute_migrations(url: str, *, through: str | None = None) -> None:
    """The minute chain, or its prefix ending at migration ``through``."""
    from psycopg_pool import ConnectionPool

    from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS
    from manta_trading.market.schema.runner import apply_migrations

    migrations = MINUTE_MIGRATIONS
    if through is not None:
        ids = [m["id"] for m in MINUTE_MIGRATIONS]
        migrations = MINUTE_MIGRATIONS[: ids.index(through) + 1]
    with ConnectionPool(url, min_size=1, max_size=2) as pool:
        apply_migrations(pool, migrations)


def add_provider_column(url: str) -> None:
    """Run migration 073's SQL on a database whose chain stopped before it.

    The insert paths and helpers write ``minute_ohlcv.provider`` (slice 179).
    Applying 073 later changes nothing.
    """
    from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS

    migration = next(
        m for m in MINUTE_MIGRATIONS if m["id"] == "073_minute_ohlcv_provider"
    )
    with psycopg.connect(url, autocommit=True) as conn:
        conn.execute(migration["sql"])


def pause_coverage_jobs(conn: psycopg.Connection[Any], view_name: str) -> None:
    """Pause the view's jobs, as the runbook requires before a sweep."""
    conn.execute(
        "SELECT alter_job(job_id, scheduled => false) "
        "FROM timescaledb_information.jobs WHERE hypertable_name = %s",
        (view_name,),
    )


def job_states(conn: psycopg.Connection[Any], view_name: str) -> dict[str, bool]:
    """Proc name to ``scheduled`` for every job of ``view_name``; a proc with
    several jobs is scheduled only when all of them are."""
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            "SELECT proc_name, bool_and(scheduled) AS scheduled "
            "FROM timescaledb_information.jobs "
            "WHERE hypertable_name = %s GROUP BY proc_name",
            (view_name,),
        )
        return {str(r["proc_name"]): bool(r["scheduled"]) for r in cur.fetchall()}


def _insert_instrument(cur: psycopg.Cursor[Any], symbol: str) -> None:
    cur.execute(
        "INSERT INTO instruments (canonical_id, symbol, asset_class, "
        " venue, trading_calendar_id, delisted_at_eodhd, eodhd_type, "
        " eodhd_exchange) VALUES (%s, %s, 'equity', 'US', 'NYSE', "
        " FALSE, 'Common Stock', 'US') ON CONFLICT DO NOTHING",
        (f"EQ:{symbol}", symbol),
    )


def _insert_bars(
    cur: psycopg.Cursor[Any], table: str, rows: list[tuple[datetime, str]]
) -> None:
    # Only minute bars name their provider (slice 179).
    column, value = (", provider", ", 'eodhd'") if table == "minute_ohlcv" else ("", "")
    cur.executemany(
        f"INSERT INTO {table} (time, symbol, open, high, low, close, "  # noqa: S608
        f"volume{column}) VALUES (%s, %s, 10.0, 10.0, 10.0, 10.0, 100{value}) "
        "ON CONFLICT DO NOTHING",
        rows,
    )


def _refresh(url: str, views: tuple[str, ...]) -> None:
    # Forced: a policy job can run between the seed's insert and its emptying of
    # the coverage caggs, and then a plain refresh finds nothing to do (#95).
    with psycopg.connect(url, autocommit=True) as conn:
        for view in views:
            conn.execute(
                f"CALL refresh_continuous_aggregate('{view}', NULL, NULL, "
                "force => true)"
            )


def seed_coverage_history(url: str) -> None:
    """Seed raw bars across the full span, then empty both coverage caggs.

    Emptying is what makes this a *rebuild* test rather than a refresh test:
    migration 051 creates the caggs WITH NO DATA, so the state the sweep meets
    on production is exactly this one.
    """
    daily_rows = [
        (START + COVERAGE_BUCKET_INTERVAL * i + timedelta(hours=12), SYMBOL)
        for i in range(_BUCKETS)
    ]
    minute_rows = [
        (
            START + COVERAGE_BUCKET_INTERVAL * i + timedelta(hours=14, minutes=31),
            SYMBOL,
        )
        for i in range(_BUCKETS)
    ]

    with psycopg.connect(url) as conn:
        with conn.cursor() as cur:
            _insert_instrument(cur, SYMBOL)
            _insert_bars(cur, "daily_ohlcv", daily_rows)
            _insert_bars(cur, "minute_ohlcv", minute_rows)
        conn.commit()

    # The 4-hour parent must carry the minute bars or minute_coverage rolls
    # up nothing (slice 167 s7): it is a hierarchical cagg.
    _refresh(url, (_MINUTE_PARENT,))
    empty_coverage(url)  # reproduce migration 051's WITH NO DATA


def empty_coverage(url: str) -> None:
    """Drop every row of both coverage caggs.

    TimescaleDB records no invalidation for this, so only a forced refresh is
    sure to bring the rows back (issue #95).
    """
    with psycopg.connect(url, autocommit=True) as conn:
        for view in _COVERAGE_VIEWS:
            conn.execute(
                f"SELECT drop_chunks('{view}', "  # noqa: S608
                "older_than => '2100-01-01'::timestamptz)"
            )


def refresh_coverage(url: str) -> None:
    """Pause both coverage caggs' jobs, then refresh both over all time.

    The seed already refreshed the 4h parent. The jobs stay paused, so nothing
    scheduled can change the state a test then builds on.
    """
    with psycopg.connect(url, autocommit=True) as conn:
        for view in _COVERAGE_VIEWS:
            pause_coverage_jobs(conn, view)
    _refresh(url, _COVERAGE_VIEWS)


def insert_source_rows(
    url: str,
    family: CoverageFamily,
    times: list[datetime],
    symbol: str = SYMBOL,
) -> None:
    """Insert one source bar per time for ``family``, without touching coverage.

    For the minute family the rows go into ``minute_ohlcv`` and the 4h parent
    is refreshed, because the parity check reads the parent, not the raw table.
    """
    table = "daily_ohlcv" if family is CoverageFamily.DAILY else "minute_ohlcv"
    with psycopg.connect(url) as conn:
        with conn.cursor() as cur:
            _insert_instrument(cur, symbol)
            _insert_bars(cur, table, [(t, symbol) for t in times])
        conn.commit()
    if family is CoverageFamily.MINUTE:
        _refresh(url, (_MINUTE_PARENT,))


def strand_one_window(url: str, family: CoverageFamily) -> datetime:
    """Add :data:`STRANDED_BARS` source rows to one bucket; return its start.

    Call after :func:`refresh_coverage`. The coverage cagg is not refreshed, so
    its total for the bucket falls short of the source by exactly
    :data:`STRANDED_BARS`.
    """
    bucket = START + COVERAGE_BUCKET_INTERVAL * STRANDED_BUCKET_INDEX
    if family is CoverageFamily.DAILY:
        times = [bucket + timedelta(days=i, hours=12) for i in range(STRANDED_BARS)]
    else:
        times = [
            bucket + timedelta(hours=14, minutes=31 + i) for i in range(STRANDED_BARS)
        ]
    insert_source_rows(url, family, times, STRANDED_SYMBOL)
    return bucket


def hold_repair_lock(url: str, view: str) -> psycopg.Connection[Any]:
    """A separate session holding ``view``'s coverage repair lock; close it to
    release the lock."""
    conn = psycopg.connect(url, autocommit=True)
    conn.execute("SELECT pg_advisory_lock(%s)", (coverage_repair_lock_key(view),))
    return conn


def connect(url: str) -> psycopg.Connection[dict[str, object]]:
    """An autocommit ``dict_row`` connection, as the maintenance code expects."""
    return psycopg.Connection.connect(url, autocommit=True, row_factory=dict_row)


def row_count(conn: psycopg.Connection[dict[str, object]], view: str) -> int:
    row = conn.execute(f"SELECT count(*) AS n FROM {view}").fetchone()  # noqa: S608
    return int(cast(int, row["n"])) if row else 0


def run_caggs_cli(
    url: str | None, *args: str, maintenance_url: str | None = None
) -> Any:
    """Invoke ``mt data caggs <args>`` with both URLs set to ``url``.

    ``maintenance_url`` overrides the maintenance URL only; pass ``url=None``
    or an empty override to exercise the missing-configuration exits.
    """
    from unittest.mock import MagicMock, patch

    from typer.testing import CliRunner

    from manta_trading.cli.app import app

    settings = MagicMock()
    settings.timescale_db_url = url
    settings.timescale_maintenance_url = (
        url if maintenance_url is None else maintenance_url
    )
    with (
        patch("manta_trading.cli.app.Settings", return_value=settings),
        patch("manta_trading.cli.app.setup_logging"),
    ):
        return CliRunner().invoke(app, ["data", "caggs", *args])
