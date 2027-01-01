"""``mt data health`` — one read-only answer to "does anything need a human?"

Slice 919. Every check judges a measured value against a named threshold in
``constants.py`` and reports one line; any failing check makes the command
exit non-zero, so under the ``mt-health.timer`` unit a breach is a *failed
unit* — visible in ``mt-run status`` and ``systemctl --failed`` — instead of a
number somebody has to remember to read. The checks are the ones an operator
was doing by hand on 2026-08-31, each of which had a silent failure behind it:

- raw data freshness (newest ``minute_ohlcv`` / ``daily_ohlcv`` bar) — the
  minute freeze of issue #19 was invisible to ``data status`` health;
- continuous-aggregate freshness (slice 168's verdicts) — the 24-day 5m/15m
  freeze of issue #20 sat behind policies reporting Success;
- Kalshi phase recency — a stalled pass shows here within three hours;
- minute session mass (slice 921) — how much data the last completed session
  actually holds. Age could not see the 2026-09-07 collapse: every session had
  bars, one per symbol at the session open, so freshness passed while the
  universe collected ~45k bars/day against ~2.0M/day. This replaced the EODHD
  quota-headroom floor, which had to go because normal operation is designed
  to consume the whole daily allowance — no floor is right, and what mattered
  about a starved night was this consequence;
- minute volume vs daily (slice 178) — whether the bars that session holds add
  up to its daily volume. Four extra copies of the closing auction per day, and
  later about 40% of volume missing, went unseen for months because every other
  check counts bars;
- minute session loads (slice 180) — how far the history's minutes are rebuilt from
  Alpaca's trades, and whether published sessions reach the rollups.

The measurement functions are pure (values in, verdict out) so the rules are
unit-tested without a database; ``gather`` is the only I/O.
"""

from __future__ import annotations

from collections.abc import Callable
from contextlib import nullcontext
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from typing import Any

import psycopg
import typer
from psycopg import sql

from manta_trading.cli.commands._pass_run import pass_run_recorder
from manta_trading.cli.output import print_error, print_result
from manta_trading.cli.commands.minute_session_mass import (
    check_minute_session_mass,
    fetch_candidate_sessions,
    fetch_session_mass,
    select_judged_session,
)
from manta_trading.constants import (
    DAILY_OHLCV_TABLE,
    HEALTH_DAILY_RAW_STALE_AFTER,
    HEALTH_KALSHI_PHASE_STALE_AFTER,
    HEALTH_MINUTE_RAW_STALE_AFTER,
    MINUTE_OHLCV_TABLE,
    OHLCV_CAGG_VIEWS,
)
from manta_trading.data.acquisition.pass_runs import PassKind, PassRunOutcome
from manta_trading.data.kalshi.constants import DB_CONNECT_TIMEOUT_SECONDS
from manta_trading.data.kalshi.status import read_candle_status, read_catalog_status
from manta_trading.data.kalshi.trade_status import read_trade_status
from manta_trading.data.maintenance.status_coverage import check_coverage_freshness
from manta_trading.market.maintenance.cagg_freshness import assert_cagg_fresh

#: Exit codes: 0 every check passed; 1 at least one failed; 2 could not run.
EXIT_HEALTHY = 0
EXIT_UNHEALTHY = 1
EXIT_UNAVAILABLE = 2


class CheckSeverity(StrEnum):
    """Whether a check counts toward the verdict (234 TD6)."""

    VERDICT = "verdict"
    """Fails health when it fails."""

    INFORMATIONAL = "informational"
    """Printed, never counted: the tick database's state."""


@dataclass(frozen=True)
class HealthCheck:
    """One verdict: what was checked, whether it passed, and the number."""

    name: str
    ok: bool
    detail: str
    severity: CheckSeverity = CheckSeverity.VERDICT

    @property
    def counted(self) -> bool:
        return self.severity is CheckSeverity.VERDICT


def ago(now: datetime, then: datetime) -> str:
    delta = now - then
    hours = delta.total_seconds() / 3600
    return f"{hours / 24:.1f} d ago" if hours >= 48 else f"{hours:.1f} h ago"


# ---------------------------------------------------------------------------
# Pure rules
# ---------------------------------------------------------------------------


def check_raw_freshness(
    name: str, newest: datetime | None, *, now: datetime, threshold: timedelta
) -> HealthCheck:
    """Newest raw bar must be within ``threshold`` of now."""
    if newest is None:
        return HealthCheck(name, False, "no rows")
    ok = now - newest <= threshold
    return HealthCheck(
        name,
        ok,
        # Format in UTC explicitly: a naive strftime prints the process's
        # local time under a "UTC" suffix, which is a wrong label, not a
        # cosmetic one.
        f"newest bar {newest.astimezone(UTC):%Y-%m-%d %H:%M} UTC "
        f"({ago(now, newest)}); "
        f"limit {threshold.days} d",
    )


def check_cagg(view_name: str, is_fresh: bool, detail: str) -> HealthCheck:
    """A slice-168 freshness verdict, one per cagg."""
    return HealthCheck(f"cagg {view_name}", is_fresh, detail)


def check_phase_recency(
    name: str, last_at: datetime | None, *, now: datetime, threshold: timedelta
) -> HealthCheck:
    """A Kalshi phase must have completed within ``threshold``."""
    if last_at is None:
        return HealthCheck(name, False, "never completed")
    ok = now - last_at <= threshold
    hours = threshold.total_seconds() / 3600
    return HealthCheck(
        name, ok, f"last completed {ago(now, last_at)}; limit {hours:.0f} h"
    )


# ---------------------------------------------------------------------------
# I/O
# ---------------------------------------------------------------------------


def _newest(conn: psycopg.Connection[Any], table: str) -> datetime | None:
    query = sql.SQL("SELECT max(time) FROM {}").format(sql.Identifier(table))
    row = conn.execute(query).fetchone()
    return row[0] if row else None


def gather(
    conn: psycopg.Connection[Any],
    settings: Any,
    *,
    now: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> list[HealthCheck]:
    """Run every check against live sources. The only function here with I/O."""
    at = now()
    checks: list[HealthCheck] = [
        check_raw_freshness(
            "minute data",
            _newest(conn, MINUTE_OHLCV_TABLE),
            now=at,
            threshold=HEALTH_MINUTE_RAW_STALE_AFTER,
        ),
        check_raw_freshness(
            "daily data",
            _newest(conn, DAILY_OHLCV_TABLE),
            now=at,
            threshold=HEALTH_DAILY_RAW_STALE_AFTER,
        ),
    ]
    for view in OHLCV_CAGG_VIEWS:
        verdict = assert_cagg_fresh(conn, view)
        checks.append(check_cagg(view, verdict.is_fresh, verdict.detail))
    for verdict in check_coverage_freshness(conn).verdicts:
        checks.append(check_cagg(verdict.view_name, verdict.is_fresh, verdict.detail))
    # Slice 175 D5: stranded coverage history and coverage jobs left paused.
    # Lazy import: health_coverage imports HealthCheck from this module.
    from manta_trading.cli.commands.health_coverage import (
        COVERAGE_PARITY_CHECKS,
        check_coverage_parity,
    )

    for family in COVERAGE_PARITY_CHECKS:
        checks.append(check_coverage_parity(conn, family, now=now))

    # Slice 176 D9: the symbol list's age, pending tickers and unrefreshed buckets.
    from manta_trading.cli.commands.health_symbol_list import gather_symbol_list

    checks.append(gather_symbol_list(conn, at))
    from manta_trading.cli.commands.health_daily_sources import (
        gather_indexes,
        gather_stock_bars,
    )

    checks.append(gather_stock_bars(conn, now=at))
    checks.append(gather_indexes(conn, now=at))
    from manta_trading.cli.commands.health_rounds import gather_rounds

    checks.extend(gather_rounds(conn, at))

    # Slice 921 Decision 6: the EODHD quota floor is gone. Normal operation is
    # DESIGNED to consume the whole daily allowance on backfill, so no floor is
    # right — a threshold that fires nightly is noise. What mattered about a
    # starved night was its consequence, and the session-mass check below
    # measures that consequence directly.
    judged = select_judged_session(fetch_candidate_sessions(conn, now=at), now=at)
    mass = fetch_session_mass(conn, judged) if judged is not None else None
    ok, detail = check_minute_session_mass(judged, mass)
    checks.append(HealthCheck("minute session mass", ok, detail))
    from manta_trading.cli.commands.health_minute_volume import gather_minute_volume

    checks.append(gather_minute_volume(conn, judged, now=at))
    from manta_trading.cli.commands.health_minute_loads import gather_minute_loads

    checks.append(gather_minute_loads(conn, now=at))
    from manta_trading.cli.commands.health_accuracy import gather_accuracy

    checks.extend(gather_accuracy(conn, now=at))
    from manta_trading.cli.commands.health_off_tape import gather_off_tape

    checks.extend(gather_off_tape(conn, judged))
    from manta_trading.cli.commands.health_value_parity import gather_value_parity

    checks.extend(gather_value_parity(conn, judged))

    catalog = read_catalog_status(conn)
    rule = settings.collection_rule()
    candles = read_candle_status(conn, rule)
    trades = read_trade_status(conn, rule, settings.kalshi_trades_excluded_categories)
    for name, last_at in (
        ("kalshi catalog", catalog.last_full_sync_at if catalog else None),
        ("kalshi candles", candles.last_phase_at if candles else None),
        ("kalshi trades", trades.last_phase_at if trades else None),
    ):
        checks.append(
            check_phase_recency(
                name, last_at, now=at, threshold=HEALTH_KALSHI_PHASE_STALE_AFTER
            )
        )
    return checks


def verdict_line(checks: list[HealthCheck]) -> str:
    """The one-line verdict: the last line of ``render`` and the recorded detail.

    Extracted so the text an operator reads and the text stored in
    ``pass_runs`` cannot drift apart (slice 922, Decision 2: the health
    verdict lives in the detail, not the outcome).
    """
    counted = [c for c in checks if c.counted]
    failing = sum(1 for c in counted if not c.ok)
    if failing == 0:
        return "healthy"
    return f"UNHEALTHY: {failing} of {len(counted)} checks failing"


def is_healthy(checks: list[HealthCheck]) -> bool:
    """Every counted check passed; informational ones never decide it."""
    return all(c.ok for c in checks if c.counted)


def _status(check: HealthCheck) -> str:
    if check.ok:
        return "OK  "
    return "FAIL" if check.counted else "INFO"


def render_lines(checks: list[HealthCheck]) -> list[str]:
    width = max(len(c.name) for c in checks)
    return [f"{_status(c)} {c.name:<{width}}  {c.detail}" for c in checks]


def render(checks: list[HealthCheck]) -> str:
    return "\n".join([*render_lines(checks), verdict_line(checks)])


def data_health(
    ctx: typer.Context,
    json_output: bool = typer.Option(False, "--json", help="Emit JSON."),
    record: bool = typer.Option(False, "--record", help="Record the verdict."),
) -> None:
    """Check data freshness, cagg lag, minute session mass, Kalshi phase recency,
    the tick database and retention, and each backup root's flags and checker.

    Exit 0 when every check passes, 1 when any fails, 2 when the checks could
    not run (no database URL, unreachable database or provider).
    """
    settings = ctx.obj["settings"]
    # No EODHD key is needed any more: with the quota check gone (slice 921
    # Decision 6) every remaining check reads the database.
    if not settings.timescale_db_url:
        print_error(
            "MT_TIMESCALE_DB_URL must be configured.",
            json_mode=json_output,
        )
        raise typer.Exit(EXIT_UNAVAILABLE)

    # Slice 922: the health run records itself so `mt data overview` can show
    # the verdict and when it was reached. Decision 2 puts the verdict in the
    # detail, not the outcome: a run that answered "UNHEALTHY" did its job.
    # Slice 234 TD6 / 924 D6: the tick and backup rows are read first, off the
    # primary, so they print even when it is down.
    from manta_trading.cli.commands.health_backup import gather_before_connect

    early_checks = gather_before_connect(settings, now=datetime.now(UTC))
    # #55: only mt-health.service passes --record — the overview shows the last
    # recorded verdict, and a dev-checkout run judges with the dev .env.
    with pass_run_recorder(settings) if record else nullcontext() as recorder:
        run_id = recorder.open(PassKind.HEALTH) if recorder is not None else None
        try:
            with psycopg.connect(
                str(settings.timescale_db_url),
                connect_timeout=DB_CONNECT_TIMEOUT_SECONDS,
            ) as conn:
                checks = [*gather(conn, settings), *early_checks]
        except psycopg.Error as exc:
            # Any database error means the run could not judge: exit 2 rather
            # than a traceback. QueryCanceled is the session-mass statement
            # timeout: a mass we did not measure must not read as a FAIL.
            if recorder is not None:
                recorder.close(
                    run_id,
                    outcome=PassRunOutcome.FAILED,
                    exit_code=EXIT_UNAVAILABLE,
                    detail=str(exc),
                )
            if not json_output:
                print_result("\n".join(render_lines(early_checks)), json_mode=False)
            print_error(f"health check could not run: {exc}", json_mode=json_output)
            raise typer.Exit(EXIT_UNAVAILABLE) from exc

        healthy = is_healthy(checks)
        exit_code = EXIT_HEALTHY if healthy else EXIT_UNHEALTHY
        if recorder is not None:
            recorder.close(
                run_id,
                outcome=PassRunOutcome.COMPLETE,
                exit_code=exit_code,
                detail=verdict_line(checks),
            )

    if json_output:
        print_result(
            {"healthy": healthy, "checks": [asdict(c) for c in checks]}, json_mode=True
        )
    else:
        print_result(render(checks), json_mode=False)
    raise typer.Exit(exit_code)
