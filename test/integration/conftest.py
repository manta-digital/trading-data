"""Shared fixtures for integration tests.

The ``ephemeral_db`` fixture lives in ``test/conftest.py`` (shared with the
load tier); only integration-specific fixtures belong here.

This module must never read the production DB URL. On 2026-08-04 the previous
``instruments_clean_db`` — which connected to ``MT_TIMESCALE_DB_URL`` directly —
truncated six production tables when a test runner injected a whole ``.env``
into the environment. A destructive-by-design fixture may only target a
database it created itself; both fixtures below can only name the throwaway
database ``ephemeral_db`` just minted.
``test_prod_url_guard.py`` enforces the no-new-prod-URL-reads ratchet for the
whole tier.
"""

from __future__ import annotations

import subprocess
import uuid
from collections.abc import AsyncIterator, Iterator
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import urlparse, urlunparse

import psycopg
import pytest
from tick_support.database import (
    ProvisionedTickDb,
    apply_artifact_or_fail,
    apply_tick_track_as,
    drop_tick_db,
)

PROVISION_SQL = Path(__file__).resolve().parents[2] / "scripts" / "provision_roles.sql"

if TYPE_CHECKING:
    from manta_trading.data.kalshi.repository import CatalogRepository

# ``migrated_db`` (ephemeral DB + full migration chain) lives in
# ``test/conftest.py`` so the unit tier's DB-backed tests share it.


@pytest.fixture()
def instruments_clean_db(migrated_db: str) -> str:
    """Ephemeral DB rolled back to the pre-slice-141 instruments state.

    For slice-141 orchestrator tests. Rolls the freshly-migrated throwaway
    database back to pre-141: drops the 015/016/017 constraints/columns and
    removes those ledger rows so the orchestrator re-applies them. No reset
    on teardown — the database is dropped.
    """
    with psycopg.connect(migrated_db) as conn:
        conn.execute(
            "TRUNCATE TABLE provider_symbol_mapping, instruments "
            "RESTART IDENTITY CASCADE"
        )
        conn.execute(
            "ALTER TABLE instruments DROP CONSTRAINT IF EXISTS "
            "instruments_eodhd_type_check"
        )
        conn.execute(
            "ALTER TABLE instruments DROP CONSTRAINT IF EXISTS "
            "instruments_eodhd_exchange_check"
        )
        conn.execute("ALTER TABLE instruments ALTER COLUMN eodhd_type DROP NOT NULL")
        conn.execute(
            "ALTER TABLE instruments ALTER COLUMN eodhd_exchange DROP NOT NULL"
        )
        conn.execute(
            "ALTER TABLE instruments ADD COLUMN IF NOT EXISTS active "
            "BOOLEAN DEFAULT TRUE"
        )
        conn.execute(
            "DELETE FROM schema_migrations WHERE migration_id IN "
            "('015_instruments_lifecycle_columns', "
            " '016_instruments_eodhd_type_not_null', "
            " '017_instruments_drop_active')"
        )
        conn.commit()
    return migrated_db


# ---------------------------------------------------------------------------
# Application role (slice 913; shared with slice 176)
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def provisioned_roles(session_migrated_db: str) -> Iterator[tuple[str, str]]:
    """Apply the real provisioning artifact to an ephemeral migrated database.

    Yields ``(db_url, app_role)``. The artifact under test is
    ``scripts/provision_roles.sql`` itself — not a re-implementation — so a
    defect in the file the production run applies is a test failure here.

    Session-scoped: every test here is read-only apart from transactions it
    rolls back, so re-running 52 migrations per test bought nothing and cost
    ~5 minutes. One database is built for the whole module instead.

    Skips only when the database is *not configured* (via
    ``session_migrated_db``). Provisioning failures deliberately propagate: a
    broad except-to-skip would turn this entire suite green while asserting
    nothing, which is the one outcome this slice cannot tolerate.
    """
    suffix = uuid.uuid4().hex[:10]
    app_role = f"t913_app_{suffix}"
    migrate_role = f"t913_mig_{suffix}"

    result = subprocess.run(
        [
            "psql",
            session_migrated_db,
            "-v",
            "ON_ERROR_STOP=1",
            "-q",
            "-v",
            f"app_role={app_role}",
            "-v",
            f"migrate_role={migrate_role}",
            "-f",
            str(PROVISION_SQL),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        pytest.fail(
            f"provision_roles.sql failed (exit {result.returncode}):\n"
            f"{result.stdout}\n{result.stderr}"
        )

    # PostgreSQL 16 changed CREATEROLE: creating a role no longer confers
    # USAGE on it, only ADMIN. Without USAGE the runner cannot `SET ROLE` into
    # the role it just made, nor `DROP OWNED BY` it at teardown — both fail
    # with "permission denied". `WITH SET TRUE` restores exactly that, and
    # only for these per-run throwaway roles.
    with psycopg.connect(session_migrated_db, autocommit=True) as grantor:
        for role in (app_role, migrate_role):
            grantor.execute(f'GRANT "{role}" TO CURRENT_USER WITH SET TRUE')

    try:
        yield session_migrated_db, app_role
    finally:
        # DROP ROLE fails while the role holds grants or owns objects.
        admin_url = urlunparse(urlparse(session_migrated_db)._replace(path="/postgres"))
        with psycopg.connect(session_migrated_db, autocommit=True) as conn:
            for role in (app_role, migrate_role):
                conn.execute(f'DROP OWNED BY "{role}" CASCADE')
        with psycopg.connect(admin_url, autocommit=True) as admin:
            for role in (app_role, migrate_role):
                # Revoke first: the membership granted above is itself a
                # dependency that would otherwise block the drop, and leaving
                # it behind trips the membership assertion in
                # test_test_admin_role.py.
                admin.execute(f'REVOKE "{role}" FROM CURRENT_USER')
                admin.execute(f'DROP ROLE IF EXISTS "{role}"')


@pytest.fixture
def app_conn(
    provisioned_roles: tuple[str, str],
) -> Iterator[psycopg.Connection]:
    """Connection to the ephemeral database with the session role set to the app role.

    ``SET ROLE`` is authorized against ``session_user``, so it succeeds only
    while the connecting credential is a superuser or a member of the target
    role. A failure here must propagate rather than skip — see the module
    docstring.

    ``lock_timeout`` is set so that a future change reintroducing lock
    contention fails fast instead of hanging the suite, which is how the
    production-targeting revision of these tests was discovered.
    """
    db_url, app_role = provisioned_roles
    with psycopg.connect(db_url, autocommit=True) as conn:
        conn.execute("SET statement_timeout = '30s'")
        conn.execute("SET lock_timeout = '5s'")
        conn.execute(f'SET ROLE "{app_role}"')
        yield conn


@pytest.fixture
def symbol_prefix(request: pytest.FixtureRequest) -> str:
    """A symbol prefix unique to this test (slice 176).

    Tests that seed ``instruments`` or the bar tables share the session
    database, so each one names its symbols from this prefix to avoid
    colliding with another test's rows. Upper-case letters only, so it is a
    valid ticker stem; the caller appends a suffix (``f"{prefix}A"``).
    """
    digest = uuid.uuid5(uuid.NAMESPACE_URL, request.node.nodeid).int
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    stem = ""
    for _ in range(6):
        digest, index = divmod(digest, len(letters))
        stem += letters[index]
    return f"Z{stem}"


# ---------------------------------------------------------------------------
# Kalshi (slice 262): a throwaway database with the kalshi track applied
# ---------------------------------------------------------------------------


@pytest.fixture()
def kalshi_bare_db(ephemeral_db: str) -> str:
    """Throwaway database with the TimescaleDB extension, nothing else
    (``kalshi_005`` creates a hypertable; production's ``trading`` database
    already has the extension from the minute track)."""
    from kalshi_support.schema import ensure_timescaledb

    return ensure_timescaledb(ephemeral_db)


@pytest.fixture()
def kalshi_db(ephemeral_db: str) -> str:
    """Bare throwaway database → extension → kalshi track applied."""
    from kalshi_support.schema import apply_kalshi_track

    return apply_kalshi_track(ephemeral_db)


@pytest.fixture()
async def kalshi_conn(kalshi_db: str) -> AsyncIterator[psycopg.AsyncConnection[Any]]:
    """One async connection in autocommit mode — the sync's own model, where
    every write is inside an explicit ``transaction()`` block."""
    async with await psycopg.AsyncConnection.connect(
        kalshi_db, autocommit=True
    ) as conn:
        yield conn


@pytest.fixture()
def kalshi_repo(kalshi_conn: psycopg.AsyncConnection[Any]) -> CatalogRepository:
    from manta_trading.data.kalshi.repository import CatalogRepository

    return CatalogRepository(kalshi_conn)


# ---------------------------------------------------------------------------
# Tick database (slice 923): the provisioning artifact applied for real
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def provisioned_tick_db(test_admin_url: str) -> Iterator[ProvisionedTickDb]:
    """A tick database built by the real artifact, in the documented order.

    Provision → apply the tick track as the migrate role (``mt data init
    --database tick``) → provision again. The second run is what makes the
    ledger SELECT-only: the migrate role's default privileges grant DML on
    every table it creates, the ledger included, and the ledger does not exist
    until the track is applied (measured, slice 923).

    Per-run names, because roles are cluster-wide and the test cluster must
    never gain a real ``tick_app``. Session-scoped: the privilege suite is
    read-only apart from work it rolls back or undoes.
    """
    suffix = uuid.uuid4().hex[:10]
    name = f"mt_test_tp{suffix}"
    tick = ProvisionedTickDb(
        name=name,
        url=urlunparse(urlparse(test_admin_url)._replace(path=f"/{name}")),
        app_role=f"t923_app_{suffix}",
        migrate_role=f"t923_mig_{suffix}",
    )
    try:
        apply_artifact_or_fail(tick, test_admin_url)
        # The artifact grants SET on the migrate role only (it needs it for
        # CREATE DATABASE ... OWNER). The suite also SETs ROLE to the app role;
        # PostgreSQL 16+ CREATEROLE confers ADMIN but not SET (see 913).
        with psycopg.connect(test_admin_url, autocommit=True) as grantor:
            grantor.execute(f'GRANT "{tick.app_role}" TO CURRENT_USER WITH SET TRUE')
        apply_tick_track_as(tick.url, tick.migrate_role)
        apply_artifact_or_fail(tick, test_admin_url)
        yield tick
    finally:
        drop_tick_db(tick, test_admin_url)


@pytest.fixture
def tick_conn(migrated_tick_db: str) -> Iterator[psycopg.Connection[Any]]:
    """An autocommit connection to :func:`migrated_tick_db` (slice 222).

    Autocommit, so a statement a constraint rejects does not abort the next.
    """
    with psycopg.connect(migrated_tick_db, autocommit=True) as conn:
        yield conn
