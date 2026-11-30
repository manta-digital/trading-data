"""The slice 228 restore drill's primary restore path, from the base alone.

Prepare, read production, restore the archive, restore the database from the
newest base backup (crash recovery from the WAL the base carries), and compare
it with production. Each step records expected against seen and raises
``StepFailed`` (or ``DrillError``) naming the first difference. Production is
only read; nothing is written to it.
"""

from __future__ import annotations

import os
import re
import shutil
import time
from pathlib import Path
from typing import Any

import psycopg
from cutover_common import Step, StepFailed
from drill_228_bookkeeping import BOOKKEEPING_TABLES, table_md5
from drill_228_context import (
    SHOWN_FAILURES,
    DrillContext,
    check,
    connect_production,
    connect_scratch,
    scratch_url,
)
from drill_228_fingerprint import diff_databases
from drill_228_host import (
    backed_up_set,
    check_archive_against_snapshot,
    load_excludes,
    parse_restic_ls,
    prime_sudo,
    restic,
    run,
    sudo_n,
)
from drill_228_lifecycle import (
    BASE_EXTRACT_TIMEOUT,
    DRILL_ROOT,
    PG_BIN,
    RESTIC_TIMEOUT,
    RESTORE_NAME,
    VERIFYBACKUP_TIMEOUT,
    acquire_drill_lock,
    assert_drill_path,
    create_drill_dir,
    sweep_leftovers,
)
from drill_228_scratch import (
    PRIMARY_SETTINGS,
    empty_auto_conf,
    start_scratch,
    write_scratch_conf,
)
from psycopg import sql

#: Room for the archive copy and a scratch server holding both databases.
SPACE_FACTOR = 3
_BASE_NAME = re.compile(r"^\d{8}$")
_EVIDENCE_LINES = 8


def _tree_bytes(path: Path) -> int:
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())


def latest_base(ctx: DrillContext) -> Path:
    bases = sorted(p for p in ctx.base_dir.iterdir() if _BASE_NAME.match(p.name))
    if not bases:
        raise StepFailed(f"no base backup under {ctx.base_dir}")
    return bases[-1]


# --- Prepare --------------------------------------------------------------------


def step_prepare(ctx: DrillContext, step: Step) -> None:
    ctx.lock = acquire_drill_lock()
    step.seen.append(f"drill lock held: {ctx.lock.path}")
    prime_sudo()
    removed = sweep_leftovers(ctx.lock, run, sudo_n)
    step.seen.append(f"leftovers removed: {[str(p) for p in removed] or 'none'}")
    ctx.base = latest_base(ctx)
    footprint = _tree_bytes(ctx.archive) + _tree_bytes(ctx.base)
    free = shutil.disk_usage(DRILL_ROOT).free
    step.seen.append(
        f"free space: need {SPACE_FACTOR} x {footprint} bytes (archive + base "
        f"{ctx.base.name}), seen {free} free on {DRILL_ROOT}"
    )
    if free < SPACE_FACTOR * footprint:
        raise StepFailed(
            f"not enough space: need {SPACE_FACTOR * footprint}, have {free}"
        )
    ctx.drill = create_drill_dir(ctx.stamp)
    step.seen.append(f"drill directory: {ctx.drill}")


# --- Read production ------------------------------------------------------------


def _privileges(prod: psycopg.Connection[Any], step: Step) -> None:
    rows = prod.execute(
        "SELECT c.relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace"
        " WHERE n.nspname = 'public' AND c.relkind IN ('r', 'p')"
        " AND NOT has_table_privilege(c.oid, 'SELECT')"
    ).fetchall()
    check(step, "public tables without SELECT", [], [r[0] for r in rows])


def _settings(ctx: DrillContext, prod: psycopg.Connection[Any], step: Step) -> None:
    rows = prod.execute(
        "SELECT name, setting FROM pg_settings WHERE name = ANY(%s)",
        (list(PRIMARY_SETTINGS),),
    ).fetchall()
    ctx.prod_settings = {str(n): str(v) for n, v in rows}
    check(step, "settings read", sorted(PRIMARY_SETTINGS), sorted(ctx.prod_settings))
    step.seen.append(f"production settings: {ctx.prod_settings}")


def step_read_production(ctx: DrillContext, step: Step) -> None:
    ctx.prod = connect_production(ctx)
    _privileges(ctx.prod, step)
    _settings(ctx, ctx.prod, step)
    excludes = load_excludes()
    ctx.live_set = backed_up_set(ctx.archive, excludes)
    step.seen.append(f"live archive backed-up set: {ctx.live_set.describe()}")
    listing = restic(
        ctx.env_file,
        ["ls", "--json", "--recursive", "latest", str(ctx.archive)],
        RESTIC_TIMEOUT.total_seconds(),
    )
    ctx.evidence["restic ls --json (first lines)"] = listing.splitlines()[
        :_EVIDENCE_LINES
    ]
    snapshot = parse_restic_ls(listing, excludes)
    step.seen.append(
        f"snapshot {snapshot.time.isoformat()}: {snapshot.files.count} files, "
        f"{snapshot.files.bytes} bytes"
    )
    check_archive_against_snapshot(ctx.live_set, snapshot)


# --- Restore the archive --------------------------------------------------------


def step_restore_archive(ctx: DrillContext, step: Step) -> None:
    target = ctx.need_drill() / RESTORE_NAME
    target.mkdir()
    started = time.monotonic()
    restic(
        ctx.env_file,
        ["restore", "latest", "--target", str(target), "--include", str(ctx.archive)],
        RESTIC_TIMEOUT.total_seconds(),
    )
    ctx.timings["restic restore (s)"] = time.monotonic() - started
    restored = assert_drill_path(ctx.restored_archive)
    owner = f"{os.getuid()}:{os.getgid()}"
    result = sudo_n(["chown", "-R", owner, str(restored)])
    check(step, f"chown -R {owner} {restored} exit", 0, result.returncode)
    seen = backed_up_set(restored, load_excludes(), logical_root=ctx.archive)
    if ctx.live_set is None:
        raise StepFailed("reading production did not record the live archive set")
    check(step, "restored files", ctx.live_set.count, seen.count)
    check(step, "restored bytes", ctx.live_set.bytes, seen.bytes)


# --- Restore the database -------------------------------------------------------


def _extract(ctx: DrillContext, step: Step) -> None:
    if ctx.base is None:
        raise StepFailed("prepare did not record the base backup")
    ctx.pgdata.mkdir(mode=0o700)
    (ctx.pgdata / "pg_wal").mkdir(exist_ok=True)
    started = time.monotonic()
    timeout = BASE_EXTRACT_TIMEOUT.total_seconds()
    for archive, into in [
        ("base.tar.gz", ctx.pgdata),
        ("pg_wal.tar.gz", ctx.pgdata / "pg_wal"),
    ]:
        result = run(["tar", "-xzf", str(ctx.base / archive), "-C", str(into)], timeout)
        check(step, f"tar -xzf {archive} exit", 0, result.returncode)
    ctx.pgdata.chmod(0o700)  # the server refuses a group- or world-readable dir
    ctx.timings["base extraction (s)"] = time.monotonic() - started
    verify = [str(PG_BIN / "pg_verifybackup"), "-m", str(ctx.base / "backup_manifest")]
    result = run([*verify, str(ctx.pgdata)], VERIFYBACKUP_TIMEOUT.total_seconds())
    check(step, "pg_verifybackup exit", 0, result.returncode)
    step.seen.append(result.stdout.strip())


def _in_recovery(ctx: DrillContext) -> bool | None:
    try:
        with psycopg.connect(scratch_url(ctx, "postgres"), connect_timeout=2) as conn:
            row = conn.execute("SELECT pg_is_in_recovery()").fetchone()
    except psycopg.OperationalError:
        return None  # not accepting connections yet: keep waiting
    return None if row is None else bool(row[0])


def step_restore_database(ctx: DrillContext, step: Step) -> None:
    _extract(ctx, step)
    empty_auto_conf(ctx.pgdata)
    step.seen.append("postgresql.auto.conf emptied; no archive setting left")
    write_scratch_conf(ctx.pgdata, ctx.sockdir, ctx.prod_settings)
    ctx.timings["recovery (s)"] = start_scratch(
        ctx.pgdata, ctx.server_log, run, lambda: _in_recovery(ctx)
    )


# --- Compare with production ----------------------------------------------------


def _row_counts(conn: psycopg.Connection[Any]) -> dict[str, int]:
    tables = conn.execute(
        "SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY 1"
    ).fetchall()
    counts = {}
    for (table,) in tables:
        query = sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(table))
        row = conn.execute(query).fetchone()
        counts[str(table)] = int(row[0]) if row else -1
    return counts


def step_compare_production(ctx: DrillContext, step: Step) -> None:
    if ctx.prod is None:
        raise StepFailed("no production connection (production was not read)")
    started = time.monotonic()
    with connect_scratch(ctx) as restored:
        check(step, "row counts", _row_counts(ctx.prod), _row_counts(restored))
        diffs = diff_databases(ctx.prod, restored)
        check(step, "row-table fingerprint differences", [], diffs[:SHOWN_FAILURES])
        for table in BOOKKEEPING_TABLES:
            check(
                step,
                f"{table} md5",
                table_md5(ctx.prod, table),
                table_md5(restored, table),
            )
    ctx.timings["compare with production (s)"] = time.monotonic() - started
    ctx.prod.close()
    ctx.prod = None
