"""Unit tests for the schema migration runner on TimescaleMinuteDataDB."""

from __future__ import annotations

import itertools
import re
from datetime import UTC, date, datetime, timedelta
from unittest.mock import MagicMock, patch

import pytest

# Imported here, before a test replaces what it takes from session_extension: the
# first import would keep the replacement for every later test.
import manta_trading.market.schema.migrations.nyse_session_bounds  # noqa: F401
from manta_trading.constants import DAILY_QUARTERLY_REFRESH_START_OFFSET
from manta_trading.data.acquisition.pass_runs import PassKind, PassRunOutcome
from manta_trading.market.schema.migrations import MIGRATIONS, TRACKS
from manta_trading.market.schema.migrations.daily import DAILY_MIGRATIONS
from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS

# ---------------------------------------------------------------------------
# Position-critical migrations
# ---------------------------------------------------------------------------

# Migrations deliberately placed out of id-sort order because a later
# migration depends on them. List order drives the runner; numeric id sort
# does not. Every ordering assertion in this module exempts these, so an
# accidental reorder of anything else is still caught.
#
#   038_create_acquisition_state -> before 019_slim_acquisition_state
#   055_create_pass_runs         -> before 021_data_status_view (slice 922:
#       the data_status builder's walk_anchor CTE references pass_runs, and
#       every historical re-issue of that view renders from the builder)
POSITION_CRITICAL_IDS: frozenset[str] = frozenset(
    {
        "038_create_acquisition_state",
        "055_create_pass_runs",
    }
)


def _check_clauses(sql: str) -> list[str]:
    """Return the body of every ``CHECK (...)`` in a CREATE TABLE statement."""
    clauses: list[str] = []
    for start in (m.end() for m in re.finditer(r"CHECK\s*\(", sql)):
        depth = 1
        for i in range(start, len(sql)):
            if sql[i] == "(":
                depth += 1
            elif sql[i] == ")":
                depth -= 1
                if depth == 0:
                    clauses.append(sql[start:i])
                    break
    return clauses


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(autouse=True)
def _patch_runner_psycopg_connect():
    """Patch the psycopg.connect call used by the runner's autocommit path.

    Without this, unit tests that trigger requires_autocommit migrations would
    try to open a real DB connection to 'postgresql://host/db'.

    The mock cursor's ``fetchall`` yields the cagg view names it was asked about
    so the 045/063 columnstore fail-fast existence guard is satisfied when the
    full migration sequence runs end-to-end here (042's chunk query filters to a
    different shape and is unaffected — it reads len()/iteration, both empty-safe
    on MagicMock, and its own fetchall rows are ignored by these runner tests).
    """
    mock_conn = MagicMock()
    mock_conn.__enter__ = MagicMock(return_value=mock_conn)
    mock_conn.__exit__ = MagicMock(return_value=False)
    mock_cur = mock_conn.cursor.return_value.__enter__.return_value

    # fetchall is query-aware: only the 045 cagg-existence query (which selects
    # from continuous_aggregates) returns the four cagg rows. Every other
    # autocommit migration's fetchall (e.g. 042's chunk list) stays empty so its
    # loop body doesn't run and no row-shape assumptions break.
    def _fetchall_side_effect():
        last_execute = mock_cur.execute.call_args
        sql = str(last_execute.args[0]) if last_execute else ""
        if "continuous_aggregates" in sql:
            # Every view asked about exists (045's four, 063's four _next).
            return [(view,) for view in last_execute.args[1][0]]
        return []

    mock_cur.fetchall.side_effect = _fetchall_side_effect
    # 045 checks per-cagg policy existence via fetchone; None → policy added.
    mock_cur.fetchone.return_value = None
    with patch("manta_trading.market.schema.runner._psycopg.connect", return_value=mock_conn):
        yield mock_conn


@pytest.fixture(autouse=True)
def _stub_calendar_session_extension():
    """Stub the session extension migrations 058's and 059's callables run,
    and 066's and 068's whole callables.

    The runner tests here hand every migration MagicMock connections, whose
    rows are not dates. The extension has its own integration tests
    (``test_calendar_extension.py``, ``test_migration_057_058_cme_calendar.py``),
    and 066 its own (``test_migration_066_cme_calendar_history.py``), and 068
    its own (``test_migration_nyse_session_bounds.py``).
    """
    with (
        patch("manta_trading.data.base.session_extension.extend_calendar_sessions"),
        patch(
            "manta_trading.market.schema.migrations.cme_calendar_history."
            "apply_cme_calendar_history"
        ),
        patch(
            "manta_trading.market.schema.migrations.nyse_session_bounds."
            "apply_nyse_session_bounds"
        ),
    ):
        yield


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_conn() -> MagicMock:
    """Create a mock connection with nested cursor context manager."""
    conn = MagicMock()
    cur = MagicMock()
    conn.__enter__ = MagicMock(return_value=conn)
    conn.__exit__ = MagicMock(return_value=False)
    conn.cursor.return_value.__enter__ = MagicMock(return_value=cur)
    conn.cursor.return_value.__exit__ = MagicMock(return_value=False)
    return conn


def _cur(conn: MagicMock) -> MagicMock:
    """Get the cursor mock from a connection mock."""
    return conn.cursor.return_value.__enter__.return_value


def _mock_db(
    table_exists: bool = True,
    applied_ids: set[str] | None = None,
    num_extra_conns: int = len(MIGRATIONS),
):
    """Create a TimescaleMinuteDataDB with pre-configured mock connections.

    Returns (db, pool, connections_list).

    Connection layout (when table_exists=True):
      [0] = check table exists  (cursor.fetchone → table_exists)
      [1] = read applied IDs    (cursor.fetchall → applied_ids)
      [2..] = migration execution connections

    When table_exists=False:
      [0] = check table exists
      [1] = bootstrap (execute 001 SQL + INSERT)
      [2] = read applied IDs
      [3..] = migration execution connections
    """
    if applied_ids is None:
        applied_ids = set()

    with patch("manta_trading.market.timescale_minute_db.ConnectionPool"):
        from manta_trading.market.timescale_minute_db import TimescaleMinuteDataDB
        db = TimescaleMinuteDataDB(conninfo="postgresql://host/db")

    # Pre-create all connections
    conns: list[MagicMock] = [_make_conn() for _ in range(2 + num_extra_conns)]

    # Configure check-table connection
    _cur(conns[0]).fetchone.return_value = {"table_exists": table_exists}

    if table_exists:
        # Connection [1] reads applied IDs
        read_idx = 1
    else:
        # Connection [1] is bootstrap, connection [2] reads applied IDs
        read_idx = 2

    _cur(conns[read_idx]).fetchall.return_value = [
        {"migration_id": mid} for mid in applied_ids
    ]

    # Wire up pool
    pool = MagicMock()
    pool.conninfo = "postgresql://host/db"
    conn_iter = iter(conns)
    pool.connection.side_effect = lambda **kw: next(conn_iter)
    db._pool = pool

    return db, pool, conns


# ---------------------------------------------------------------------------
# MIGRATIONS list integrity
# ---------------------------------------------------------------------------


class TestMigrationsListIntegrity:
    def test_all_entries_have_required_keys(self):
        for m in MIGRATIONS:
            assert "id" in m, f"Missing 'id' in {m}"
            assert "description" in m, f"Missing 'description' in {m}"
            # Each migration must have sql, python_fn, or both.
            assert "sql" in m or "python_fn" in m, (
                f"Migration {m['id']} has neither 'sql' nor 'python_fn'"
            )

    def test_ids_are_unique(self):
        ids = [m["id"] for m in MIGRATIONS]
        assert len(ids) == len(set(ids))

    def test_ids_are_sorted_except_known_position_critical(self):
        """List order drives runner; numeric id sort does not.

        Position-critical migrations are inserted out of id-sort order because
        a later migration depends on them; they are enumerated once in
        ``POSITION_CRITICAL_IDS`` so future ad-hoc reordering is still caught.
        """
        ids = [m["id"] for m in MIGRATIONS]
        filtered = [mid for mid in ids if mid not in POSITION_CRITICAL_IDS]
        assert filtered == sorted(filtered)

    def test_migration_count(self):
        # 53 -> 55 with slice 169's migrations 051 (coverage-cagg bucket
        # narrowing) and 052 (their refresh policies). This count is a
        # deliberate-change tripwire: adding a migration must be a conscious
        # act, so bump it in the same commit that adds one.
        # 55 -> 56 with 053 (minute cagg refresh offsets from the constant,
        # issue #20).
        # 56 -> 57 with 054 (daily_monthly refresh window, issue #20).
        # 57 -> 58 with slice 922's 055 (pass_runs, position-critical before
        # 021), and 58 -> 59 with its 056 (data_status open gaps + walk
        # anchor).
        # 59 -> 61 with slice 221's 057 (calendar holidays_seeded_through)
        # and 058 (CME_EQUITY calendar seed).
        # 61 -> 62 with slice 232's 059 (CME_METALS calendar seed).
        # 62 -> 63 with slice 234's 060 (pass_runs admits tick).
        # 63 -> 64 with 061 (minute cagg refresh window for the weekly firing).
        # 64 -> 65 with slice 171's 062 (minute_ohlcv.off_tape).
        # 65 -> 66 with slice 172's 063 (eligible _next rollups).
        # 66 -> 67 with slice 173's 064 (eligible rollup swap).
        # 67 -> 68 with 065 (instruments.name, issue #60).
        # 68 -> 69 with slice 301's 066 (CME calendar history).
        # 69 -> 70 with 067 (index instruments' .INDX symbols, issue #46).
        # 70 -> 71 with slice 174's 068 (NYSE session bounds, issue #26).
        # 71 -> 72 with 069 (daily_coverage history refresh policy).
        # 72 -> 73 with slice 176's 070 (rename_symbol_in_rollups).
        # 73 -> 74 with slice 176's 071 (rollup_refresh_pending).
        # 74 -> 75 with slice 176's 072 (pass kind symbols).
        # 75 -> 76 with slice 179's 073 (minute_ohlcv.provider).
        # 76 -> 77 with slice 180's 074 (minute session ledger and staging).
        # 78 -> 79 with issue #109's 076 (daily rollup history policies).
        # 79 -> 80 with issue #88's 077 (sessions without auctions reload).
        # 80 -> 81 with issue #114's 078 (trade-built sessions reload).
        # 81 -> 82 with issue #114's 079 (reload for odd lots in regular hours).
        # 82 -> 83 with issue #1's 080 (session_accuracy).
        # 83 -> 84 with slice 195's 081 (daily_sources).
        # 84 -> 85 with slice 195's 082 (index_sources).
        assert len(MIGRATIONS) == 85


# ---------------------------------------------------------------------------
# Migrations 023 / 024 content checks
# ---------------------------------------------------------------------------


class TestMigration023DailyOhlcv:
    def _get(self) -> dict:
        return next(m for m in MINUTE_MIGRATIONS if m["id"] == "023_daily_ohlcv")

    def test_id(self) -> None:
        assert self._get()["id"] == "023_daily_ohlcv"

    def test_sql_contains_create_hypertable(self) -> None:
        assert "create_hypertable" in self._get()["sql"]

    def test_sql_contains_unique_index(self) -> None:
        assert "ux_daily_ohlcv_symbol_time" in self._get()["sql"]

    def test_sql_contains_supporting_indexes(self) -> None:
        sql = self._get()["sql"]
        assert "ix_daily_ohlcv_symbol_time" in sql
        assert "ix_daily_ohlcv_time_symbol" in sql

    def test_sql_sets_chunk_time_interval(self) -> None:
        """Was `assert "7 days"` until slice 170 raised the interval to 70 days.
        The value itself is asserted against the constant by
        TestMigration023DailyChunkIntervalFromConstant; this only pins that the
        create_hypertable call still configures an interval at all."""
        assert "chunk_time_interval" in self._get()["sql"]

    def test_sql_contains_expected_columns(self) -> None:
        sql = self._get()["sql"]
        for col in ("time", "symbol", "open", "high", "low", "close", "volume",
                    "adj_open", "adj_high", "adj_low", "adj_close", "k_factor",
                    "adjusted_at", "created_at"):
            assert col in sql, f"column '{col}' missing from migration 023 SQL"

    def test_sql_is_idempotent_keywords(self) -> None:
        sql = self._get()["sql"]
        assert "IF NOT EXISTS" in sql


class TestMigration024DataStatusViewRefresh:
    def _get(self) -> dict:
        return next(
            m for m in MINUTE_MIGRATIONS
            if m["id"] == "024_data_status_view_refresh"
        )

    def test_id(self) -> None:
        assert self._get()["id"] == "024_data_status_view_refresh"

    def test_sql_body_is_non_empty(self) -> None:
        assert len(self._get()["sql"].strip()) > 0

    def test_sql_references_daily_ohlcv_branch(self) -> None:
        # The DO-block must branch on to_regclass('daily_ohlcv')
        assert "daily_ohlcv" in self._get()["sql"]

    def test_sql_does_not_duplicate_view_definition_inline(self) -> None:
        # The view SQL comes from the pre-rendered constants, not a literal
        # copied string.  We assert the constant names appear in the module
        # (not the SQL text) by checking that the test can import them.
        from manta_trading.market.schema.migrations.minute import (
            _DATA_STATUS_VIEW_WITH_DAILY,
            _DATA_STATUS_VIEW_WITHOUT_DAILY,
        )
        assert len(_DATA_STATUS_VIEW_WITH_DAILY) > 0
        assert len(_DATA_STATUS_VIEW_WITHOUT_DAILY) > 0
        # The 024 SQL embeds the rendered values, but those values originate
        # from the single _build_data_status_view_sql call — verified by
        # ensuring the 024 body contains the same DO-$$ construct as 021.
        assert "to_regclass" in self._get()["sql"]


# ---------------------------------------------------------------------------
# Migration 038 (slice 156: cold-start integrity fixup)
# ---------------------------------------------------------------------------


class TestMigration038CreateAcquisitionState:
    def _get(self) -> dict:
        return next(
            m for m in MINUTE_MIGRATIONS if m["id"] == "038_create_acquisition_state"
        )

    def test_id(self) -> None:
        assert self._get()["id"] == "038_create_acquisition_state"

    def test_038_precedes_019(self) -> None:
        ids = [m["id"] for m in MINUTE_MIGRATIONS]
        assert ids.index("038_create_acquisition_state") < ids.index(
            "019_slim_acquisition_state"
        ), "038 must run before 019_slim_acquisition_state on a fresh DB"

    def test_038_uses_if_not_exists(self) -> None:
        assert "IF NOT EXISTS" in self._get()["sql"]

    def test_038_creates_acquisition_state(self) -> None:
        sql = self._get()["sql"]
        assert "acquisition_state" in sql
        for col in (
            "symbol",
            "granularity",
            "provider",
            "last_attempt_ts",
            "updated_at",
            "last_attempt_outcome",
        ):
            assert col in sql, f"column '{col}' missing from migration 038 SQL"

    def test_038_primary_key(self) -> None:
        sql = self._get()["sql"]
        assert "PRIMARY KEY (symbol, granularity, provider)" in sql


# ---------------------------------------------------------------------------
# Migrations 001a/b/c/d (slice 156: timescale_init.py fold-in)
# ---------------------------------------------------------------------------


_INIT_FOLD_IDS = (
    "001a_create_timescaledb_extension",
    "001b_create_minute_ohlcv",
    "001c_create_minute_ohlcv_hypertable",
    "001d_create_minute_ohlcv_indexes",
)


class TestInitFoldMigrations:
    def _get(self, mid: str) -> dict:
        return next(m for m in MINUTE_MIGRATIONS if m["id"] == mid)

    def test_all_present(self) -> None:
        ids = [m["id"] for m in MINUTE_MIGRATIONS]
        for mid in _INIT_FOLD_IDS:
            assert mid in ids, f"{mid} missing from MINUTE_MIGRATIONS"

    def test_001abcd_precedes_002(self) -> None:
        ids = [m["id"] for m in MINUTE_MIGRATIONS]
        idx_002 = ids.index("002_instruments")
        for mid in _INIT_FOLD_IDS:
            assert ids.index(mid) < idx_002, (
                f"{mid} must precede 002_instruments in list order"
            )

    def test_001abcd_use_if_not_exists(self) -> None:
        # 001a uses CREATE EXTENSION IF NOT EXISTS
        assert "IF NOT EXISTS" in self._get("001a_create_timescaledb_extension")["sql"]
        # 001b uses CREATE TABLE IF NOT EXISTS
        assert "IF NOT EXISTS" in self._get("001b_create_minute_ohlcv")["sql"]
        # 001c uses if_not_exists => TRUE (Timescale form)
        assert "if_not_exists" in self._get("001c_create_minute_ohlcv_hypertable")["sql"]
        # 001d uses CREATE INDEX IF NOT EXISTS for each index
        assert "IF NOT EXISTS" in self._get("001d_create_minute_ohlcv_indexes")["sql"]

    def test_001a_requires_autocommit(self) -> None:
        assert self._get("001a_create_timescaledb_extension").get(
            "requires_autocommit"
        ), "CREATE EXTENSION must run in autocommit mode"

    def test_001b_creates_minute_ohlcv_columns(self) -> None:
        sql = self._get("001b_create_minute_ohlcv")["sql"]
        for col in (
            "time",
            "symbol",
            "open",
            "high",
            "low",
            "close",
            "volume",
            "created_at",
        ):
            assert col in sql, f"column '{col}' missing from 001b SQL"

    def test_001c_chunk_interval_from_constant(self) -> None:
        """Slice 166 re-chunk: was a hardcoded '4 hours' (slice 156)."""
        from manta_trading.constants import MINUTE_OHLCV_CHUNK_INTERVAL

        sql = self._get("001c_create_minute_ohlcv_hypertable")["sql"]
        expected = f"INTERVAL '{int(MINUTE_OHLCV_CHUNK_INTERVAL.total_seconds())} seconds'"
        assert expected in sql, "001c must derive from MINUTE_OHLCV_CHUNK_INTERVAL"

    def test_001d_creates_two_indexes(self) -> None:
        sql = self._get("001d_create_minute_ohlcv_indexes")["sql"]
        assert "ix_minute_ohlcv_symbol_time" in sql
        assert "ix_minute_ohlcv_time_symbol" in sql


# ---------------------------------------------------------------------------
# Migration 039 (slice 156 follow-up: daemon_heartbeat fold-in)
# ---------------------------------------------------------------------------


class TestMigration039CreateDaemonHeartbeat:
    def _get(self) -> dict:
        return next(
            m for m in MINUTE_MIGRATIONS if m["id"] == "039_create_daemon_heartbeat"
        )

    def test_id(self) -> None:
        assert self._get()["id"] == "039_create_daemon_heartbeat"

    def test_uses_if_not_exists(self) -> None:
        assert "IF NOT EXISTS" in self._get()["sql"]

    def test_creates_expected_columns(self) -> None:
        sql = self._get()["sql"]
        for col in (
            "daemon_id",
            "status",
            "started_at",
            "last_beat_at",
            "current_symbol",
            "cycle_count",
            "pid",
            "hostname",
        ):
            assert col in sql, f"column '{col}' missing from migration 039 SQL"

    def test_primary_key_is_daemon_id(self) -> None:
        sql = self._get()["sql"]
        assert "daemon_id      TEXT NOT NULL PRIMARY KEY" in sql


# ---------------------------------------------------------------------------
# apply_schema_migrations
# ---------------------------------------------------------------------------


_AUTOCOMMIT_MIGRATIONS = [m for m in MIGRATIONS if m.get("requires_autocommit")]
_NORMAL_MIGRATIONS = [m for m in MIGRATIONS if not m.get("requires_autocommit")]


class TestApplyAllPending:
    """All migrations pending — table exists, none applied."""

    def test_returns_all_ids(self, _patch_runner_psycopg_connect):
        db, pool, conns = _mock_db(table_exists=True, applied_ids=set())
        result = db.apply_schema_migrations()
        assert result == [m["id"] for m in MIGRATIONS]

    def test_executes_each_migration_sql(self, _patch_runner_psycopg_connect):
        db, pool, conns = _mock_db(table_exists=True, applied_ids=set())
        mock_ac_conn = _patch_runner_psycopg_connect
        db.apply_schema_migrations()

        # Pool is used for: 1 check + 1 read + N normal (non-autocommit) migrations.
        assert pool.connection.call_count == 2 + len(_NORMAL_MIGRATIONS)

        # Normal migrations: verify SQL executed and committed.
        for i, migration in enumerate(_NORMAL_MIGRATIONS):
            mig_conn = conns[2 + i]
            if "sql" in migration:
                mig_conn.execute.assert_any_call(migration["sql"])
            mig_conn.commit.assert_called()

        # Autocommit migrations: verify SQL executed on the raw connection.
        for migration in _AUTOCOMMIT_MIGRATIONS:
            if "sql" in migration:
                mock_ac_conn.execute.assert_any_call(migration["sql"])


class TestAllAlreadyApplied:
    """All migrations already applied — should return empty list."""

    def test_returns_empty(self):
        all_ids = {m["id"] for m in MIGRATIONS}
        db, pool, conns = _mock_db(table_exists=True, applied_ids=all_ids)
        result = db.apply_schema_migrations()
        assert result == []

    def test_no_migration_sql_executed(self):
        all_ids = {m["id"] for m in MIGRATIONS}
        db, pool, conns = _mock_db(table_exists=True, applied_ids=all_ids)
        db.apply_schema_migrations()
        # Only check + read = 2 connections
        assert pool.connection.call_count == 2


class TestPartialState:
    """Some migrations applied, only pending ones should run."""

    def test_only_pending_applied(self):
        already = {
            "001_schema_migrations",
            "002_instruments",
            "003_provider_symbol_mapping",
        }
        db, pool, conns = _mock_db(table_exists=True, applied_ids=already)
        result = db.apply_schema_migrations()
        expected = [m["id"] for m in MIGRATIONS if m["id"] not in already]
        assert result == expected


class TestBootstrapPath:
    """schema_migrations table does not exist — bootstrap first."""

    def test_bootstraps_then_applies(self):
        db, pool, conns = _mock_db(
            table_exists=False,
            applied_ids={"001_schema_migrations"},
        )
        result = db.apply_schema_migrations()

        # 001 was bootstrapped, so result is everything after it.
        assert "001_schema_migrations" not in result
        assert len(result) == len(MIGRATIONS) - 1

        # Bootstrap connection [1] executed the 001 SQL
        conns[1].execute.assert_any_call(MIGRATIONS[0]["sql"])
        conns[1].commit.assert_called()


class TestFailureMidSequence:
    """A migration fails — prior ones committed, failed one not recorded."""

    def test_prior_committed_failed_not_recorded(self):
        db, pool, conns = _mock_db(table_exists=True, applied_ids=set())

        # Compute the conn index dynamically. Pool indices skip autocommit
        # migrations (those open via _psycopg.connect, not pool.connection).
        # Index 0/1 are reserved (table-check, read-applied).
        non_autocommit = [m for m in MIGRATIONS if not m.get("requires_autocommit")]
        target_id = "003_provider_symbol_mapping"
        target_pool_idx = 2 + next(
            i for i, m in enumerate(non_autocommit) if m["id"] == target_id
        )

        def _fail_on_003(sql, *args):
            if "provider_symbol_mapping" in str(sql):
                raise RuntimeError("SQL error in 003")

        conns[target_pool_idx].execute.side_effect = _fail_on_003

        with pytest.raises(RuntimeError, match="SQL error in 003"):
            db.apply_schema_migrations()

        # All migrations before the target committed
        for i in range(2, target_pool_idx):
            conns[i].commit.assert_called()
        # The failing migration did NOT commit
        conns[target_pool_idx].commit.assert_not_called()


# ---------------------------------------------------------------------------
# TRACKS / package structure
# ---------------------------------------------------------------------------


class TestTracksPackageStructure:
    def test_tracks_has_minute_and_daily(self):
        assert "minute" in TRACKS
        assert "daily" in TRACKS

    def test_tracks_minute_is_minute_migrations(self):
        assert TRACKS["minute"] is MINUTE_MIGRATIONS

    def test_tracks_daily_is_daily_migrations(self):
        assert TRACKS["daily"] is DAILY_MIGRATIONS

    def test_migrations_alias_is_minute_track(self):
        assert MIGRATIONS is TRACKS["minute"]

    def test_daily_track_has_four_entries(self):
        assert len(DAILY_MIGRATIONS) == 4

    def test_daily_track_ids(self):
        ids = [m["id"] for m in DAILY_MIGRATIONS]
        assert ids == [
            "001_schema_migrations",
            "002_reconcile_existing_schema",
            "003_splits",
            "004_dividends",
        ]

    def test_daily_track_all_have_required_keys(self):
        for m in DAILY_MIGRATIONS:
            assert "id" in m
            assert "description" in m
            assert "sql" in m


# ---------------------------------------------------------------------------
# runner.list_migration_state (mock-based)
# ---------------------------------------------------------------------------


def _make_pool_for_state(
    table_exists: bool,
    applied_rows: list[dict] | None = None,
) -> MagicMock:
    """Build a mock pool for list_migration_state tests."""
    if applied_rows is None:
        applied_rows = []

    pool = MagicMock()
    conns: list[MagicMock] = [_make_conn() for _ in range(4)]

    # Connection 0: table-exists check
    _cur(conns[0]).fetchone.return_value = {"table_exists": table_exists}

    if table_exists:
        # Connection 1: SELECT applied rows
        _cur(conns[1]).fetchall.return_value = applied_rows

    conn_iter = iter(conns)
    pool.connection.side_effect = lambda **kw: next(conn_iter)
    return pool


class TestListMigrationStateUnit:
    def test_no_table_returns_all_pending(self):
        from manta_trading.market.schema.runner import list_migration_state

        pool = _make_pool_for_state(table_exists=False)
        result = list_migration_state(pool, MINUTE_MIGRATIONS)
        assert result["applied"] == []
        assert len(result["pending"]) == len(MINUTE_MIGRATIONS)
        pending_ids = [p["id"] for p in result["pending"]]
        assert pending_ids == [m["id"] for m in MINUTE_MIGRATIONS]

    def test_all_applied_returns_empty_pending(self):
        from datetime import datetime

        from manta_trading.market.schema.runner import list_migration_state

        applied_rows = [
            {
                "migration_id": m["id"],
                "description": m["description"],
                "applied_at": datetime(2026, 1, 1, tzinfo=UTC),
            }
            for m in MINUTE_MIGRATIONS
        ]
        pool = _make_pool_for_state(table_exists=True, applied_rows=applied_rows)
        result = list_migration_state(pool, MINUTE_MIGRATIONS)
        assert result["pending"] == []
        assert len(result["applied"]) == len(MINUTE_MIGRATIONS)

    def test_partial_state_splits_correctly(self):
        from datetime import datetime

        from manta_trading.market.schema.runner import list_migration_state

        applied_ids = ["001_schema_migrations", "002_instruments", "003_provider_symbol_mapping"]
        applied_rows = [
            {
                "migration_id": mid,
                "description": "some desc",
                "applied_at": datetime(2026, 1, 1, tzinfo=UTC),
            }
            for mid in applied_ids
        ]
        pool = _make_pool_for_state(table_exists=True, applied_rows=applied_rows)
        result = list_migration_state(pool, MINUTE_MIGRATIONS)
        assert len(result["applied"]) == 3
        assert len(result["pending"]) == len(MINUTE_MIGRATIONS) - 3
        pending_ids = {p["id"] for p in result["pending"]}
        assert not pending_ids.intersection(applied_ids)


# ---------------------------------------------------------------------------
# TimescaleMinuteDataDB.list_migration_state delegation
# ---------------------------------------------------------------------------


class TestTimescaleListMigrationState:
    def test_delegates_to_runner(self):
        """list_migration_state() calls runner.list_migration_state with minute track."""
        from unittest.mock import patch as _patch

        with _patch("manta_trading.market.timescale_minute_db.ConnectionPool"):
            from manta_trading.market.timescale_minute_db import TimescaleMinuteDataDB
            db = TimescaleMinuteDataDB(conninfo="postgresql://host/db")

        sentinel = {"applied": [], "pending": []}
        pool_mock = MagicMock()
        db._pool = pool_mock

        with _patch(
            "manta_trading.market.schema.runner.list_migration_state",
            return_value=sentinel,
        ) as mock_runner:
            result = db.list_migration_state()

        mock_runner.assert_called_once_with(pool_mock, TRACKS["minute"])
        assert result is sentinel


# ---------------------------------------------------------------------------
# Migration 043 + 001c chunk-interval checks (slice 166)
# ---------------------------------------------------------------------------


class TestMigration043MinuteChunkInterval:
    """Slice 166: minute_ohlcv chunk interval derives from the one constant."""

    def _get(self) -> dict:
        return next(
            m for m in MINUTE_MIGRATIONS
            if m["id"] == "043_minute_chunk_interval_7d"
        )

    def test_id(self) -> None:
        assert self._get()["id"] == "043_minute_chunk_interval_7d"

    def test_sql_calls_set_chunk_time_interval(self) -> None:
        sql = self._get()["sql"]
        assert "set_chunk_time_interval" in sql
        assert "minute_ohlcv" in sql

    def test_sql_interval_derives_from_constant(self) -> None:
        from manta_trading.constants import MINUTE_OHLCV_CHUNK_INTERVAL

        expected = f"INTERVAL '{int(MINUTE_OHLCV_CHUNK_INTERVAL.total_seconds())} seconds'"
        assert expected in self._get()["sql"]

    def test_constant_is_seven_days(self) -> None:
        """Guards the slice 166 decision; changing it must be deliberate."""
        from datetime import timedelta

        from manta_trading.constants import MINUTE_OHLCV_CHUNK_INTERVAL

        assert MINUTE_OHLCV_CHUNK_INTERVAL == timedelta(days=7)


class TestMigration001cChunkIntervalFromConstant:
    """Slice 166: cold-start create_hypertable must use the constant, so a
    fresh DB creates 7-day chunks from the first migration run."""

    def _get(self) -> dict:
        return next(
            m for m in MINUTE_MIGRATIONS
            if m["id"] == "001c_create_minute_ohlcv_hypertable"
        )

    def test_sql_has_no_hardcoded_4_hours(self) -> None:
        assert "4 hours" not in self._get()["sql"]

    def test_sql_interval_derives_from_constant(self) -> None:
        from manta_trading.constants import MINUTE_OHLCV_CHUNK_INTERVAL

        expected = f"INTERVAL '{int(MINUTE_OHLCV_CHUNK_INTERVAL.total_seconds())} seconds'"
        assert expected in self._get()["sql"]


# ---------------------------------------------------------------------------
# Migrations 044 / 045 (slice 163: minute-cagg chunk re-sizing + columnstore)
# ---------------------------------------------------------------------------


_MINUTE_CAGG_VIEW_NAMES = (
    "minute_5min_ohlcv",
    "minute_15min_ohlcv",
    "minute_hourly_ohlcv",
    "minute_4hour_ohlcv",
)


class TestMigration044MinuteCaggChunkInterval:
    """Slice 163: minute caggs' chunk interval derives from the one constant
    and targets all four caggs by view name (never mat_N literals)."""

    def _get(self) -> dict:
        return next(
            m for m in MINUTE_MIGRATIONS
            if m["id"] == "044_minute_cagg_chunk_interval_70d"
        )

    def test_id(self) -> None:
        assert self._get()["id"] == "044_minute_cagg_chunk_interval_70d"

    def test_ordering_after_043(self) -> None:
        ids = [m["id"] for m in MINUTE_MIGRATIONS]
        assert ids.index("044_minute_cagg_chunk_interval_70d") == (
            ids.index("043_minute_chunk_interval_7d") + 1
        )

    def test_sql_calls_set_chunk_time_interval(self) -> None:
        assert "set_chunk_time_interval" in self._get()["sql"]

    def test_sql_targets_all_four_caggs_by_view_name(self) -> None:
        sql = self._get()["sql"]
        for view in _MINUTE_CAGG_VIEW_NAMES:
            assert view in sql, f"cagg '{view}' missing from migration 044 SQL"

    def test_sql_uses_no_mat_n_literals(self) -> None:
        # Resolution must be by view name — never mat_3..mat_6 (assignment-order
        # dependent). Guards against a regression to hardcoded mat table names.
        sql = self._get()["sql"]
        for mat in ("mat_3", "mat_4", "mat_5", "mat_6"):
            assert mat not in sql, f"migration 044 must not reference {mat}"

    def test_sql_interval_derives_from_constant(self) -> None:
        # Fails if someone hardcodes '70 days' divorced from the constant.
        from manta_trading.constants import MINUTE_CAGG_CHUNK_INTERVAL

        expected = (
            f"INTERVAL '{int(MINUTE_CAGG_CHUNK_INTERVAL.total_seconds())} seconds'"
        )
        assert expected in self._get()["sql"]

    def test_constant_is_seventy_days(self) -> None:
        """Guards the slice 163 wall-clock decision; changing it is deliberate."""
        from datetime import timedelta

        from manta_trading.constants import MINUTE_CAGG_CHUNK_INTERVAL

        assert MINUTE_CAGG_CHUNK_INTERVAL == timedelta(days=70)


class TestMigration045MinuteCaggColumnstore:
    """Slice 163: columnstore enable + policy on the four minute caggs,
    autocommit, compress_after derived from the constant."""

    def _get(self) -> dict:
        return next(
            m for m in MINUTE_MIGRATIONS
            if m["id"] == "045_minute_cagg_columnstore"
        )

    def test_id(self) -> None:
        assert self._get()["id"] == "045_minute_cagg_columnstore"

    def test_ordering_after_044(self) -> None:
        ids = [m["id"] for m in MINUTE_MIGRATIONS]
        assert ids.index("045_minute_cagg_columnstore") == (
            ids.index("044_minute_cagg_chunk_interval_70d") + 1
        )

    def test_requires_autocommit(self) -> None:
        assert self._get().get("requires_autocommit"), (
            "columnstore policy management must run in autocommit mode (042 precedent)"
        )

    def test_uses_python_fn(self) -> None:
        assert "python_fn" in self._get(), (
            "045 resolves caggs from the catalog — must use python_fn like 042"
        )

    def test_python_fn_targets_all_four_caggs_by_view_name(self) -> None:
        # The migration iterates the module-level view-name tuple. Assert that
        # tuple is exactly the four minute caggs (source of the SQL targets).
        from manta_trading.market.schema.migrations.minute import _MINUTE_CAGG_VIEWS

        assert set(_MINUTE_CAGG_VIEWS) == set(_MINUTE_CAGG_VIEW_NAMES)

    def test_compress_after_derives_from_constant(self) -> None:
        # The python_fn renders compress_after via _interval_literal on the
        # constant. Assert the constant is the single source (fails on a hardcode).
        from datetime import timedelta

        from manta_trading.constants import MINUTE_CAGG_COMPRESS_AFTER

        assert MINUTE_CAGG_COMPRESS_AFTER == timedelta(days=14)

    def test_compress_after_exceeds_refresh_start_offset(self) -> None:
        """compress_after must be strictly > the refresh policy's
        start_offset, so the columnstore policy never compresses the
        actively-refreshed head (design D3)."""
        from manta_trading.constants import (
            MINUTE_CAGG_COMPRESS_AFTER,
            MINUTE_CAGG_REFRESH_START_OFFSET,
        )

        assert MINUTE_CAGG_COMPRESS_AFTER > MINUTE_CAGG_REFRESH_START_OFFSET


class TestMigration045ColumnstoreExecution:
    """Exercise the 045 python_fn against a mock connection to lock in the
    cagg-native API (ALTER MATERIALIZED VIEW + CALL add_columnstore_policy),
    idempotency, and the fail-fast missing-cagg guard."""

    def _fn(self):
        from manta_trading.market.schema.migrations.minute import (
            _setup_minute_cagg_columnstore,
        )
        return _setup_minute_cagg_columnstore

    def _conn_with_caggs(self, *, existing_policy: bool) -> MagicMock:
        conn = _make_conn()
        cur = _cur(conn)
        # First cursor use: the existence check → return all four views.
        # Per-cagg policy check: fetchone truthy iff a policy already exists.
        cur.fetchall.return_value = [(v,) for v in _MINUTE_CAGG_VIEW_NAMES]
        cur.fetchone.return_value = (1,) if existing_policy else None
        return conn

    def test_enables_columnstore_on_each_cagg_by_view_name(self) -> None:
        conn = self._conn_with_caggs(existing_policy=False)
        self._fn()(conn)
        enable_calls = [
            c.args[0] for c in conn.execute.call_args_list
            if "enable_columnstore" in str(c.args[0])
        ]
        assert len(enable_calls) == len(_MINUTE_CAGG_VIEW_NAMES)
        for view in _MINUTE_CAGG_VIEW_NAMES:
            assert any(
                f"ALTER MATERIALIZED VIEW {view} " in sql for sql in enable_calls
            ), f"no ALTER MATERIALIZED VIEW for {view}"
        # segmentby=symbol on every enable
        assert all("segmentby = 'symbol'" in sql for sql in enable_calls)

    def test_adds_columnstore_policy_when_absent(self) -> None:
        conn = self._conn_with_caggs(existing_policy=False)
        self._fn()(conn)
        policy_calls = [
            c.args[0] for c in conn.execute.call_args_list
            if "add_columnstore_policy" in str(c.args[0])
        ]
        assert len(policy_calls) == len(_MINUTE_CAGG_VIEW_NAMES)
        # Procedure invoked with CALL, not SELECT.
        assert all(sql.strip().startswith("CALL") for sql in policy_calls)

    def test_policy_after_is_a_typed_interval_literal(self) -> None:
        """Regression (prod apply, 2026-07-25): `after` is interpolated straight
        into the CALL, so a bare '7 days' renders `after => 7 days` and Postgres
        raises `syntax error at or near "days"`. It must be a typed INTERVAL."""
        from manta_trading.constants import MINUTE_CAGG_COMPRESS_AFTER

        conn = self._conn_with_caggs(existing_policy=False)
        self._fn()(conn)
        policy_calls = [
            c.args[0] for c in conn.execute.call_args_list
            if "add_columnstore_policy" in str(c.args[0])
        ]
        expected = (
            f"INTERVAL '{int(MINUTE_CAGG_COMPRESS_AFTER.total_seconds())} seconds'"
        )
        for sql in policy_calls:
            assert f"after => {expected}" in sql, (
                f"after must be a typed INTERVAL literal; got: {sql}"
            )

    def test_idempotent_skips_existing_policy(self) -> None:
        conn = self._conn_with_caggs(existing_policy=True)
        self._fn()(conn)
        policy_calls = [
            c for c in conn.execute.call_args_list
            if "add_columnstore_policy" in str(c.args[0])
        ]
        assert policy_calls == [], "must not re-add an existing columnstore policy"

    def test_fails_fast_when_a_cagg_missing(self) -> None:
        conn = _make_conn()
        # Existence check returns only three of four caggs.
        _cur(conn).fetchall.return_value = [
            (v,) for v in _MINUTE_CAGG_VIEW_NAMES[:3]
        ]
        with pytest.raises(RuntimeError, match="not found in"):
            self._fn()(conn)
        # No columnstore was enabled before the guard fired.
        assert not any(
            "enable_columnstore" in str(c.args[0])
            for c in conn.execute.call_args_list
        )


# ---------------------------------------------------------------------------
# Migration 050 + 023 chunk-interval checks (slice 170)
# ---------------------------------------------------------------------------


_MIGRATION_050_ID = "050_daily_chunk_interval_70d"


class TestMigration050DailyChunkInterval:
    """Slice 170: daily_ohlcv chunk interval derives from the one constant."""

    def _get(self) -> dict:
        return next(m for m in MINUTE_MIGRATIONS if m["id"] == _MIGRATION_050_ID)

    def test_comes_after_every_lower_numbered_migration(self) -> None:
        """A later addition must renumber PAST 050 rather than silently land
        before an already-applied production run.

        Retargeted by slice 169: this asserted ``MINUTE_MIGRATIONS[-1]`` was
        050, which was true only while 050 happened to be newest. That made it
        a "nothing has been added since slice 170" assertion wearing the name
        of an ordering assertion, so it failed the moment 051/052 landed
        correctly. The ordering property it was actually guarding — 050 sits
        after everything numbered below it — is asserted directly instead, and
        keeps holding as the chain grows. ``test_chain_ends_at_052`` below
        carries the "newest migration is last" check for the current tip.
        """
        index = next(
            i
            for i, m in enumerate(MINUTE_MIGRATIONS)
            if m["id"] == _MIGRATION_050_ID
        )
        assert all(
            m["id"] < _MIGRATION_050_ID
            for m in MINUTE_MIGRATIONS[:index]
            if m["id"] not in POSITION_CRITICAL_IDS
        )

    def test_sql_calls_set_chunk_time_interval_on_daily(self) -> None:
        sql = self._get()["sql"]
        assert "set_chunk_time_interval" in sql
        assert "daily_ohlcv" in sql

    def test_sql_interval_derives_from_constant(self) -> None:
        from manta_trading.constants import DAILY_OHLCV_CHUNK_INTERVAL

        expected = (
            f"INTERVAL '{int(DAILY_OHLCV_CHUNK_INTERVAL.total_seconds())} seconds'"
        )
        assert expected in self._get()["sql"]

    def test_constant_is_seventy_days(self) -> None:
        """Guards the slice 170 decision; changing it must be deliberate."""
        from datetime import timedelta

        from manta_trading.constants import DAILY_OHLCV_CHUNK_INTERVAL

        assert DAILY_OHLCV_CHUNK_INTERVAL == timedelta(days=70)

    def test_description_states_future_chunks_only(self) -> None:
        """An operator reading the ledger must not think this rewrites data;
        existing chunks need `mt data rechunk --table daily`."""
        desc = self._get()["description"].lower()
        assert "future" in desc
        assert "mt data rechunk --table daily" in desc
        assert "idempotent" in desc


class TestMigration023DailyChunkIntervalFromConstant:
    """Slice 170: cold-start create_hypertable must use the constant, so a
    fresh DB creates 70-day chunks without ever needing the rechunk run."""

    def _get(self) -> dict:
        return next(m for m in MINUTE_MIGRATIONS if m["id"] == "023_daily_ohlcv")

    def test_sql_has_no_hardcoded_seven_days(self) -> None:
        assert "INTERVAL '7 days'" not in self._get()["sql"]

    def test_sql_interval_derives_from_constant(self) -> None:
        from manta_trading.constants import DAILY_OHLCV_CHUNK_INTERVAL

        expected = (
            f"INTERVAL '{int(DAILY_OHLCV_CHUNK_INTERVAL.total_seconds())} seconds'"
        )
        assert expected in self._get()["sql"]

    def test_description_does_not_teach_the_superseded_interval(self) -> None:
        assert "= 7 days" not in self._get()["description"]


class TestMigration055PassRuns:
    """The CHECK text must render from the enums and name nothing else."""

    def _get(self) -> dict:
        return next(
            m for m in MINUTE_MIGRATIONS if m["id"] == "055_create_pass_runs"
        )

    def test_precedes_the_data_status_view(self) -> None:
        ids = [m["id"] for m in MINUTE_MIGRATIONS]
        assert ids.index("055_create_pass_runs") < ids.index("021_data_status_view")

    def test_pass_check_names_every_kind(self) -> None:
        sql = self._get()["sql"]
        for kind in PassKind:
            assert f"'{kind.value}'" in sql

    def test_outcome_check_names_every_outcome(self) -> None:
        sql = self._get()["sql"]
        for outcome in PassRunOutcome:
            assert f"'{outcome.value}'" in sql

    def test_checks_quote_nothing_beyond_the_enums(self) -> None:
        """No hand-typed value may creep into either CHECK clause."""
        sql = self._get()["sql"]
        allowed = {k.value for k in PassKind} | {o.value for o in PassRunOutcome}
        for clause in _check_clauses(sql):
            quoted = set(re.findall(r"'([^']*)'", clause))
            assert quoted <= allowed, f"unexpected literals: {quoted - allowed}"

    def test_ended_and_outcome_are_paired(self) -> None:
        sql = self._get()["sql"]
        assert "(ended_at IS NULL) = (outcome IS NULL)" in sql

    def test_table_and_index_are_idempotent(self) -> None:
        sql = self._get()["sql"]
        assert "CREATE TABLE IF NOT EXISTS pass_runs" in sql
        assert "CREATE INDEX IF NOT EXISTS idx_pass_runs_pass_started" in sql


_MIGRATION_051_ID = "051_coverage_cagg_bucket_narrowing"
_MIGRATION_052_ID = "052_coverage_cagg_refresh_policies_narrowed"
_MIGRATION_053_ID = "053_minute_cagg_refresh_offsets_from_constant"
_MIGRATION_054_ID = "054_daily_monthly_refresh_window"
_MIGRATION_056_ID = "056_data_status_open_gaps_and_walk_anchor"


class _StatementRecorder:
    """Captures the SQL a python_fn migration would execute.

    051 is a ``python_fn`` migration because Timescale forbids more than one
    continuous-aggregate DDL statement per ``execute()``, so its statements are
    only inspectable by running the callable against a fake connection.
    """

    def __init__(self) -> None:
        self.statements: list[str] = []

    def execute(self, sql: str) -> None:
        self.statements.append(sql)


class TestMigration051CoverageBucketNarrowing:
    """Slice 169 D.1: drop/recreate both coverage caggs at the new width."""

    def _get(self) -> dict:
        return next(m for m in MINUTE_MIGRATIONS if m["id"] == _MIGRATION_051_ID)

    def _statements(self) -> list[str]:
        recorder = _StatementRecorder()
        self._get()["python_fn"](recorder)
        return recorder.statements

    def test_requires_autocommit(self) -> None:
        """One CREATE MATERIALIZED VIEW per execute(), outside a transaction —
        the same engine constraint 033/034/046 carry."""
        assert self._get()["requires_autocommit"] is True

    def test_drops_data_status_before_either_cagg(self) -> None:
        """MANDATORY ORDERING (1)(2)(3).

        ``data_status``'s bars_summary CTE selects from both coverage caggs, so
        PostgreSQL records a hard relation dependency. Dropping a cagg first
        raises "cannot drop ... because other objects depend on it" — and since
        051 runs without transactional rollback, that aborts partway through,
        leaving one cagg dropped and one intact.
        """
        statements = self._statements()
        view_drop = next(
            i
            for i, s in enumerate(statements)
            if "DROP VIEW IF EXISTS data_status" in s
        )
        cagg_drops = [
            i
            for i, s in enumerate(statements)
            if "DROP MATERIALIZED VIEW" in s
        ]
        assert cagg_drops, "expected both coverage caggs to be dropped"
        assert view_drop < min(cagg_drops)

    def test_reinstalls_data_status_last(self) -> None:
        """(3): the view is re-installed after the caggs it depends on exist."""
        statements = self._statements()
        creates = [
            i for i, s in enumerate(statements) if "CREATE MATERIALIZED VIEW" in s
        ]
        reinstall = next(
            i for i, s in enumerate(statements) if "COMMENT ON VIEW data_status" in s
        )
        assert reinstall > max(creates)

    def test_never_uses_cascade(self) -> None:
        """CASCADE is the reflex here and it is forbidden: it silently drops
        data_status, breaking `mt data status`, /api/v1/status and
        /api/v1/health against a missing relation until someone notices."""
        assert not any("CASCADE" in s.upper() for s in self._statements())

    def test_every_statement_is_idempotent(self) -> None:
        """051 is non-transactional, so a failure at any point must be
        recoverable by re-running it (the design's Window A handling)."""
        for statement in self._statements():
            upper = statement.upper()
            assert (
                "IF EXISTS" in upper
                or "IF NOT EXISTS" in upper
                or upper.strip().startswith("DO $$")
            ), f"non-idempotent statement: {' '.join(statement.split())[:80]}"

    def test_creates_both_caggs_with_no_data(self) -> None:
        """Materialization is an operational step, not part of the chain: a
        cold-start database has no history and should not pay for it."""
        creates = [s for s in self._statements() if "CREATE MATERIALIZED VIEW" in s]
        assert len(creates) == 2
        for statement in creates:
            assert "WITH NO DATA" in statement

    def test_bucket_width_renders_from_the_constant(self) -> None:
        """D5: no width literal in SQL. The DDL must carry exactly the
        constant's value, so a width change moves the migration with it."""
        from manta_trading.constants import COVERAGE_BUCKET_INTERVAL

        expected = (
            f"INTERVAL '{int(COVERAGE_BUCKET_INTERVAL.total_seconds())} seconds'"
        )
        creates = [s for s in self._statements() if "CREATE MATERIALIZED VIEW" in s]
        for statement in creates:
            assert expected in statement

    def test_description_renders_the_width_from_the_constant(self) -> None:
        """D.1's specific warning: the DDL is safe by construction (rendered at
        execution time), but the description is a plain Python string built at
        import time — the one place a hardcoded width could hide undetected.
        """
        from manta_trading.constants import COVERAGE_BUCKET_INTERVAL
        from manta_trading.market.schema.migrations.minute import _interval_literal

        assert _interval_literal(COVERAGE_BUCKET_INTERVAL) in self._get()["description"]

    def test_description_carries_no_stale_365_day_text(self) -> None:
        """046's prose named "1 year" and "~15k rows"; both are wrong now, and
        046 is already applied everywhere, so 051's description is what an
        operator reads instead."""
        desc = self._get()["description"]
        assert "~15k" not in desc
        assert "365" not in desc

    def test_column_contract_matches_046(self) -> None:
        """167 D2: identical column names/types/aliases so every downstream
        query binds unchanged across the rebuild."""
        creates = " ".join(
            s for s in self._statements() if "CREATE MATERIALIZED VIEW" in s
        )
        for column in ("time_bucket", "symbol", "bars", "first_bucket", "last_bucket"):
            assert f"AS {column}" in creates or f"{column}," in creates


class TestMigration052CoverageRefreshPolicies:
    """Slice 169 D.2: reinstall the policies dropped with the caggs."""

    def _get(self) -> dict:
        return next(m for m in MINUTE_MIGRATIONS if m["id"] == _MIGRATION_052_ID)

    def test_offsets_render_from_the_constants(self) -> None:
        from manta_trading.constants import (
            DAILY_COVERAGE_REFRESH_END_OFFSET,
            DAILY_COVERAGE_REFRESH_START_OFFSET,
            MINUTE_COVERAGE_REFRESH_END_OFFSET,
            MINUTE_COVERAGE_REFRESH_START_OFFSET,
        )

        sql = self._get()["sql"]
        for interval in (
            MINUTE_COVERAGE_REFRESH_START_OFFSET,
            MINUTE_COVERAGE_REFRESH_END_OFFSET,
            DAILY_COVERAGE_REFRESH_START_OFFSET,
            DAILY_COVERAGE_REFRESH_END_OFFSET,
        ):
            assert f"INTERVAL '{int(interval.total_seconds())} seconds'" in sql

    def test_is_idempotent_via_existence_guard(self) -> None:
        """Matches 047/035/037: adding a policy that already exists raises, so
        the DO block checks the job catalog first."""
        sql = self._get()["sql"]
        assert "IF NOT EXISTS" in sql
        assert "timescaledb_information.jobs" in sql

    def test_reattaches_the_doc_comment_from_the_shared_function(self) -> None:
        """Belt-and-braces for the case where 051 applied and 052 runs later.
        Both render the same function, so this is a no-op in the happy path
        rather than a second source of truth."""
        from manta_trading.market.schema.migrations.minute import (
            _data_status_doc_comment,
        )

        assert _data_status_doc_comment() in self._get()["sql"]

    def test_doc_comment_carries_the_bucket_width_term(self) -> None:
        """Criterion 14 at the migration layer: the in-database bound an
        operator reads via \\d+ must include the open-bucket term, not just the
        refresh schedule intervals."""
        from manta_trading.constants import COVERAGE_BUCKET_INTERVAL
        from manta_trading.market.schema.migrations.minute import _interval_literal

        assert _interval_literal(COVERAGE_BUCKET_INTERVAL) in self._get()["sql"]


def test_chain_ends_at_074() -> None:
    """The newest migration must be last (slice 922 retargeted this from 054;
    slice 221 from 056; slice 232 from 058; slice 234 from 059; the weekly
    refresh-window fix from 060; slice 171 from 061; slice 172 from 062;
    slice 173 from 063; issue #60 from 064; slice 301 from 065; issue #46 from
    066; slice 174 from 067; the daily coverage history policy from 068;
    slice 176 from 069, 070 and 071; slice 179 from 072; slice 180 from 073;
    issue #103 from 074; issue #109 from 075; issue #88 from 076; slice 195
    from 080 and 081).

    Carries the check ``TestMigration050DailyChunkInterval`` used to make about
    050. Retarget this when a later slice adds a migration — that is the point:
    landing a migration before an already-applied production tip must be a
    deliberate, test-breaking act.

    Note 055 is deliberately NOT the tip: it is position-critical before 021
    (see ``POSITION_CRITICAL_IDS``), which is why the tip check names a later
    migration.
    """
    assert MINUTE_MIGRATIONS[-1]["id"] == "082_index_sources"


class TestMigration061WeeklyRefreshWindow:
    """061 widens the minute caggs' refresh window to cover a weekly firing,
    and moves compress_after above it, both from their constants."""

    def _get(self) -> dict:
        return next(
            m for m in MINUTE_MIGRATIONS
            if m["id"] == "061_minute_cagg_weekly_refresh_window"
        )

    def test_refresh_window_covers_a_weekly_firing(self) -> None:
        """A Saturday firing lands Monday's bars ~5.5 days old; the window
        must reach them or Monday never materializes."""
        from datetime import timedelta

        from manta_trading.constants import MINUTE_CAGG_REFRESH_START_OFFSET

        assert MINUTE_CAGG_REFRESH_START_OFFSET >= timedelta(days=7)

    def test_renders_both_constants(self) -> None:
        from manta_trading.constants import (
            MINUTE_CAGG_COMPRESS_AFTER,
            MINUTE_CAGG_REFRESH_START_OFFSET,
        )

        sql = self._get()["sql"]
        for td in (MINUTE_CAGG_REFRESH_START_OFFSET, MINUTE_CAGG_COMPRESS_AFTER):
            assert f"INTERVAL '{int(td.total_seconds())} seconds'" in sql

    def test_reuses_053_refresh_block(self) -> None:
        """One block converges the refresh policies; 061 re-runs it."""
        m053 = next(m for m in MINUTE_MIGRATIONS if m["id"] == _MIGRATION_053_ID)
        assert m053["sql"] in self._get()["sql"]

    def test_compression_targets_all_four_minute_caggs(self) -> None:
        sql = self._get()["sql"]
        assert "policy_compression" in sql
        for view in _MINUTE_CAGG_VIEW_NAMES:
            assert f"'{view}'" in sql


class TestMigration054DailyMonthlyRefreshWindow:
    def _get(self) -> dict:
        return next(m for m in MINUTE_MIGRATIONS if m["id"] == _MIGRATION_054_ID)

    def test_renders_the_constant_and_keeps_a_two_month_window(self) -> None:
        from datetime import timedelta

        from manta_trading.constants import DAILY_MONTHLY_REFRESH_START_OFFSET

        seconds = int(DAILY_MONTHLY_REFRESH_START_OFFSET.total_seconds())
        assert f"INTERVAL '{seconds} seconds'" in self._get()["sql"]
        # start − end must cover two 31-day buckets, or TimescaleDB raises 22023.
        assert DAILY_MONTHLY_REFRESH_START_OFFSET - timedelta(days=30) >= timedelta(days=62)

    def test_035_renders_the_same_constant(self) -> None:
        from manta_trading.constants import DAILY_MONTHLY_REFRESH_START_OFFSET

        m035 = next(
            m for m in MINUTE_MIGRATIONS if m["id"] == "035_cagg_refresh_policies"
        )
        seconds = int(DAILY_MONTHLY_REFRESH_START_OFFSET.total_seconds())
        assert f"start_offset  => INTERVAL '{seconds} seconds'" in m035["sql"]
        assert "start_offset  => INTERVAL '90 days'" not in m035["sql"]


class TestMigration075DailyQuarterlyRefreshWindow:
    """The policy fails when its window holds no whole quarter (issue #103)."""

    END_OFFSET = timedelta(days=90)

    @classmethod
    def _days_without_a_quarter(cls, start_offset: timedelta) -> list[date]:
        """Days of 2026 to 2029 on which a run at 05:44 finds no whole quarter."""
        first = datetime(2026, 1, 1, 5, 44)
        starts = [datetime(y, m, 1) for y in range(2024, 2031) for m in (1, 4, 7, 10)]
        quarters = list(itertools.pairwise(starts))
        runs = [first + timedelta(days=n) for n in range(4 * 365)]
        return [
            run.date()
            for run in runs
            if not any(
                run - start_offset <= start and end <= run - cls.END_OFFSET
                for start, end in quarters
            )
        ]

    def test_every_day_finds_a_whole_quarter(self) -> None:
        # The old value, to show that the check sees the fault.
        assert date(2026, 12, 27) in self._days_without_a_quarter(timedelta(days=270))
        assert self._days_without_a_quarter(DAILY_QUARTERLY_REFRESH_START_OFFSET) == []

    @pytest.mark.parametrize(
        "migration", ["035_cagg_refresh_policies", "075_daily_quarterly_refresh_window"]
    )
    def test_both_migrations_render_the_constant(self, migration: str) -> None:
        sql = next(m for m in MINUTE_MIGRATIONS if m["id"] == migration)["sql"]
        seconds = int(DAILY_QUARTERLY_REFRESH_START_OFFSET.total_seconds())
        assert f"INTERVAL '{seconds} seconds'" in sql
        assert "270 days" not in sql


class TestMigration053MinuteCaggRefreshOffsets:
    """053 re-issues the refresh-offset widening from one constant (issue #20):
    a restore replay of 035 had silently reverted 037's widening."""

    def _get(self) -> dict:
        return next(m for m in MINUTE_MIGRATIONS if m["id"] == _MIGRATION_053_ID)

    def test_targets_all_four_minute_caggs(self) -> None:
        sql = self._get()["sql"]
        for view in (
            "minute_5min_ohlcv",
            "minute_15min_ohlcv",
            "minute_hourly_ohlcv",
            "minute_4hour_ohlcv",
        ):
            assert view in sql

    def test_offset_renders_from_constant(self) -> None:
        from manta_trading.constants import MINUTE_CAGG_REFRESH_START_OFFSET

        seconds = int(MINUTE_CAGG_REFRESH_START_OFFSET.total_seconds())
        expected = f"INTERVAL '{seconds} seconds'"
        assert expected in self._get()["sql"]
        assert "2 hours" not in self._get()["sql"]

    def test_035_renders_the_same_constant(self) -> None:
        """One value, one source: a replay of 035 must not regress the offset."""
        from manta_trading.constants import MINUTE_CAGG_REFRESH_START_OFFSET

        m035 = next(
            m for m in MINUTE_MIGRATIONS if m["id"] == "035_cagg_refresh_policies"
        )
        seconds = int(MINUTE_CAGG_REFRESH_START_OFFSET.total_seconds())
        expected = f"INTERVAL '{seconds} seconds'"
        assert m035["sql"].count(expected) == 4
        assert "INTERVAL '2 hours'" not in m035["sql"]
