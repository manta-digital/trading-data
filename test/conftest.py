"""Shared test fixtures for database availability.

Also home to the runtime prod-URL scrub (see ``pytest_configure``). The
per-tier ratchet guards in ``_prod_url_guard.py`` are *static* — they stop new
code from reading the production variable, but cannot make the 21 allowlisted
readers safe at runtime. This module closes that half: it removes the variable
from the environment before collection unless the run explicitly opts in.
"""

from __future__ import annotations

import os
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any
from urllib.parse import urlparse, urlunparse

import psycopg
import pytest
from _prod_url_guard import PRIMARY_URL_VAR, PROD_URL_VARS

_PROD_OPT_IN_VAR = "MT_ALLOW_PROD_READS"

# Typer colors `--help` output whenever GITHUB_ACTIONS is set, which splits the
# option names the help tests look for. Typer reads this once, when its
# rich_utils is imported, so it is set here, before any test module loads.
os.environ["_TYPER_FORCE_DISABLE_TERMINAL"] = "1"


def scrub_prod_urls() -> list[str]:
    """Remove every production DB URL from ``os.environ``; return those removed.

    ``MT_ALLOW_PROD_READS=1`` exempts only the primary read variable. The tick
    variables (slice 923 D9) are always removed: no test reads real tick data.
    """
    opted_in = os.environ.get(_PROD_OPT_IN_VAR) == "1"
    removed: list[str] = []
    for name in PROD_URL_VARS:
        if opted_in and name == PRIMARY_URL_VAR:
            continue
        if os.environ.pop(name, ""):
            removed.append(name)
    return removed


def pytest_configure(config: pytest.Config) -> None:
    """Scrub the production DB URLs from the environment before collection.

    The destructive integration tests (``DROP TABLE daily_ohlcv CASCADE``,
    ``TRUNCATE ... CASCADE``) read ``MT_TIMESCALE_DB_URL`` via ``os.environ``
    at *module import time*, so a fixture-level check runs far too late and a
    caller-side ``env.pop()`` only protects the one command that remembers it.
    Removing the variable here means those modules see nothing and skip
    themselves — the tier is safe no matter how pytest was invoked.

    Fails closed: the safe state is the *absence* of configuration. Opt in
    with ``MT_ALLOW_PROD_READS=1`` for the read-only checks that genuinely
    need real production data; that opt-in covers only the primary read
    variable, and is deliberately not something any fixture or ``.env`` sets
    for you. The tick-database variables are scrubbed the same way (slice 923).
    """
    global _PRODUCTION_ENDPOINT
    _PRODUCTION_ENDPOINT = endpoint_of(os.environ.get(PRIMARY_URL_VAR, ""))

    config.stash[_prod_urls_scrubbed] = scrub_prod_urls()


_prod_urls_scrubbed = pytest.StashKey[list[str]]()


# Fixtures that create a throwaway database. A test that uses one, directly or
# through another fixture, gets the `database` marker.
DATABASE_FIXTURES = frozenset(
    {
        "ephemeral_db",
        "session_ephemeral_db",
        "module_migrated_db",
        "module_pre_swap_db",
        "ephemeral_tick_db",
        "second_migrated_tick_db",
        "restore_source_db",
    }
)


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Mark tests that need a database, so CI can leave them out by name."""
    for item in items:
        if DATABASE_FIXTURES.intersection(getattr(item, "fixturenames", ())):
            item.add_marker(pytest.mark.database)


def pytest_report_header(config: pytest.Config) -> list[str]:
    """Make the scrub visible, so a wall of skips is never mysterious."""
    scrubbed = config.stash.get(_prod_urls_scrubbed, [])
    if scrubbed:
        return [
            f"{', '.join(scrubbed)} scrubbed from env (prod-safety guard); "
            f"tests needing them will skip. Set {_PROD_OPT_IN_VAR}=1 to allow "
            f"read-only production access via {PRIMARY_URL_VAR}."
        ]
    return []


_PRODUCTION_ENDPOINT: str | None = None
"""Production's ``host:port``, captured in ``pytest_configure`` before the
production URL is scrubbed from the environment.

Only the endpoint is kept — never the credentials — and it exists solely so
:func:`points_at_production` can refuse a test run aimed at production. Capturing
it here avoids hard-coding a host address in the test suite, which would go stale
the first time production moved.
"""


def endpoint_of(url: str) -> str | None:
    """Return ``host:port`` for ``url``, or ``None`` if it names no host."""
    if not url:
        return None
    parsed = urlparse(url)
    if not parsed.hostname:
        return None
    return f"{parsed.hostname}:{parsed.port or 5432}"


def points_at_production(test_url: str, production_endpoint: str | None) -> bool:
    """Whether ``test_url`` resolves to the same server as production.

    Compares the semantic endpoint rather than the string, so a URL carrying
    different credentials, a different database name, or a trailing parameter is
    still caught.

    Returns ``False`` when production's endpoint is unknown — the suite cannot
    compare against something it was never told. That is a real limit of this
    guard, not an oversight: it protects a misconfigured ``.env`` on a machine
    that also has production configured, which is the case that has actually
    occurred.
    """
    if not production_endpoint:
        return False
    return endpoint_of(test_url) == production_endpoint


def require_usable_test_endpoint() -> None:
    """Fail — never skip — when the test database is missing or is production.

    ``pytest.skip`` here would produce a green run that tested nothing, which is
    the outcome this project rejects outright. A missing test database is a
    configuration error, and it should read like one.
    """
    if not TEST_ADMIN_URL:
        pytest.fail(
            "MT_TIMESCALE_TEST_URL is not set, so no throwaway database can be "
            "created. Set it to the dedicated test cluster — see "
            "project-documents/user/runbooks/test-database-cluster.md. This is "
            "a failure rather than a skip on purpose: a skipped database tier "
            "is indistinguishable from a passing one."
        )
    if points_at_production(TEST_ADMIN_URL, _PRODUCTION_ENDPOINT):
        pytest.fail(
            f"MT_TIMESCALE_TEST_URL points at production ({_PRODUCTION_ENDPOINT}). "
            "The suite creates and drops databases, so it must never be aimed "
            "there. Point it at the dedicated test cluster."
        )


TEST_ADMIN_URL = os.environ.get("MT_TIMESCALE_TEST_URL", "")
"""Admin URL used to create/drop throwaway databases.

Must point at a TimescaleDB-equipped Postgres instance, e.g.
``postgresql://postgres:pw@host:5432/postgres``. Deliberately separate from
``MT_TIMESCALE_DB_URL``: tests that create and drop databases must never be
pointed at production by an unset variable defaulting to the working DB.
"""


class MaskedUrl(str):
    """A connection URL whose *printed* form hides the password.

    pytest renders each fixture's value with ``repr()`` in the header of a
    failure traceback, so handing tests a plain string puts the test-admin
    password into the output of every failing run — and into CI logs once those
    exist. Subclassing ``str`` keeps the real value intact for ``psycopg``,
    which needs the actual characters; only ``repr()`` is masked.

    ``str()`` is deliberately NOT masked: it must keep returning the working
    URL. That means an f-string or ``%s`` in a log statement still leaks. This
    class closes the traceback path, which is the one that fires on every
    failure; it is not a general-purpose redaction.
    """

    __slots__ = ()

    def __repr__(self) -> str:
        parsed = urlparse(str(self))
        if not parsed.password:
            return super().__repr__()
        userinfo = f"{parsed.username}:***" if parsed.username else "***"
        host = parsed.hostname or ""
        if parsed.port:
            host = f"{host}:{parsed.port}"
        masked = urlunparse(parsed._replace(netloc=f"{userinfo}@{host}"))
        return repr(masked)


def swap_dbname(url: str, new_db: str) -> MaskedUrl:
    """Return ``url`` with the path component replaced by ``new_db``.

    The result is a :class:`MaskedUrl` so that a failing test does not print
    the password in its traceback header.
    """
    parsed = urlparse(url)
    return MaskedUrl(urlunparse(parsed._replace(path=f"/{new_db}")))


#: Throwaway database names are this long: the prefix plus random hex.
_THROWAWAY_NAME_LEN = 20


@contextmanager
def _throwaway_database(prefix: str) -> Iterator[MaskedUrl]:
    """Create a ``<prefix><hex>`` database, yield its URL, drop it on exit.

    The one create / terminate / drop block behind every throwaway-database
    fixture (slice 923 D8). Every prefix starts ``mt_test_``, which is what
    marks a database as the suite's to drop.
    """
    require_usable_test_endpoint()

    db_name = prefix + uuid.uuid4().hex[: _THROWAWAY_NAME_LEN - len(prefix)]
    with psycopg.connect(TEST_ADMIN_URL, autocommit=True) as admin:
        admin.execute(f'CREATE DATABASE "{db_name}"')

    try:
        yield swap_dbname(TEST_ADMIN_URL, db_name)
    finally:
        with psycopg.connect(TEST_ADMIN_URL, autocommit=True) as admin:
            # Terminate live connections so DROP DATABASE doesn't block.
            # Skip superuser backends: pg_signal_backend does not permit
            # signalling them ("Only roles with the SUPERUSER attribute may
            # terminate processes of roles with the SUPERUSER attribute"), and
            # since the test-admin credential is deliberately not a superuser
            # (913 D9), attempting it aborts teardown. A superuser connected to
            # a throwaway database is an operator looking at it, not something
            # the suite should be killing anyway.
            admin.execute(
                "SELECT pg_terminate_backend(a.pid) FROM pg_stat_activity a "
                "JOIN pg_roles r ON r.rolname = a.usename "
                "WHERE a.datname = %s AND a.pid <> pg_backend_pid() "
                "AND NOT r.rolsuper",
                (db_name,),
            )
            admin.execute(f'DROP DATABASE IF EXISTS "{db_name}"')


@pytest.fixture(scope="session")
def test_admin_url() -> str:
    """The verified test-cluster admin URL.

    Provided as a fixture rather than an import because ``test/integration/``
    has its own ``conftest``, which shadows this module for anything under it.
    Fixtures resolve through the conftest chain and are unaffected.
    """
    require_usable_test_endpoint()
    return TEST_ADMIN_URL


@pytest.fixture(scope="function")
def ephemeral_db() -> Iterator[str]:
    """Create a UUID-named database, yield its URL, drop it on teardown.

    A genuinely empty database, so migration-level tests neither mutate shared
    state nor inherit another database's chunk layout. Shared at the ``test/``
    level so both the integration and load tiers can use it.
    """
    with _throwaway_database("mt_test_") as url:
        yield url


@pytest.fixture()
def migrated_db(ephemeral_db: str) -> str:
    """Ephemeral database with the full migration chain applied.

    The standard base for any test that needs real schema and may write:
    it can only name a database that did not exist before the test. Skips
    (via ``ephemeral_db``) when ``MT_TIMESCALE_TEST_URL`` is unset.
    """
    from psycopg_pool import ConnectionPool

    from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS
    from manta_trading.market.schema.runner import apply_migrations

    with ConnectionPool(ephemeral_db, min_size=1, max_size=2) as pool:
        apply_migrations(pool, MINUTE_MIGRATIONS)
    return ephemeral_db


@pytest.fixture(scope="session")
def session_ephemeral_db() -> Iterator[str]:
    """Session-scoped twin of :func:`ephemeral_db`.

    Same guarantee — a UUID-named database the fixture created and drops — but
    built once per session. For suites whose tests do not mutate shared state
    (read-only checks, or writes they roll back), per-test rebuilds are pure
    cost: the migration chain is 50+ steps.

    Prefer the function-scoped fixtures when tests write. Isolation is the
    default for a reason; this is the deliberate exception.
    """
    with _throwaway_database("mt_test_s") as url:
        yield url


@pytest.fixture(scope="session")
def session_migrated_db(session_ephemeral_db: str) -> str:
    """Session-scoped twin of :func:`migrated_db` — full chain, built once."""
    from psycopg_pool import ConnectionPool

    from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS
    from manta_trading.market.schema.runner import apply_migrations

    with ConnectionPool(session_ephemeral_db, min_size=1, max_size=2) as pool:
        apply_migrations(pool, MINUTE_MIGRATIONS)
    return session_ephemeral_db


@pytest.fixture(scope="module")
def module_migrated_db() -> Iterator[str]:
    """Module-scoped :func:`migrated_db`: one throwaway database per test file.

    For a file whose tests share one loaded dataset and only read it after
    the fixture builds it (slice 172's fixture-day rollups).
    """
    from psycopg_pool import ConnectionPool

    from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS
    from manta_trading.market.schema.runner import apply_migrations

    with _throwaway_database("mt_test_m") as url:
        with ConnectionPool(url, min_size=1, max_size=2) as pool:
            apply_migrations(pool, MINUTE_MIGRATIONS)
        yield url


PRE_SWAP_MIGRATION_ID = "063_minute_eligible_rollups_next"
"""The last migration before 064 swaps the ``_next`` caggs in (slice 173)."""


def pre_swap_minute_migrations() -> list[dict[str, Any]]:
    """The minute chain through 063: the state production is in between
    slice 172's build and slice 173's swap, where the ``_next`` caggs exist."""
    from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS

    ids = [m["id"] for m in MINUTE_MIGRATIONS]
    return MINUTE_MIGRATIONS[: ids.index(PRE_SWAP_MIGRATION_ID) + 1]


def _apply_minute_chain(url: str, migrations: list[dict[str, Any]]) -> None:
    from psycopg_pool import ConnectionPool

    from manta_trading.market.schema.runner import apply_migrations

    with ConnectionPool(url, min_size=1, max_size=2) as pool:
        apply_migrations(pool, migrations)


@pytest.fixture()
def pre_swap_db(ephemeral_db: str) -> str:
    """:func:`migrated_db` stopped before 064, so the ``_next`` caggs exist."""
    _apply_minute_chain(ephemeral_db, pre_swap_minute_migrations())
    return ephemeral_db


@pytest.fixture(scope="module")
def module_pre_swap_db() -> Iterator[str]:
    """Module-scoped :func:`pre_swap_db`."""
    with _throwaway_database("mt_test_p") as url:
        _apply_minute_chain(url, pre_swap_minute_migrations())
        yield url


@pytest.fixture
def ephemeral_tick_db() -> Iterator[str]:
    """A bare throwaway database standing in for the tick database (slice 923).

    Owned by the test admin, like :func:`ephemeral_db`; the ``mt_test_t``
    prefix only makes a leftover recognisable. Role and ownership behaviour is
    ``provisioned_tick_db``'s job, not this fixture's.
    """
    with _throwaway_database("mt_test_t") as url:
        yield url


@pytest.fixture
def migrated_tick_db(ephemeral_tick_db: str) -> str:
    """:func:`ephemeral_tick_db` with ``TRACKS["tick"]`` applied."""
    from psycopg_pool import ConnectionPool

    from manta_trading.market.schema.migrations import TRACKS
    from manta_trading.market.schema.runner import apply_migrations

    with ConnectionPool(ephemeral_tick_db, min_size=1, max_size=2) as pool:
        apply_migrations(pool, TRACKS["tick"])
    return ephemeral_tick_db


@pytest.fixture
def second_migrated_tick_db() -> Iterator[str]:
    """A second, independent migrated tick database (slice 223).

    For tests that rebuild one database's manifest in another, such as
    re-adopting the archive into a fresh tick database.
    """
    from psycopg_pool import ConnectionPool

    from manta_trading.market.schema.migrations import TRACKS
    from manta_trading.market.schema.runner import apply_migrations

    with _throwaway_database("mt_test_t") as url:
        with ConnectionPool(url, min_size=1, max_size=2) as pool:
            apply_migrations(pool, TRACKS["tick"])
        yield url


PROVIDER_MIGRATION_ID = "073_minute_ohlcv_provider"
"""The migration that adds ``minute_ohlcv.provider`` (slice 179)."""


@pytest.fixture
def restore_source_db() -> Iterator[str]:
    """A second throwaway minute database, one migration behind (slice 179).

    It stands in for the backup of 2026-12-13, whose ``minute_ohlcv`` has no
    ``provider`` column. ``migrated_db`` plays production.
    """
    from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS

    ids = [m["id"] for m in MINUTE_MIGRATIONS]
    with _throwaway_database("mt_test_b") as url:
        _apply_minute_chain(url, MINUTE_MIGRATIONS[: ids.index(PROVIDER_MIGRATION_ID)])
        yield url


@pytest.fixture
def market_db_url() -> str:
    """PostgreSQL connection URL for the market (daily OHLCV) database.

    Reads from MT_MARKET_DB_URL environment variable.
    Skips the test if not set.
    """
    url = os.environ.get("MT_MARKET_DB_URL")
    if not url:
        pytest.skip("MT_MARKET_DB_URL not set")
    return url


@pytest.fixture
def timescale_db_url() -> str:
    """PostgreSQL connection URL for the TimescaleDB (minute data) database.

    Reads from MT_TIMESCALE_DB_URL environment variable.
    Skips the test if not set.
    """
    url = os.environ.get("MT_TIMESCALE_DB_URL")
    if not url:
        pytest.skip("MT_TIMESCALE_DB_URL not set")
    return url
