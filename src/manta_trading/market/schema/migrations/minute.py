"""Schema migration definitions for the minute (TimescaleDB) database track.

Each entry is a dict with ``id``, ``description``, and ``sql`` keys.
SQL is idempotent (IF NOT EXISTS, ON CONFLICT DO NOTHING, DO $$ guards).
"""

from __future__ import annotations

import os
from datetime import date, timedelta
from typing import Any

from manta_trading.constants import (
    COVERAGE_BUCKET_INTERVAL,
    DAILY_COVERAGE_REFRESH_END_OFFSET,
    DAILY_COVERAGE_REFRESH_SCHEDULE_INTERVAL,
    DAILY_COVERAGE_REFRESH_START_OFFSET,
    DAILY_COVERAGE_VIEW,
    DAILY_HISTORY_MONTHS,
    DAILY_MONTHLY_REFRESH_START_OFFSET,
    DAILY_OHLCV_CHUNK_INTERVAL,
    DAILY_OHLCV_TABLE,
    DAILY_QUARTERLY_REFRESH_START_OFFSET,
    DAILY_REFRESH_TRAILING_SESSIONS,
    DAILY_ROLLUP_HISTORY_SCHEDULE_INTERVAL,
    DAILY_WEEKLY_REFRESH_START_OFFSET,
    GRANULARITY_SOURCE,
    LATE_BAR_GRACE_PERIOD,
    MINUTE_CAGG_CHUNK_INTERVAL,
    MINUTE_CAGG_COMPRESS_AFTER,
    MINUTE_CAGG_GRANULARITIES,
    MINUTE_CAGG_REFRESH_SCHEDULE_INTERVAL,
    MINUTE_CAGG_REFRESH_START_OFFSET,
    MINUTE_COVERAGE_REFRESH_END_OFFSET,
    MINUTE_COVERAGE_REFRESH_SCHEDULE_INTERVAL,
    MINUTE_COVERAGE_REFRESH_START_OFFSET,
    MINUTE_COVERAGE_VIEW,
    MINUTE_OHLCV_CHUNK_INTERVAL,
    TRADING_SESSIONS_EXTENSION_YEARS,
    Granularity,
)
from manta_trading.data.acquisition.pass_runs import PassKind, PassRunOutcome
from manta_trading.data.acquisition.state import LastAttemptOutcome
from manta_trading.data.historical_minute.provider import MinuteProviderName
from manta_trading.data.quality.fetch_status import (
    OPEN_FETCH_STATUSES,
    FetchStatus,
)
from manta_trading.data.universe.eodhd_classification import EodhdType
from manta_trading.market.schema.daily_sources_sql import daily_sources_sql
from manta_trading.market.schema.eligible_rollups_sql import (
    NEXT_ROLLUP_VIEWS,
    eligible_rollups_next_statements,
    minute_coverage_sql,
)
from manta_trading.market.schema.eligible_rollups_sql import (
    interval_seconds_sql as _interval_seconds_sql,
)
from manta_trading.market.schema.eligible_swap_sql import (
    swap_drop_statements,
    swap_rename_statements,
)
from manta_trading.market.schema.index_sources_sql import INDEX_SOURCES_SQL
from manta_trading.market.schema.migrations.index_symbols import INDEX_SYMBOLS_SQL
from manta_trading.market.schema.migrations.kalshi import APP_ROLE
from manta_trading.market.schema.minute_rollup_refresh_sql import (
    minute_rollup_refresh_sql,
)
from manta_trading.market.schema.minute_session_loads_sql import (
    minute_session_loads_sql,
)
from manta_trading.market.schema.rename_symbol_rollups_sql import (
    rename_symbol_in_rollups_sql,
)
from manta_trading.market.schema.seed_calendar import (
    NASDAQ_CALENDAR,
    NYSE_CALENDAR,
    generate_calendar_insert_sql,
    generate_holidays,
    generate_holidays_insert_sql,
)
from manta_trading.market.schema.session_accuracy_sql import session_accuracy_sql


def _minute_chunk_interval_sql() -> str:
    """Render MINUTE_OHLCV_CHUNK_INTERVAL as a SQL INTERVAL literal.

    Seconds-based so any timedelta renders exactly; keeps migrations 001c and
    043 derived from the one constant (slice 166)."""
    return f"INTERVAL '{int(MINUTE_OHLCV_CHUNK_INTERVAL.total_seconds())} seconds'"


def _daily_chunk_interval_sql() -> str:
    """Render DAILY_OHLCV_CHUNK_INTERVAL as a SQL INTERVAL literal.

    Keeps the create-hypertable migration (023) and migration 050 derived from
    the one constant (slice 170), so a cold start and a migrated database land
    on the same interval."""
    return f"INTERVAL '{int(DAILY_OHLCV_CHUNK_INTERVAL.total_seconds())} seconds'"


# The four minute-cagg view names migrations 044/045 target — resolved from the
# canonical constants so the views cannot drift from the granularity→source
# mapping (slice 163).
_MINUTE_CAGG_VIEWS: tuple[str, ...] = tuple(
    GRANULARITY_SOURCE[g] for g in MINUTE_CAGG_GRANULARITIES
)


def _minute_cagg_views_sql_array() -> str:
    """Render the four minute-cagg view names as a SQL text[] array literal.

    Used by migrations 044/045 to iterate the caggs inside a DO-block that
    resolves each mat hypertable by *view name* from the catalog (never by
    ``mat_N`` literal, which is assignment-order-dependent)."""
    quoted = ", ".join(f"'{v}'" for v in _MINUTE_CAGG_VIEWS)
    return f"ARRAY[{quoted}]"


#: Every minute cagg refresh policy's start_offset, rendered once (035, 053).
_MINUTE_REFRESH_START_SQL = _interval_seconds_sql(MINUTE_CAGG_REFRESH_START_OFFSET)
#: daily_monthly_ohlcv refresh start_offset, rendered once (035, 054).
_DAILY_MONTHLY_REFRESH_START_SQL = _interval_seconds_sql(DAILY_MONTHLY_REFRESH_START_OFFSET)
#: daily_quarterly_ohlcv refresh start_offset, rendered once (035, 075).
_DAILY_QUARTERLY_REFRESH_START_SQL = _interval_seconds_sql(
    DAILY_QUARTERLY_REFRESH_START_OFFSET
)


#: Converge every minute cagg refresh policy's start_offset to the constant
#: (053, 061). Guarded: alters only a policy whose start_offset differs, so it
#: is safe to re-run.
_MINUTE_REFRESH_OFFSETS_SQL = f"""
            DO $$
            DECLARE
                v_view  text;
                v_end   interval;
                v_sched interval;
                cur_start interval;
            BEGIN
                FOR v_view, v_end, v_sched IN
                    SELECT * FROM (VALUES
                        ('minute_5min_ohlcv',
                            INTERVAL '5 minutes', INTERVAL '5 minutes'),
                        ('minute_15min_ohlcv',
                            INTERVAL '15 minutes', INTERVAL '15 minutes'),
                        ('minute_hourly_ohlcv',
                            INTERVAL '1 hour', INTERVAL '1 hour'),
                        ('minute_4hour_ohlcv',
                            INTERVAL '4 hours', INTERVAL '1 hour')
                    ) AS t(view_name, end_off, sched)
                LOOP
                    SELECT (config->>'start_offset')::interval INTO cur_start
                    FROM timescaledb_information.jobs
                    WHERE hypertable_name = v_view
                      AND proc_name = 'policy_refresh_continuous_aggregate';

                    IF cur_start IS NOT NULL
                       AND cur_start <> {_MINUTE_REFRESH_START_SQL} THEN
                        PERFORM remove_continuous_aggregate_policy(v_view);
                        PERFORM add_continuous_aggregate_policy(v_view,
                            start_offset      => {_MINUTE_REFRESH_START_SQL},
                            end_offset        => v_end,
                            schedule_interval => v_sched);
                    END IF;
                END LOOP;
            END $$;
"""


_MINUTE_COMPRESS_AFTER_INTERVAL_SQL = _interval_seconds_sql(MINUTE_CAGG_COMPRESS_AFTER)

#: Converge every minute cagg columnstore policy's compress_after to
#: MINUTE_CAGG_COMPRESS_AFTER (061). alter_job rewrites the policy's config in
#: place, so no remove/add window where a cagg has no policy. Guarded like the
#: refresh block: a policy already at the constant is left alone.
_MINUTE_COMPRESS_AFTER_SQL = f"""
            DO $$
            DECLARE
                v_view    text;
                v_job     integer;
                v_config  jsonb;
            BEGIN
                FOREACH v_view IN ARRAY {_minute_cagg_views_sql_array()}
                LOOP
                    SELECT job_id, config INTO v_job, v_config
                    FROM timescaledb_information.jobs
                    WHERE hypertable_name = v_view
                      AND proc_name = 'policy_compression';

                    IF v_job IS NOT NULL
                       AND (v_config->>'compress_after')::interval
                           <> {_MINUTE_COMPRESS_AFTER_INTERVAL_SQL} THEN
                        PERFORM alter_job(v_job, config => jsonb_set(
                            v_config, '{{compress_after}}',
                            to_jsonb(({_MINUTE_COMPRESS_AFTER_INTERVAL_SQL})::text)));
                    END IF;
                END LOOP;
            END $$;
"""


def _eodhd_type_check_sql() -> str:
    """Render the IN (...) clause for instruments.eodhd_type CHECK constraint
    from EodhdType enum, so the migration and the enum cannot drift."""
    quoted = ", ".join(f"'{t.value}'" for t in sorted(EodhdType, key=lambda e: e.value))
    return f"eodhd_type IN ({quoted})"


# Historic CoverageGapStatus values — inlined here after coverage/ package was
# deleted in slice 142. Migration 012 SQL is frozen history; these values must
# not change. Do not import from manta_trading.data.coverage (package gone).
_COVERAGE_GAP_STATUS_UNKNOWN = "unknown"
_COVERAGE_GAP_STATUS_PROVIDER_CONFIRMED_UNFILLABLE = "provider_confirmed_unfillable"
_COVERAGE_GAP_STATUS_RETRY_PENDING = "retry_pending"
_COVERAGE_GAP_STATUS_RESOLVED = "resolved"
# Sorted alphabetically to match the original _coverage_status_check_sql output.
_COVERAGE_STATUS_SORTED = sorted([
    _COVERAGE_GAP_STATUS_PROVIDER_CONFIRMED_UNFILLABLE,
    _COVERAGE_GAP_STATUS_RESOLVED,
    _COVERAGE_GAP_STATUS_RETRY_PENDING,
    _COVERAGE_GAP_STATUS_UNKNOWN,
])


def _coverage_status_check_sql() -> str:
    """Render the IN (...) clause for the historic coverage_gaps CHECK constraint.

    The coverage/ package was deleted in slice 142. Values are inlined above.
    Migration 012 SQL is frozen history — do not modify these values.
    """
    quoted = ", ".join(f"'{v}'" for v in _COVERAGE_STATUS_SORTED)
    return f"resolution_status IN ({quoted})"


def _fetch_status_check_sql() -> str:
    """Render the IN (...) clause for data_gaps.fetch_status CHECK from FetchStatus enum.

    Values are sorted alphabetically for deterministic migration text.
    """
    quoted = ", ".join(f"'{v.value}'" for v in sorted(FetchStatus, key=lambda s: s.value))
    return f"fetch_status IN ({quoted})"


def _outcome_check_sql() -> str:
    """Render the IN (...) clause for acquisition_state.last_attempt_outcome CHECK.

    Values are sorted alphabetically for deterministic migration text.
    """
    quoted = ", ".join(f"'{v.value}'" for v in sorted(LastAttemptOutcome, key=lambda s: s.value))
    return f"last_attempt_outcome IN ({quoted})"


def _pass_kind_check_sql() -> str:
    """Render the IN (...) clause for pass_runs.pass CHECK from the PassKind enum.

    Values are sorted alphabetically for deterministic migration text.
    """
    quoted = ", ".join(f"'{v.value}'" for v in sorted(PassKind, key=lambda s: s.value))
    return f"pass IN ({quoted})"


def _pass_run_outcome_check_sql() -> str:
    """Render the IN (...) clause for pass_runs.outcome CHECK from PassRunOutcome.

    Values are sorted alphabetically for deterministic migration text.
    """
    quoted = ", ".join(
        f"'{v.value}'" for v in sorted(PassRunOutcome, key=lambda s: s.value)
    )
    return f"outcome IS NULL OR outcome IN ({quoted})"


def _open_gap_predicate() -> str:
    """Render the ``fetch_status IN (...)`` test for an OPEN gap (slice 922).

    A gap is open while we are still asking about it: ``UNKNOWN`` (never
    attempted) and ``FAILED_RETRYABLE`` (attempted, will be retried).
    ``PROVIDER_HOLE`` is a terminal answer — the provider says there is
    nothing there — and ``RETRY_EXHAUSTED`` is a terminal failure carried by
    ``has_retry_exhausted``. Counting either as a gap made ``gap_count`` a
    number that could never reach zero, so it stopped meaning anything.

    Values render from :class:`FetchStatus`, doubled-quoted for embedding in
    the migration's DO block like the rest of the view text.
    """
    quoted = ", ".join(f"''{status.value}''" for status in OPEN_FETCH_STATUSES)
    return f"fetch_status IN ({quoted})"


def _interval_literal(td: timedelta) -> str:
    """Convert a timedelta to a Postgres interval string.

    Handles the two cases used by this codebase:
    - whole days (no seconds component) → ``'N days'``
    - whole minutes (seconds divisible by 60, <1 day) → ``'N minutes'``
    """
    total_seconds = int(td.total_seconds())
    if td.seconds == 0 and td.microseconds == 0:
        return f"{td.days} days"
    minutes, remainder = divmod(total_seconds, 60)
    if remainder == 0:
        return f"{minutes} minutes"
    raise ValueError(
        f"Cannot convert {td!r} to a Postgres interval literal: "
        "only whole-day and whole-minute timedeltas are supported."
    )


def _composite_lag_literal(td: timedelta) -> str:
    """Render a days+minutes duration for human prose (slice 169 D5).

    Distinct from :func:`_interval_literal`, which renders values that become
    real SQL ``INTERVAL`` literals and therefore must stay in a single unit.
    This one is for the ``COMMENT ON VIEW`` text only, where a coverage lag of
    one bucket plus a schedule interval would otherwise render as
    ``525720 minutes`` — arithmetically right and useless to the operator the
    comment exists for.
    """
    days, seconds = td.days, td.seconds
    minutes = seconds // 60
    if days and minutes:
        return f"{days} days {minutes} minutes"
    if days:
        return f"{days} days"
    return f"{minutes} minutes"


_SEED_START_YEAR = 2020
_SEED_END_YEAR = 2026


def _build_seed_sql(calendar: dict, calendar_id: str) -> str:
    """Build combined INSERT SQL for a calendar and its holidays."""
    cal_sql = generate_calendar_insert_sql(calendar)
    holidays = generate_holidays(calendar_id, _SEED_START_YEAR, _SEED_END_YEAR)
    hol_sql = generate_holidays_insert_sql(holidays)
    return f"{cal_sql}\n{hol_sql}"


def _holidays_seeded_through_sql() -> str:
    """SQL for migration 057: record how far each calendar's holidays reach.

    NYSE and NASDAQ were seeded by 007/008 through ``_SEED_END_YEAR``; the
    bound is rendered from that constant so the two cannot drift.

    ``SET NOT NULL`` relies on NYSE and NASDAQ being the only calendars that
    exist before 057. A later calendar-seeding migration must supply the
    column in its own insert (058 does), never add a row ahead of 057.
    """
    seeded_through = date(_SEED_END_YEAR, 12, 31).isoformat()
    calendar_ids = ", ".join(
        f"'{cal['calendar_id']}'" for cal in (NYSE_CALENDAR, NASDAQ_CALENDAR)
    )
    return f"""
        ALTER TABLE trading_calendars
            ADD COLUMN IF NOT EXISTS holidays_seeded_through DATE;
        UPDATE trading_calendars
           SET holidays_seeded_through = DATE '{seeded_through}'
         WHERE calendar_id IN ({calendar_ids})
           AND holidays_seeded_through IS NULL;
        ALTER TABLE trading_calendars
            ALTER COLUMN holidays_seeded_through SET NOT NULL;
    """


def _seed_cme_equity_calendar(conn: Any) -> None:
    """Python callable for migration 058 (slice 221): seed ``CME_EQUITY``.

    Inserts the calendar row (with its holiday bound) and every sourced
    exception, then populates sessions from ``CME_EQUITY_SEED_START`` through
    Dec 31 of ``current_year + TRADING_SESSIONS_EXTENSION_YEARS`` through the
    shared extension routine, which clamps to the holiday bound. NYSE and
    NASDAQ are not touched. Idempotent: inserts are ON CONFLICT DO NOTHING and
    sessions upsert.
    """
    from datetime import datetime

    from manta_trading.data.base.session_extension import extend_calendar_sessions
    from manta_trading.market.schema.seed_cme_calendar import (
        CME_EQUITY_CALENDAR_ID,
        CME_EQUITY_SEED_START,
        cme_equity_calendar_insert,
        cme_equity_holidays_insert,
    )

    calendar_sql, calendar_params = cme_equity_calendar_insert()
    holidays_sql, holiday_rows = cme_equity_holidays_insert()
    with conn.cursor() as cur:
        cur.execute(calendar_sql, calendar_params)
        cur.executemany(holidays_sql, holiday_rows)

    end_year = datetime.now().year + TRADING_SESSIONS_EXTENSION_YEARS
    extend_calendar_sessions(
        conn,
        CME_EQUITY_CALENDAR_ID,
        start=CME_EQUITY_SEED_START,
        end=date(end_year, 12, 31),
    )


def _seed_cme_metals_calendar(conn: Any) -> None:
    """Python callable for migration 059 (slice 232): seed ``CME_METALS``.

    The same three steps as 058, through the seed-taking builders: the
    calendar row (with its holiday bound), every sourced exception, then
    sessions from ``CME_METALS_SEED_START`` through Dec 31 of
    ``current_year + TRADING_SESSIONS_EXTENSION_YEARS``, clamped to the bound
    by the shared extension routine. NYSE, NASDAQ and CME_EQUITY are not
    touched. Idempotent: inserts are ON CONFLICT DO NOTHING and sessions
    upsert.
    """
    from datetime import datetime

    from manta_trading.data.base.session_extension import extend_calendar_sessions
    from manta_trading.market.schema.seed_cme_calendar import (
        cme_calendar_insert,
        cme_holidays_insert,
    )
    from manta_trading.market.schema.seed_cme_metals_calendar import CME_METALS_SEED

    calendar_sql, calendar_params = cme_calendar_insert(CME_METALS_SEED)
    holidays_sql, holiday_rows = cme_holidays_insert(CME_METALS_SEED)
    with conn.cursor() as cur:
        cur.execute(calendar_sql, calendar_params)
        cur.executemany(holidays_sql, holiday_rows)

    end_year = datetime.now().year + TRADING_SESSIONS_EXTENSION_YEARS
    extend_calendar_sessions(
        conn,
        CME_METALS_SEED.calendar_id,
        start=CME_METALS_SEED.seed_start,
        end=date(end_year, 12, 31),
    )


def _apply_cme_calendar_history(conn: Any) -> None:
    """Python callable for migration 066 (slice 301); see its module."""
    from manta_trading.market.schema.migrations.cme_calendar_history import (
        apply_cme_calendar_history,
    )

    apply_cme_calendar_history(conn)


def _apply_nyse_session_bounds(conn: Any) -> None:
    """Python callable for migration 068 (slice 174); see its module."""
    from manta_trading.market.schema.migrations.nyse_session_bounds import (
        apply_nyse_session_bounds,
    )

    apply_nyse_session_bounds(conn)


def _history_horizon_disjunct() -> str:
    """Build the third disjunct of the symbols_x_granularity WHERE clause.

    If DAILY_HISTORY_MONTHS is None (unbounded), returns 'TRUE' so the
    filter degenerates to no upper bound. Otherwise returns an interval
    expression cutting off long-dead delistings.
    """
    if DAILY_HISTORY_MONTHS is None:
        return "TRUE"
    return f"i.delisted_date >= NOW() - INTERVAL '{DAILY_HISTORY_MONTHS} months'"


# Pre-render interval literals from constants at module load time so the
# migration SQL text is deterministic and does not contain Python f-string
# placeholders at runtime.
_LATE_BAR_GRACE_LITERAL = _interval_literal(LATE_BAR_GRACE_PERIOD)
_HISTORY_HORIZON_DISJUNCT = _history_horizon_disjunct()


def _build_data_status_view_sql(
    *,
    include_daily_branch: bool,
    include_trading_sessions_cte: bool = False,
    cagg_backed_bars_summary: bool = False,
    exempt_symbols_never_due: bool = False,
) -> str:
    """Build the data_status view CREATE OR REPLACE statement.

    The ``daily_ohlcv`` hypertable is created in slice 143 (mirroring
    ``minute_ohlcv``). For slice 142 cold-starts that run before slice 143
    has been applied, we install a view variant whose ``bars_summary`` CTE
    omits the daily branch entirely — daily symbols still appear in
    ``data_status`` (via the CROSS JOIN in symbols_x_granularity) with
    ``bars_stored = 0``. Migration 021 picks the variant at apply-time
    by inspecting ``to_regclass('daily_ohlcv')``.

    When ``include_trading_sessions_cte=True`` (migration 028+), the view
    projects ``target_end_ts`` from ``trading_sessions`` via the
    ``exchange_completed_close`` CTE. When False (migrations 021/024),
    ``target_end_ts = NULL`` — the slice-142 stub.

    When ``cagg_backed_bars_summary=True`` (migration 048+, slice 167), the
    ``bars_summary`` CTE reads the coverage continuous aggregates instead of
    aggregating the raw hypertables per symbol. Nothing else about the view
    changes: same CTEs, same joins, same output columns in the same order (D2).
    The minute branch's timestamps become bucket-truncated as a consequence —
    documented on the view itself by migration 048's ``COMMENT ON VIEW`` — while
    the daily branch stays exact, because ``daily_coverage`` reads raw
    ``daily_ohlcv`` rather than a parent cagg.

    When ``exempt_symbols_never_due=True`` (migration 074, slice 180 D10), the
    minute row of an index or a delisted symbol is never ``STALE``: the minute
    pass loads active symbols that are not indexes, so no walk reaches the others.
    """
    if cagg_backed_bars_summary:
        # first_bucket/last_bucket are already per-(symbol, year) extremes, so
        # the outer MIN/MAX collapse them to per-symbol extremes; SUM(bars)
        # rolls the per-year counts up the same way.
        # SUM() over a bigint column yields numeric; cast back to BIGINT so the
        # bars_stored column keeps the exact type COUNT(*) produced. Without
        # this, CREATE OR REPLACE VIEW refuses the change outright ("cannot
        # change data type of view column") -- and the D2 contract would be
        # broken even if it did not.
        minute_coverage_branch = (
            "    SELECT ''minute''::TEXT AS granularity, symbol, "
            "           MIN(first_bucket)  AS first_bar_ts, "
            "           MAX(last_bucket)   AS last_bar_ts, "
            "           SUM(bars)::BIGINT  AS bars_stored "
            f"    FROM {MINUTE_COVERAGE_VIEW} GROUP BY symbol"
        )
        if include_daily_branch:
            bars_summary_cte = (
                "bars_summary AS ("
                "    SELECT ''daily''::TEXT  AS granularity, symbol, "
                "           MIN(first_bucket)  AS first_bar_ts, "
                "           MAX(last_bucket)   AS last_bar_ts, "
                "           SUM(bars)::BIGINT  AS bars_stored "
                f"    FROM {DAILY_COVERAGE_VIEW} GROUP BY symbol "
                "    UNION ALL "
                f"{minute_coverage_branch}"
                ")"
            )
        else:
            bars_summary_cte = f"bars_summary AS ({minute_coverage_branch})"
    elif include_daily_branch:
        bars_summary_cte = (
            "bars_summary AS ("
            "    SELECT ''daily''::TEXT  AS granularity, symbol, "
            "           MIN(time) AS first_bar_ts, MAX(time) AS last_bar_ts, "
            "           COUNT(*) AS bars_stored "
            "    FROM daily_ohlcv GROUP BY symbol "
            "    UNION ALL "
            "    SELECT ''minute''::TEXT AS granularity, symbol, "
            "           MIN(time) AS first_bar_ts, MAX(time) AS last_bar_ts, "
            "           COUNT(*) AS bars_stored "
            "    FROM minute_ohlcv GROUP BY symbol"
            ")"
        )
    else:
        bars_summary_cte = (
            "bars_summary AS ("
            "    SELECT ''minute''::TEXT AS granularity, symbol, "
            "           MIN(time) AS first_bar_ts, MAX(time) AS last_bar_ts, "
            "           COUNT(*) AS bars_stored "
            "    FROM minute_ohlcv GROUP BY symbol"
            ")"
        )

    if include_trading_sessions_cte:
        leading_cte = (
            "WITH exchange_completed_close AS ("
            "    SELECT calendar_id, "
            "           MAX(session_close_utc) AS completed_close_ts "
            "    FROM trading_sessions "
            f"   WHERE session_close_utc + INTERVAL ''{_LATE_BAR_GRACE_LITERAL}'' < NOW() "
            "    GROUP BY calendar_id"
            "), "
        )
        target_end_col = "ec.completed_close_ts AS target_end_ts, "
        calendar_join = (
            "LEFT JOIN exchange_completed_close ec "
            "       ON ec.calendar_id = s.trading_calendar_id;"
        )
    else:
        leading_cte = "WITH "
        target_end_col = "NULL::TIMESTAMPTZ AS target_end_ts, "
        calendar_join = ";"

    if exempt_symbols_never_due:
        never_due_col = (
            ", (g.granularity = ''minute'' AND (i.delisted_at_eodhd "
            f"OR i.eodhd_type = ''{EodhdType.INDEX.value}'')) AS is_never_due "
        )
        stale_test = (
            "NOT s.is_never_due AND (ast.last_attempt_ts IS NULL "
            "                OR ast.last_attempt_ts < wa.anchor)"
        )
    else:
        never_due_col = " "
        stale_test = (
            "ast.last_attempt_ts IS NULL "
            "                OR ast.last_attempt_ts < wa.anchor"
        )

    return (
        "CREATE OR REPLACE VIEW data_status AS "
        f"{leading_cte}"
        "symbols_x_granularity AS ("
        "    SELECT i.symbol, i.trading_calendar_id, "
        "           i.first_listing_date, i.first_data_date, g.granularity"
        f"{never_due_col}"
        "    FROM instruments i "
        "    CROSS JOIN (VALUES (''daily''), (''minute'')) AS g(granularity) "
        "    WHERE i.delisted_at_eodhd = FALSE "
        "       OR i.delisted_date IS NULL "
        f"       OR {_HISTORY_HORIZON_DISJUNCT}"
        "), "
        f"{bars_summary_cte}, "
        "gap_counts AS ("
        "    SELECT symbol, granularity, "
        f"           COUNT(*) FILTER (WHERE {_open_gap_predicate()}) AS gap_count, "
        f"           BOOL_OR(fetch_status = ''{FetchStatus.RETRY_EXHAUSTED.value}'') "
        "               AS has_retry_exhausted "
        "    FROM data_gaps GROUP BY symbol, granularity"
        "), "
        "walk_anchor AS ("
        "    SELECT pass, MAX(walk_anchor_at) AS anchor FROM pass_runs "
        "    WHERE walk_anchor_at IS NOT NULL AND ended_at IS NOT NULL "
        "    GROUP BY pass"
        ") "
        "SELECT s.symbol, s.granularity, s.trading_calendar_id, "
        "       bs.first_bar_ts, bs.last_bar_ts, "
        "       COALESCE(bs.bars_stored, 0) AS bars_stored, "
        f"       {target_end_col}"
        "       COALESCE(s.first_listing_date, s.first_data_date) AS effective_start, "
        "       COALESCE(gc.gap_count, 0) AS gap_count, "
        "       COALESCE(gc.has_retry_exhausted, FALSE) AS has_retry_exhausted, "
        "       ast.last_attempt_ts, ast.last_attempt_outcome, "
        "       CASE "
        "           WHEN COALESCE(gc.has_retry_exhausted, FALSE) THEN ''FAILED'' "
        f"           WHEN {stale_test} THEN ''STALE'' "
        "           WHEN COALESCE(gc.gap_count, 0) > 0 THEN ''GAPS'' "
        "           ELSE ''OK'' "
        "       END AS health "
        "FROM symbols_x_granularity s "
        "LEFT JOIN bars_summary bs "
        "       ON bs.symbol = s.symbol AND bs.granularity = s.granularity "
        "LEFT JOIN gap_counts gc "
        "       ON gc.symbol = s.symbol AND gc.granularity = s.granularity "
        "LEFT JOIN acquisition_state ast "
        "       ON ast.symbol = s.symbol AND ast.granularity = s.granularity "
        "LEFT JOIN walk_anchor wa ON wa.pass = s.granularity "
        f"{calendar_join}"
    )


# Slice 142/143 stub: target_end_ts = NULL (no trading_sessions table yet)
_DATA_STATUS_VIEW_WITH_DAILY = _build_data_status_view_sql(include_daily_branch=True)
_DATA_STATUS_VIEW_WITHOUT_DAILY = _build_data_status_view_sql(include_daily_branch=False)

# Slice 144 rewrite: target_end_ts from exchange_completed_close CTE
_DATA_STATUS_VIEW_WITH_DAILY_TS = _build_data_status_view_sql(
    include_daily_branch=True, include_trading_sessions_cte=True
)
_DATA_STATUS_VIEW_WITHOUT_DAILY_TS = _build_data_status_view_sql(
    include_daily_branch=False, include_trading_sessions_cte=True
)

def _data_status_doc_comment() -> str:
    """Render the ``COMMENT ON VIEW data_status`` text for migration 048.

    Built from the coverage constants rather than literals, so the documented
    bounds cannot drift from the policies actually installed by 047. Criterion 4
    is verified by reading this back via ``obj_description``.

    Single-quoted for embedding in the migration's DO block, hence the doubled
    quotes throughout — same escaping convention as the view builder.

    **The CAGG LAG formula carries a bucket-width term (slice 169 D5).** Before
    169 this rendered the schedule intervals alone — "2 hours total" — which was
    wrong from slice 167 onward, independent of any width change: a refresh
    policy's window is truncated to whole buckets, so the *open* bucket is never
    re-materialized while it is open. The schedule interval bounds only how
    promptly *closed* buckets are rewritten. The real bound an operator running
    ``\\d+ data_status`` needs is therefore

        coverage lag  =  COVERAGE_BUCKET_INTERVAL + refresh schedule interval(s)

    Rendering the old formula promised hours against a production reality of
    months (both coverage caggs sat at 2025-12-26 on 2026-08-11 while raw ran to
    2026-08-07). This is the artifact 140-arch points operators at, so it is
    precisely the one that must not lie.
    """
    bucket_lag = _interval_literal(COVERAGE_BUCKET_INTERVAL)
    minute_lag = _composite_lag_literal(
        COVERAGE_BUCKET_INTERVAL
        + MINUTE_CAGG_REFRESH_SCHEDULE_INTERVAL
        + MINUTE_COVERAGE_REFRESH_SCHEDULE_INTERVAL
    )
    daily_lag = _composite_lag_literal(
        COVERAGE_BUCKET_INTERVAL + DAILY_COVERAGE_REFRESH_SCHEDULE_INTERVAL
    )
    return (
        "data_status: per-symbol acquisition health. "
        "bars_summary (first_bar_ts, last_bar_ts, bars_stored) derives from the "
        f"{MINUTE_COVERAGE_VIEW} and {DAILY_COVERAGE_VIEW} continuous "
        "aggregates as of slice 167, not from a per-symbol scan of the raw "
        "hypertables. Two documented bounds apply. "
        "(1) BUCKET TRUNCATION: minute first_bar_ts/last_bar_ts are truncated "
        "to the 4-hour parent-cagg bucket start, so they may read up to 4 hours "
        "earlier than the true first/last bar; daily timestamps are EXACT, "
        f"because {DAILY_COVERAGE_VIEW} reads raw daily_ohlcv rather than a "
        "parent cagg. bars_stored is exact on both branches. "
        "(2) CAGG LAG: coverage trails raw ingest by at most one coverage "
        f"bucket ({bucket_lag}) PLUS the refresh schedule interval(s). The "
        "bucket term dominates and is structural, not a scheduling delay: a "
        "refresh policy''s window is truncated to whole buckets, so the "
        "CURRENT (open) bucket is never re-materialized while it is open. The "
        "schedule interval bounds only how promptly CLOSED buckets are "
        "rewritten. For "
        f"{MINUTE_COVERAGE_VIEW} that is {bucket_lag} plus "
        f"{_interval_literal(MINUTE_CAGG_REFRESH_SCHEDULE_INTERVAL)} "
        "for the parent 4-hour cagg plus "
        f"{_interval_literal(MINUTE_COVERAGE_REFRESH_SCHEDULE_INTERVAL)} "
        f"for the coverage cagg ({minute_lag} total); for "
        f"{DAILY_COVERAGE_VIEW}, which reads raw and so has one hop, "
        f"{bucket_lag} plus "
        f"{_interval_literal(DAILY_COVERAGE_REFRESH_SCHEDULE_INTERVAL)} "
        f"({daily_lag} total). "
        "Refresh policies use start_offset "
        f"{_interval_literal(MINUTE_COVERAGE_REFRESH_START_OFFSET)} / end_offset "
        f"{_interval_literal(MINUTE_COVERAGE_REFRESH_END_OFFSET)} (minute) and "
        f"{_interval_literal(DAILY_COVERAGE_REFRESH_START_OFFSET)} / "
        f"{_interval_literal(DAILY_COVERAGE_REFRESH_END_OFFSET)} (daily). "
        "FRESHNESS IS NOT ASSERTED IN SQL: readers must go through "
        "data.maintenance.status_coverage, which calls assert_cagg_fresh on "
        "both coverage caggs and reports staleness to the operator. Querying "
        "this view directly bypasses that guard. "
        "STALE MEANS NOT ATTEMPTED IN THE LAST RECORDED WALK (slice 922): a "
        "symbol is STALE when last_attempt_ts is NULL, or older than the "
        "newest walk_anchor_at among ENDED pass_runs rows of its granularity. "
        "The anchor is written when a pass OPENS, so a pass that aborted "
        "part-way still moves it and leaves the symbols it never reached "
        "STALE — which is the intent: they were not attempted. When no "
        "anchored run has ever ended for a granularity the anchor is NULL and "
        "only never-attempted symbols read STALE, because nothing is known "
        "about when a walk last happened. "
        "A minute pass writes an anchor only when a session is due (slice 180), "
        "and the minute row of an index or a delisted symbol is never STALE, "
        "because the minute pass never asks for one. "
        "This replaced two fixed intervals "
        "(a 1-day minute threshold and a 2-day daily one), which called every "
        "minute symbol STALE six days a week once the pass moved to a weekly "
        "collecting cadence. "
        "GAP_COUNT MEANS OPEN GAPS (slice 922): rows whose fetch_status is "
        f"{FetchStatus.UNKNOWN.value} or {FetchStatus.FAILED_RETRYABLE.value} "
        "— the ones still being asked about. "
        f"{FetchStatus.PROVIDER_HOLE.value} is a terminal answer from the "
        f"provider and {FetchStatus.RETRY_EXHAUSTED.value} a terminal failure "
        "(carried by has_retry_exhausted); counting either made gap_count a "
        "number that could never reach zero."
    )


# Slice 167 rewrite: bars_summary reads the coverage caggs (migration 048)
_DATA_STATUS_VIEW_WITH_DAILY_COVERAGE = _build_data_status_view_sql(
    include_daily_branch=True,
    include_trading_sessions_cte=True,
    cagg_backed_bars_summary=True,
)
_DATA_STATUS_VIEW_WITHOUT_DAILY_COVERAGE = _build_data_status_view_sql(
    include_daily_branch=False,
    include_trading_sessions_cte=True,
    cagg_backed_bars_summary=True,
)

# Slice 180 rewrite: symbols the minute pass never asks for are not STALE (074)
_DATA_STATUS_VIEW_WITH_DAILY_NEVER_DUE = _build_data_status_view_sql(
    include_daily_branch=True,
    include_trading_sessions_cte=True,
    cagg_backed_bars_summary=True,
    exempt_symbols_never_due=True,
)
_DATA_STATUS_VIEW_WITHOUT_DAILY_NEVER_DUE = _build_data_status_view_sql(
    include_daily_branch=False,
    include_trading_sessions_cte=True,
    cagg_backed_bars_summary=True,
    exempt_symbols_never_due=True,
)


def _run_trading_sessions_population(conn: Any) -> None:
    """Python callable for migration 026.

    For each calendar in trading_calendars, fetch all holidays from
    trading_holidays and call populate_trading_sessions over
    [earliest_seeded_year, current_year + TRADING_SESSIONS_EXTENSION_YEARS].
    Upserts results via ON CONFLICT DO UPDATE.
    """
    from datetime import datetime

    from psycopg.rows import dict_row

    from manta_trading.data.base.session_population import populate_trading_sessions

    current_year = datetime.now().year
    end_year = current_year + TRADING_SESSIONS_EXTENSION_YEARS

    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            "SELECT calendar_id, timezone, market_open, market_close "
            "FROM trading_calendars"
        )
        calendars = cur.fetchall()

    for cal_row in calendars:
        calendar_id: str = cal_row["calendar_id"]

        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "SELECT holiday_date, market_status, early_close_time, late_open_time "
                "FROM trading_holidays WHERE calendar_id = %s",
                (calendar_id,),
            )
            holidays = cur.fetchall()

        # Determine earliest seeded year from trading_holidays, fall back to current.
        if holidays:
            start_year: int = min(
                h["holiday_date"].year for h in holidays
            )
        else:
            start_year = current_year

        calendars_row: dict[str, Any] = {
            "timezone": cal_row["timezone"],
            "market_open": cal_row["market_open"],
            "market_close": cal_row["market_close"],
        }
        holidays_rows: list[dict[str, Any]] = [
            {
                "holiday_date": h["holiday_date"],
                "market_status": h["market_status"],
                "early_close_time": h["early_close_time"],
                "late_open_time": h["late_open_time"],
            }
            for h in holidays
        ]

        rows = populate_trading_sessions(
            calendar_id,
            date(start_year, 1, 1),
            date(end_year, 12, 31),
            calendars_row,
            holidays_rows,
        )

        if not rows:
            continue

        with conn.cursor() as cur:
            cur.executemany(
                """
                INSERT INTO trading_sessions
                    (calendar_id, session_date, session_open_utc, session_close_utc)
                VALUES (%(calendar_id)s, %(session_date)s,
                        %(session_open_utc)s, %(session_close_utc)s)
                ON CONFLICT (calendar_id, session_date) DO UPDATE
                    SET session_open_utc  = EXCLUDED.session_open_utc,
                        session_close_utc = EXCLUDED.session_close_utc
                """,
                rows,
            )


def _copy_splits_dividends_from_marketdb(conn: Any) -> None:
    """Python callable for migration 036.

    Copies splits and dividends rows from MarketDB into TimescaleDB.
    Skips silently if MT_MARKET_DB_URL is unset or MarketDB is unreachable
    (data may already be migrated or MarketDB may already be gone).
    Uses ON CONFLICT DO NOTHING so re-running is safe.
    """
    import psycopg  # local import — only needed at migration time

    from manta_trading.logging import get_logger

    _log = get_logger(__name__)

    market_db_url = os.environ.get("MT_MARKET_DB_URL", "")
    if not market_db_url:
        _log.warning(
            "migration 036: MT_MARKET_DB_URL not set — skipping splits/dividends copy"
        )
        return

    try:
        with psycopg.connect(market_db_url) as src:
            with src.cursor() as cur:
                cur.execute("SELECT symbol, ex_date, ratio_to, ratio_from, source, fetched_at FROM splits")
                splits_rows = cur.fetchall()
                cur.execute("SELECT symbol, ex_date, amount, currency, source, fetched_at FROM dividends")
                dividends_rows = cur.fetchall()
    except Exception:
        _log.warning(
            "migration 036: could not connect to MarketDB — skipping splits/dividends copy",
            exc_info=True,
        )
        return

    # psycopg3 exposes executemany() on Cursor only, not Connection
    # (psycopg2 did both). Use an explicit cursor.
    with conn.cursor() as cur:
        if splits_rows:
            cur.executemany(
                "INSERT INTO splits (symbol, ex_date, ratio_to, ratio_from, source, fetched_at) "
                "VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT DO NOTHING",
                splits_rows,
            )
        if dividends_rows:
            cur.executemany(
                "INSERT INTO dividends (symbol, ex_date, amount, currency, source, fetched_at) "
                "VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT DO NOTHING",
                dividends_rows,
            )
    _log.info(
        "migration 036: copied %d splits, %d dividends from MarketDB",
        len(splits_rows),
        len(dividends_rows),
    )


def _setup_and_backfill_compression(conn: Any) -> None:
    """Configure columnar compression on OHLCV hypertables and compress existing chunks.

    Requires autocommit connection (TimescaleDB policy management restriction).
    Three steps: enable compression settings, install 7-day policies, backfill
    all eligible existing chunks.
    """
    from manta_trading.logging import get_logger

    _log = get_logger(__name__)

    # Step 1: enable compression settings on both tables
    for table in ("minute_ohlcv", "daily_ohlcv"):
        conn.execute(
            f"ALTER TABLE {table} SET ("  # noqa: S608 — table is a literal, not user input
            "timescaledb.compress, "
            "timescaledb.compress_segmentby = 'symbol', "
            "timescaledb.compress_orderby = 'time DESC'"
            ")"
        )
        _log.info("compression enabled on %s", table)

    # Step 2: install compression policies (idempotent — check before add)
    with conn.cursor() as cur:
        for table in ("minute_ohlcv", "daily_ohlcv"):
            cur.execute(
                "SELECT 1 FROM timescaledb_information.jobs "
                "WHERE hypertable_name = %s "
                "  AND proc_name = 'policy_compression'",
                (table,),
            )
            if not cur.fetchone():
                conn.execute(
                    "SELECT add_compression_policy(%s, INTERVAL '7 days')",
                    (table,),
                )
                _log.info("compression policy installed on %s", table)
            else:
                _log.info("compression policy already exists on %s", table)

    # Step 3: backfill-compress all existing chunks older than 7 days
    with conn.cursor() as cur:
        cur.execute(
            "SELECT chunk_schema, chunk_name, hypertable_name "
            "FROM timescaledb_information.chunks "
            "WHERE hypertable_name IN ('minute_ohlcv', 'daily_ohlcv') "
            "  AND range_end < NOW() - INTERVAL '7 days' "
            "  AND is_compressed = false "
            "ORDER BY hypertable_name, range_start"
        )
        chunks = cur.fetchall()

    import psycopg.errors  # local import — only needed at migration time

    total = len(chunks)
    _log.info("backfill: %d chunk(s) to compress", total)
    skipped = 0
    for i, (schema, name, table) in enumerate(chunks, 1):
        try:
            conn.execute(
                "SELECT compress_chunk(%s)",
                (f"{schema}.{name}",),
            )
        except psycopg.errors.DuplicateObject:
            # TimescaleDB raises DuplicateObject when a chunk is already compressed.
            # This happens when compression was previously enabled ad-hoc before
            # this migration ran. Safe to skip — the chunk is already in the right state.
            skipped += 1
            continue
        if i % 50 == 0 or i == total:
            _log.info("compressed %d/%d chunks (%s, %d skipped)", i, total, table, skipped)
    if total > 0:
        _log.info("backfill complete: %d compressed, %d skipped (already compressed)", total - skipped, skipped)


def _setup_minute_cagg_columnstore(conn: Any) -> None:
    """Migration 045: columnstore on the four current minute caggs."""
    _setup_cagg_columnstore(conn, _MINUTE_CAGG_VIEWS, "045_minute_cagg_columnstore")


def _setup_cagg_columnstore(conn: Any, views: tuple[str, ...], migration_id: str) -> None:
    """Enable columnstore compression + policy on minute caggs (slice 163; by
    view name since slice 172, so 063 reuses it for the ``_next`` rollups).

    Requires an autocommit connection (TimescaleDB policy management
    restriction). Operates on each cagg by **view name** via the
    continuous-aggregate-native API (``ALTER MATERIALIZED VIEW`` +
    ``add_columnstore_policy``) — never touches ``mat_N`` mat-hypertable
    literals. ``segmentby = symbol``; ``orderby`` defaults to the cagg's
    ``time_bucket`` column (design D3). ``compress_after`` is
    ``MINUTE_CAGG_COMPRESS_AFTER`` (> the refresh policy's 1-day ``start_offset``
    so the policy never compresses inside the actively-refreshed head).

    Unlike migration 042, performs **no backfill-compress** of existing chunks:
    the existing wrong-interval (~1.67-day) cagg chunks are dropped by ``mt data
    caggs repair``, and that sweep compresses each freshly-refreshed 70-day
    chunk itself (compress-behind-frontier). Idempotent: re-enabling columnstore
    and re-adding an existing policy are no-ops.
    """
    from manta_trading.logging import get_logger

    _log = get_logger(__name__)
    # Must be a typed INTERVAL literal: add_columnstore_policy's `after` argument
    # is interpolated directly into the CALL, so a bare "7 days" (what
    # _interval_literal renders, for contexts that write the INTERVAL keyword
    # separately) is a syntax error.
    compress_after = _interval_seconds_sql(MINUTE_CAGG_COMPRESS_AFTER)

    # Confirm every cagg exists before mutating any (fail-fast, not partial).
    with conn.cursor() as cur:
        cur.execute(
            "SELECT view_name FROM timescaledb_information.continuous_aggregates "
            "WHERE view_name = ANY(%s)",
            (list(views),),
        )
        found = {row[0] for row in cur.fetchall()}
    missing = [v for v in views if v not in found]
    if missing:
        raise RuntimeError(
            f"{migration_id}: expected minute caggs not found in "
            f"catalog: {missing} — apply the cagg-creation migrations first"
        )

    for view in views:
        # Step 1: enable columnstore on the cagg, segmented by symbol. ALTER ...
        # SET is idempotent (re-setting the same options is a no-op).
        conn.execute(
            f"ALTER MATERIALIZED VIEW {view} SET ("  # noqa: S608 — view is a fixed catalog name
            "timescaledb.enable_columnstore = true, "
            "timescaledb.segmentby = 'symbol'"
            ")"
        )
        _log.info("columnstore enabled on %s", view)

        # Step 2: add the columnstore policy (idempotent — check before add;
        # add_columnstore_policy is a procedure invoked with CALL).
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM timescaledb_information.jobs "
                "WHERE hypertable_name = %s "
                "  AND proc_name = 'policy_compression'",
                (view,),
            )
            if cur.fetchone():
                _log.info("columnstore policy already exists on %s", view)
                continue
        conn.execute(
            f"CALL add_columnstore_policy('{view}', "  # noqa: S608 — view is a fixed catalog name
            f"after => {compress_after})"
        )
        _log.info("columnstore policy installed on %s (%s)", view, compress_after)


def _data_status_reissue_sql(with_daily: str, without_daily: str) -> str:
    """Install one of two view variants and the view's comment.

    Branches on to_regclass exactly as 048 does.
    """
    return f"""
            DO $$ BEGIN
                IF to_regclass('public.daily_ohlcv') IS NOT NULL THEN
                    EXECUTE '{with_daily}';
                ELSE
                    EXECUTE '{without_daily}';
                END IF;

                EXECUTE 'COMMENT ON VIEW data_status IS '
                     || quote_literal('{_data_status_doc_comment()}');
            END $$;
        """


# Migration 056's data_status: re-issued by 064 so the view binds to the
# swapped-in minute_coverage.
_DATA_STATUS_REISSUE_SQL = _data_status_reissue_sql(
    _DATA_STATUS_VIEW_WITH_DAILY_COVERAGE,
    _DATA_STATUS_VIEW_WITHOUT_DAILY_COVERAGE,
)


def _create_eligible_rollups_next(conn: Any) -> None:
    """Migration 063: the ``_next`` caggs and policies, then columnstore."""
    for sql in eligible_rollups_next_statements():
        conn.execute(sql)
    _setup_cagg_columnstore(conn, NEXT_ROLLUP_VIEWS, "063_minute_eligible_rollups_next")


def _swap_eligible_rollups(conn: Any) -> None:
    """Migration 064: the renames and the ``data_status`` re-issue in one
    transaction, so a reader sees the old set or the new one; then the drops."""
    with conn.transaction():
        # A data_status reader locks the view before minute_coverage; lock in
        # that order too, or a live reader and the renames can deadlock.
        conn.execute("LOCK TABLE data_status IN ACCESS EXCLUSIVE MODE")
        for sql in swap_rename_statements():
            conn.execute(sql)
        conn.execute(_DATA_STATUS_REISSUE_SQL)
    for sql in swap_drop_statements():
        conn.execute(sql)


MINUTE_MIGRATIONS: list[dict[str, Any]] = [
    {
        "id": "001_schema_migrations",
        "description": "Create schema_migrations tracking table",
        "sql": """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                migration_id VARCHAR(64) PRIMARY KEY,
                applied_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                description TEXT
            );
        """,
    },
    # Position-critical front-of-list block (001a/b/c/d). Replaces the
    # deleted timescale_init.py module (slice 156). Each is idempotent so
    # existing DBs treat them as no-ops. Do not reorder.
    {
        "id": "001a_create_timescaledb_extension",
        "description": (
            "Create the TimescaleDB extension (slice 156). Migration-chain "
            "replacement for timescale_init.create_timescaledb_extension. "
            "Runs in autocommit because CREATE EXTENSION cannot execute "
            "inside a transaction block."
        ),
        "requires_autocommit": True,
        "sql": "CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE",
    },
    {
        "id": "001b_create_minute_ohlcv",
        "description": (
            "Create minute_ohlcv table with column shape from "
            "timescale_init.create_minute_ohlcv_table (slice 156)."
        ),
        "sql": """
            CREATE TABLE IF NOT EXISTS minute_ohlcv (
                time       TIMESTAMPTZ NOT NULL,
                symbol     TEXT NOT NULL,
                open       NUMERIC(12, 4) NOT NULL,
                high       NUMERIC(12, 4) NOT NULL,
                low        NUMERIC(12, 4) NOT NULL,
                close      NUMERIC(12, 4) NOT NULL,
                volume     BIGINT NOT NULL,
                created_at TIMESTAMPTZ DEFAULT NOW()
            );
        """,
    },
    {
        "id": "001c_create_minute_ohlcv_hypertable",
        "description": (
            "Convert minute_ohlcv into a TimescaleDB hypertable (slice 156). "
            "Chunk interval derives from MINUTE_OHLCV_CHUNK_INTERVAL (slice "
            "166; originally a hardcoded 4 hours, which produced the 25k-chunk "
            "planning pathology). Idempotent via if_not_exists => TRUE."
        ),
        "sql": f"""
            SELECT create_hypertable(
                'minute_ohlcv',
                'time',
                chunk_time_interval => {_minute_chunk_interval_sql()},
                if_not_exists       => TRUE
            );
        """,
    },
    {
        "id": "001d_create_minute_ohlcv_indexes",
        "description": (
            "Create the two non-auto indexes on minute_ohlcv that "
            "timescale_init.create_indexes used to install (slice 156). "
            "minute_ohlcv_time_idx is created automatically by "
            "create_hypertable (skip). ux_minute_ohlcv_symbol_time is "
            "created later by 011_dedup_minute_ohlcv (skip)."
        ),
        "sql": """
            CREATE INDEX IF NOT EXISTS ix_minute_ohlcv_symbol_time
                ON minute_ohlcv (symbol, time DESC);
            CREATE INDEX IF NOT EXISTS ix_minute_ohlcv_time_symbol
                ON minute_ohlcv (time DESC, symbol);
        """,
    },
    {
        "id": "002_instruments",
        "description": "Create instruments table",
        "sql": """
            CREATE TABLE IF NOT EXISTS instruments (
                instrument_id        BIGSERIAL PRIMARY KEY,
                canonical_id         VARCHAR(64) NOT NULL UNIQUE,
                symbol               VARCHAR(32) NOT NULL,
                asset_class          VARCHAR(32) NOT NULL,
                venue                VARCHAR(32) NOT NULL,
                currency             VARCHAR(8)  NOT NULL DEFAULT 'USD',
                tick_size            NUMERIC(18, 8),
                lot_size             NUMERIC(18, 8),
                trading_calendar_id  VARCHAR(32),
                adjustment_policy    VARCHAR(32),
                active               BOOLEAN NOT NULL DEFAULT TRUE,
                metadata             JSONB DEFAULT '{}',
                created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                updated_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );

            CREATE INDEX IF NOT EXISTS idx_instruments_symbol
                ON instruments (symbol);
            CREATE INDEX IF NOT EXISTS idx_instruments_asset_class_venue
                ON instruments (asset_class, venue);
            CREATE INDEX IF NOT EXISTS idx_instruments_active
                ON instruments (active) WHERE active = TRUE;
        """,
    },
    {
        "id": "003_provider_symbol_mapping",
        "description": "Create provider_symbol_mapping table",
        "sql": """
            CREATE TABLE IF NOT EXISTS provider_symbol_mapping (
                mapping_id       BIGSERIAL PRIMARY KEY,
                instrument_id    BIGINT NOT NULL
                    REFERENCES instruments(instrument_id),
                provider         VARCHAR(32) NOT NULL,
                provider_symbol  VARCHAR(64) NOT NULL,
                valid_from       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                valid_to         TIMESTAMPTZ,
                created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );

            CREATE UNIQUE INDEX IF NOT EXISTS idx_provider_symbol_active
                ON provider_symbol_mapping (provider, provider_symbol)
                WHERE valid_to IS NULL;
            CREATE INDEX IF NOT EXISTS idx_provider_mapping_instrument
                ON provider_symbol_mapping (instrument_id);
        """,
    },
    {
        "id": "004_trading_calendars",
        "description": "Create trading_calendars table",
        "sql": """
            CREATE TABLE IF NOT EXISTS trading_calendars (
                calendar_id      VARCHAR(32) PRIMARY KEY,
                exchange_name    VARCHAR(128) NOT NULL,
                timezone         VARCHAR(64)  NOT NULL,
                market_open      TIME NOT NULL,
                market_close     TIME NOT NULL,
                extended_open    TIME,
                extended_close   TIME,
                has_extended_hours BOOLEAN NOT NULL DEFAULT FALSE,
                created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                updated_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );
        """,
    },
    {
        "id": "005_trading_holidays",
        "description": "Create trading_holidays table",
        "sql": """
            CREATE TABLE IF NOT EXISTS trading_holidays (
                holiday_id       BIGSERIAL PRIMARY KEY,
                calendar_id      VARCHAR(32) NOT NULL
                    REFERENCES trading_calendars(calendar_id),
                holiday_date     DATE NOT NULL,
                holiday_name     VARCHAR(128) NOT NULL,
                market_status    VARCHAR(32) NOT NULL DEFAULT 'closed',
                early_close_time TIME,
                late_open_time   TIME,
                created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );

            CREATE UNIQUE INDEX IF NOT EXISTS idx_trading_holidays_calendar_date
                ON trading_holidays (calendar_id, holiday_date);
            CREATE INDEX IF NOT EXISTS idx_trading_holidays_date
                ON trading_holidays (holiday_date);
        """,
    },
    {
        "id": "006_minute_ohlcv_instrument_id",
        "description": "Add nullable instrument_id column to minute_ohlcv",
        "sql": """
            ALTER TABLE minute_ohlcv
                ADD COLUMN IF NOT EXISTS instrument_id BIGINT;
        """,
    },
    {
        "id": "007_seed_nyse_calendar",
        "description": "Seed NYSE calendar and holidays (2020-2026)",
        "sql": _build_seed_sql(NYSE_CALENDAR, "NYSE"),
    },
    {
        "id": "008_seed_nasdaq_calendar",
        "description": "Seed NASDAQ calendar and holidays (2020-2026)",
        "sql": _build_seed_sql(NASDAQ_CALENDAR, "NASDAQ"),
    },
    {
        "id": "009_instruments_calendar_fk",
        "description": "Add FK from instruments.trading_calendar_id to trading_calendars",
        "sql": """
            DO $$
            BEGIN
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.table_constraints
                    WHERE constraint_name = 'fk_instruments_calendar'
                      AND table_name = 'instruments'
                ) THEN
                    ALTER TABLE instruments
                        ADD CONSTRAINT fk_instruments_calendar
                        FOREIGN KEY (trading_calendar_id)
                        REFERENCES trading_calendars(calendar_id);
                END IF;
            END $$;
        """,
    },
    {
        "id": "010_adjusted_columns",
        "description": "Add adjusted OHLC, k_factor, adjusted_at columns to minute_ohlcv",
        "sql": """
            ALTER TABLE minute_ohlcv
                ADD COLUMN IF NOT EXISTS adj_open    NUMERIC(20, 8),
                ADD COLUMN IF NOT EXISTS adj_high    NUMERIC(20, 8),
                ADD COLUMN IF NOT EXISTS adj_low     NUMERIC(20, 8),
                ADD COLUMN IF NOT EXISTS adj_close   NUMERIC(20, 8),
                ADD COLUMN IF NOT EXISTS k_factor    NUMERIC(20, 12),
                ADD COLUMN IF NOT EXISTS adjusted_at TIMESTAMPTZ;
        """,
    },
    {
        "id": "011_minute_ohlcv_unique_symbol_time",
        "description": (
            "Dedup minute_ohlcv keeping latest created_at per (symbol, time); "
            "add UNIQUE index on (symbol, time)"
        ),
        # Two-step: (1) delete all but the most-recently-inserted row for
        # each (symbol, time) pair — semantics match the future
        # ON CONFLICT (symbol, time) DO UPDATE writer behaviour;
        # (2) create a unique index that includes the partitioning column.
        # TimescaleDB requires the partitioning column be part of any
        # unique index on a hypertable. The index is created idempotently
        # so re-runs are safe even after the dedup has already removed
        # all duplicates.
        "sql": """
            WITH ranked AS (
                SELECT ctid,
                       ROW_NUMBER() OVER (
                           PARTITION BY symbol, time
                           ORDER BY created_at DESC, ctid DESC
                       ) AS rn
                FROM minute_ohlcv
            )
            DELETE FROM minute_ohlcv m
            USING ranked r
            WHERE m.ctid = r.ctid AND r.rn > 1;

            CREATE UNIQUE INDEX IF NOT EXISTS ux_minute_ohlcv_symbol_time
                ON minute_ohlcv (symbol, time);
        """,
    },
    {
        "id": "012_coverage_gaps",
        "description": (
            "Create coverage_gaps table for empirical provider-data-gap "
            "tracking (slice 128). Lives alongside acquisition_state on the "
            "TimescaleDB host per the architecture's centralization principle."
        ),
        "sql": f"""
            CREATE TABLE IF NOT EXISTS coverage_gaps (
                symbol            TEXT NOT NULL,
                gap_start         TIMESTAMPTZ NOT NULL,
                gap_end           TIMESTAMPTZ NOT NULL,
                source            TEXT NOT NULL,
                detected_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                resolution_status TEXT NOT NULL DEFAULT '{_COVERAGE_GAP_STATUS_UNKNOWN}',
                notes             TEXT,
                PRIMARY KEY (symbol, gap_start, source),
                CONSTRAINT coverage_gaps_resolution_status_check
                    CHECK ({_coverage_status_check_sql()}),
                CONSTRAINT coverage_gaps_range_check
                    CHECK (gap_end >= gap_start)
            );

            CREATE INDEX IF NOT EXISTS idx_coverage_gaps_symbol
                ON coverage_gaps (symbol);
            CREATE INDEX IF NOT EXISTS idx_coverage_gaps_status
                ON coverage_gaps (resolution_status);
        """,
    },
    {
        "id": "013_backfill_state",
        "description": (
            "Create backfill_state table for universe-iteration cursor and "
            "daily-quota tracking used by `mt data minute backfill` "
            "(slice 128)."
        ),
        "sql": """
            CREATE TABLE IF NOT EXISTS backfill_state (
                universe                  TEXT PRIMARY KEY,
                cursor_symbol             TEXT,
                since_date                DATE NOT NULL,
                started_at                TIMESTAMPTZ NOT NULL,
                last_progress_at          TIMESTAMPTZ,
                daily_calls_used          INTEGER NOT NULL DEFAULT 0,
                daily_calls_window_start  TIMESTAMPTZ NOT NULL
            );
        """,
    },
    {
        "id": "014_nvda_inaugural_gap",
        "description": (
            "Seed coverage_gaps with the EODHD-acknowledged NVDA gap "
            "2024-06-07 → 2024-07-25. Inaugural row documenting a known "
            "provider-confirmed unfillable gap (slice 128)."
        ),
        "sql": f"""
            INSERT INTO coverage_gaps
                (symbol, gap_start, gap_end, source,
                 detected_at, resolution_status, notes)
            VALUES (
                'NVDA',
                '2024-06-07T23:59:00Z',
                '2024-07-25T08:00:00Z',
                'eodhd',
                NOW(),
                '{_COVERAGE_GAP_STATUS_PROVIDER_CONFIRMED_UNFILLABLE}',
                'EODHD support 2026-04-27: missing from sources, unfillable. '
                'Verified by probe.'
            )
            ON CONFLICT (symbol, gap_start, source) DO NOTHING;
        """,
    },
    {
        "id": "015_instruments_lifecycle_columns",
        "description": (
            "Add lifecycle and EODHD classification columns to instruments "
            "(slice 141). Columns are nullable initially; NOT NULL constraints "
            "are tightened by migration 016 after the rebuild populates them."
        ),
        "sql": """
            ALTER TABLE instruments
                ADD COLUMN IF NOT EXISTS first_listing_date  DATE,
                ADD COLUMN IF NOT EXISTS first_data_date     DATE,
                ADD COLUMN IF NOT EXISTS delisted_date       DATE,
                ADD COLUMN IF NOT EXISTS eodhd_type          TEXT,
                ADD COLUMN IF NOT EXISTS eodhd_exchange      TEXT,
                ADD COLUMN IF NOT EXISTS delisted_at_eodhd   BOOLEAN NOT NULL DEFAULT FALSE;
        """,
    },
    {
        "id": "016_instruments_eodhd_type_not_null",
        "description": (
            "Tighten eodhd_type to NOT NULL and add CHECK constraint derived from "
            "EodhdType enum; same for eodhd_exchange. Applied after the rebuild has "
            "populated all rows and orphans are deleted (orchestrator sequencing, D1/D3)."
        ),
        "sql": f"""
            ALTER TABLE instruments
                ALTER COLUMN eodhd_type    SET NOT NULL,
                ALTER COLUMN eodhd_exchange SET NOT NULL;

            DO $$ BEGIN
                IF NOT EXISTS (
                    SELECT 1 FROM pg_constraint
                    WHERE conname = 'instruments_eodhd_type_check'
                ) THEN
                    ALTER TABLE instruments
                        ADD CONSTRAINT instruments_eodhd_type_check
                        CHECK ({_eodhd_type_check_sql()});
                END IF;

                -- Note: deviation from LLD D3. The LLD assumed EODHD's bulk
                -- symbol-list returns Exchange='US' for all US equities. In
                -- practice it returns the authoritative venue per row
                -- (NASDAQ, NYSE, NYSE ARCA, BATS, PINK, OTCQB, NMFQS, etc.).
                -- We drop the strict CHECK to accept any non-empty string;
                -- eodhd_exchange is raw provider data, not classification.
            END $$;
        """,
    },
    {
        "id": "017_instruments_drop_active",
        "description": (
            "Drop the instruments.active column (slice 141, D2). Applied after "
            "consumer code is updated to use the lifecycle predicate. "
            "Active status is now derived from delisted_at_eodhd = FALSE AND delisted_date IS NULL."
        ),
        "sql": """
            ALTER TABLE instruments DROP COLUMN IF EXISTS active;
        """,
    },
    {
        "id": "018_data_gaps",
        "description": (
            "Create data_gaps table for tracking unfilled bar windows "
            "(slice 142). PK is (symbol, granularity, gap_start, gap_end) "
            "to allow multiple disjoint gaps per symbol."
        ),
        "sql": f"""
            CREATE TABLE IF NOT EXISTS data_gaps (
                symbol           TEXT        NOT NULL,
                granularity      TEXT        NOT NULL,
                gap_start        TIMESTAMPTZ NOT NULL,
                gap_end          TIMESTAMPTZ NOT NULL,
                fetch_status     TEXT        NOT NULL,
                last_attempt_ts  TIMESTAMPTZ,
                attempt_count    INTEGER     NOT NULL DEFAULT 0,
                CONSTRAINT data_gaps_pkey
                    PRIMARY KEY (symbol, granularity, gap_start, gap_end),
                CONSTRAINT data_gaps_fetch_status_check
                    CHECK ({_fetch_status_check_sql()}),
                CONSTRAINT data_gaps_granularity_check
                    CHECK (granularity IN ('daily', 'minute')),
                CONSTRAINT data_gaps_range_check
                    CHECK (gap_end >= gap_start),
                CONSTRAINT data_gaps_attempt_count_check
                    CHECK (attempt_count >= 0)
            );

            CREATE INDEX IF NOT EXISTS idx_data_gaps_symbol_granularity
                ON data_gaps (symbol, granularity);
            CREATE INDEX IF NOT EXISTS idx_data_gaps_fetch_status
                ON data_gaps (fetch_status);
        """,
    },
    # Position-critical: 038 must run before 019_slim_acquisition_state.
    # Do not reorder this list alphabetically by id — runner iterates list order,
    # not numeric id sort. Slice 152 deleted the original CREATE TABLE for
    # acquisition_state; slice 156 restores it as 038 inserted here so a fresh
    # DB reaches 019's ALTER TABLE without UndefinedTable. Idempotent on
    # existing DBs (IF NOT EXISTS).
    {
        "id": "038_create_acquisition_state",
        "description": (
            "Restore acquisition_state CREATE that slice 152's demolition "
            "removed (issue #16). Idempotent CREATE TABLE IF NOT EXISTS using "
            "the post-030 column shape; on existing DBs this is a no-op."
        ),
        "sql": """
            CREATE TABLE IF NOT EXISTS acquisition_state (
                symbol               TEXT NOT NULL,
                granularity          TEXT NOT NULL,
                provider             TEXT NOT NULL,
                last_attempt_ts      TIMESTAMPTZ,
                updated_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                last_attempt_outcome TEXT,
                CONSTRAINT acquisition_state_last_attempt_outcome_check CHECK (
                    last_attempt_outcome IS NULL
                    OR last_attempt_outcome = ANY (
                        ARRAY['empty', 'partial', 'success', 'transient_failure']
                    )
                ),
                PRIMARY KEY (symbol, granularity, provider)
            );
        """,
    },
    {
        "id": "019_slim_acquisition_state",
        "description": (
            "Slim acquisition_state: drop AV-era columns "
            "(last_success_ts, retry_count, error_message, run_id, status); "
            "add last_attempt_outcome and last_adjusted_ca_snapshot_id (slice 142)."
        ),
        "sql": """
            ALTER TABLE acquisition_state
                DROP COLUMN IF EXISTS last_success_ts,
                DROP COLUMN IF EXISTS retry_count,
                DROP COLUMN IF EXISTS error_message,
                DROP COLUMN IF EXISTS run_id,
                DROP COLUMN IF EXISTS status,
                ADD COLUMN IF NOT EXISTS last_attempt_outcome         TEXT,
                ADD COLUMN IF NOT EXISTS last_adjusted_ca_snapshot_id TEXT;
        """,
    },
    {
        "id": "020_drop_coverage_gaps",
        "description": (
            "Drop the coverage_gaps table (slice 142). The NVDA seed row "
            "from migration 014 goes with the table; slice 144's first "
            "fetch attempt over that window will re-derive it."
        ),
        "sql": """
            DROP TABLE IF EXISTS coverage_gaps;
        """,
    },
    # Position-critical: 055 must run before 021_data_status_view.
    # Do not reorder this list alphabetically by id — the runner iterates list
    # order, not numeric id sort. Slice 922's view builder is module-level and
    # pre-rendered, so once it emits the walk_anchor CTE every historical
    # re-issue of data_status (021, 024, 028, 048, 051, 052) references
    # pass_runs. A fresh database or a slice-915 restore replay must therefore
    # have the table before 021 runs. Same precedent as 038 before 019.
    # Idempotent on existing DBs (IF NOT EXISTS).
    {
        "id": "055_create_pass_runs",
        "description": (
            "Create pass_runs: one row per all-active-scope pass (minute, "
            "daily, kalshi, health, accounting), open while it runs and "
            "closed with an outcome (slice 922). walk_anchor_at records the "
            "instant a full-universe walk started, which the data_status view "
            "reads to decide staleness. CHECK values render from the PassKind "
            "and PassRunOutcome enums."
        ),
        "sql": f"""
            CREATE TABLE IF NOT EXISTS pass_runs (
                run_id              UUID        PRIMARY KEY,
                pass                TEXT        NOT NULL,
                hostname            TEXT        NOT NULL,
                pid                 INTEGER     NOT NULL,
                walk_anchor_at      TIMESTAMPTZ,
                started_at          TIMESTAMPTZ NOT NULL,
                ended_at            TIMESTAMPTZ,
                phase               TEXT,
                progress_done       INTEGER,
                progress_total      INTEGER,
                progress_updated_at TIMESTAMPTZ,
                outcome             TEXT,
                exit_code           INTEGER,
                detail              TEXT,
                CONSTRAINT pass_runs_pass_check
                    CHECK ({_pass_kind_check_sql()}),
                CONSTRAINT pass_runs_outcome_check
                    CHECK ({_pass_run_outcome_check_sql()}),
                CONSTRAINT pass_runs_ended_check
                    CHECK ((ended_at IS NULL) = (outcome IS NULL))
            );

            CREATE INDEX IF NOT EXISTS idx_pass_runs_pass_started
                ON pass_runs (pass, started_at DESC);
        """,
    },
    {
        "id": "021_data_status_view",
        "description": (
            "Create data_status view — per-(symbol, granularity) health summary "
            "joining instruments, bars, gaps, and acquisition_state (slice 142). "
            "Two slice-142 deviations from arch (documented in slice design): "
            "(1) bars_summary CTE branches at apply-time on the presence of "
            "daily_ohlcv (slice 143 creates that hypertable; until then daily "
            "symbols show bars_stored = 0), and (2) target_end_ts is NULL — the "
            "exchange_completed_close CTE the arch describes requires a "
            "session-materialized trading_calendar table that does not exist. "
            "Slice 144 will pick between materializing trading_sessions or a "
            "fuller SQL replacement. Health rules do not depend on target_end_ts."
        ),
        "sql": f"""
            DO $$ BEGIN
                IF to_regclass('public.daily_ohlcv') IS NOT NULL THEN
                    EXECUTE '{_DATA_STATUS_VIEW_WITH_DAILY}';
                ELSE
                    EXECUTE '{_DATA_STATUS_VIEW_WITHOUT_DAILY}';
                END IF;
            END $$;
        """,
    },
    {
        "id": "022_acquisition_state_outcome_check",
        "description": (
            "Add CHECK constraint on acquisition_state.last_attempt_outcome "
            "derived from LastAttemptOutcome enum. NULL is permitted for rows "
            "not yet updated by the daemon (slice 142)."
        ),
        "sql": f"""
            DO $$ BEGIN
                IF NOT EXISTS (
                    SELECT 1 FROM pg_constraint
                    WHERE conname = 'acquisition_state_last_attempt_outcome_check'
                ) THEN
                    ALTER TABLE acquisition_state
                        ADD CONSTRAINT acquisition_state_last_attempt_outcome_check
                        CHECK (last_attempt_outcome IS NULL
                            OR {_outcome_check_sql()});
                END IF;
            END $$;
        """,
    },
    {
        "id": "023_daily_ohlcv",
        "description": (
            "Create daily_ohlcv hypertable mirroring minute_ohlcv schema "
            "(slice 143). chunk_time_interval = DAILY_OHLCV_CHUNK_INTERVAL "
            "(70 days, slice 170 — was 7 days at creation, which produced "
            "3,371 chunks on production). Unique (symbol, time) index plus "
            "supporting indexes for symbol-range and time-range scans."
        ),
        "sql": f"""
            CREATE TABLE IF NOT EXISTS daily_ohlcv (
                time         TIMESTAMPTZ     NOT NULL,
                symbol       TEXT            NOT NULL,
                open         NUMERIC(12, 4)  NOT NULL,
                high         NUMERIC(12, 4)  NOT NULL,
                low          NUMERIC(12, 4)  NOT NULL,
                close        NUMERIC(12, 4)  NOT NULL,
                volume       BIGINT          NOT NULL,
                adj_open     NUMERIC(20, 8),
                adj_high     NUMERIC(20, 8),
                adj_low      NUMERIC(20, 8),
                adj_close    NUMERIC(20, 8),
                k_factor     NUMERIC(20, 12),
                adjusted_at  TIMESTAMPTZ,
                created_at   TIMESTAMPTZ DEFAULT NOW()
            );

            SELECT create_hypertable('daily_ohlcv', 'time',
                                     chunk_time_interval =>
                                         {_daily_chunk_interval_sql()},
                                     if_not_exists => TRUE);

            CREATE UNIQUE INDEX IF NOT EXISTS ux_daily_ohlcv_symbol_time
                ON daily_ohlcv (symbol, time);
            CREATE INDEX IF NOT EXISTS ix_daily_ohlcv_symbol_time
                ON daily_ohlcv (symbol, time DESC);
            CREATE INDEX IF NOT EXISTS ix_daily_ohlcv_time_symbol
                ON daily_ohlcv (time DESC, symbol);
        """,
    },
    {
        "id": "024_data_status_view_refresh",
        "description": (
            "Re-execute the data_status view DO-block after daily_ohlcv exists "
            "(slice 143). On DBs that ran migration 021 before 023, this flips "
            "the view to the with-daily branch. On fresh DBs it is a safe no-op "
            "redo — CREATE OR REPLACE is idempotent."
        ),
        # Body is bit-identical to migration 021. We import the pre-rendered
        # constants to keep the SQL definition in exactly one place.
        "sql": f"""
            DO $$ BEGIN
                IF to_regclass('public.daily_ohlcv') IS NOT NULL THEN
                    EXECUTE '{_DATA_STATUS_VIEW_WITH_DAILY}';
                ELSE
                    EXECUTE '{_DATA_STATUS_VIEW_WITHOUT_DAILY}';
                END IF;
            END $$;
        """,
    },
    {
        "id": "025_trading_sessions_table",
        "description": (
            "Create trading_sessions table materializing per-calendar trading "
            "day open/close UTC bounds (slice 144). One row per trading day; "
            "absence = non-trading. PK on (calendar_id, session_date); index "
            "on (calendar_id, session_close_utc) for CTE max-scan."
        ),
        "sql": """
            CREATE TABLE IF NOT EXISTS trading_sessions (
                calendar_id        VARCHAR(32)  NOT NULL
                    REFERENCES trading_calendars(calendar_id),
                session_date       DATE         NOT NULL,
                session_open_utc   TIMESTAMPTZ  NOT NULL,
                session_close_utc  TIMESTAMPTZ  NOT NULL,
                PRIMARY KEY (calendar_id, session_date)
            );

            CREATE INDEX IF NOT EXISTS idx_trading_sessions_close
                ON trading_sessions (calendar_id, session_close_utc);
        """,
    },
    {
        "id": "026_trading_sessions_initial_population",
        "description": (
            "Populate trading_sessions for all calendars from earliest seeded "
            "holiday year through current_year + TRADING_SESSIONS_EXTENSION_YEARS "
            "(slice 144). Idempotent upsert via ON CONFLICT DO UPDATE."
        ),
        # No SQL — population is done by the Python callable which calls
        # populate_trading_sessions for each calendar.
        "python_fn": _run_trading_sessions_population,
    },
    {
        "id": "028_data_status_view_target_end_ts",
        "description": (
            "Rewrite data_status view to project target_end_ts from "
            "trading_sessions via exchange_completed_close CTE (slice 144). "
            "Branches on to_regclass('trading_sessions'): if table exists, "
            "install new view; otherwise leave slice-142 stub in place."
        ),
        "sql": f"""
            DO $$ BEGIN
                IF to_regclass('public.trading_sessions') IS NOT NULL THEN
                    IF to_regclass('public.daily_ohlcv') IS NOT NULL THEN
                        EXECUTE '{_DATA_STATUS_VIEW_WITH_DAILY_TS}';
                    ELSE
                        EXECUTE '{_DATA_STATUS_VIEW_WITHOUT_DAILY_TS}';
                    END IF;
                ELSE
                    IF to_regclass('public.daily_ohlcv') IS NOT NULL THEN
                        EXECUTE '{_DATA_STATUS_VIEW_WITH_DAILY}';
                    ELSE
                        EXECUTE '{_DATA_STATUS_VIEW_WITHOUT_DAILY}';
                    END IF;
                END IF;
            END $$;
        """,
    },
    # -------------------------------------------------------------------------
    # Slice 152: adjusted-on-read consolidation
    # -------------------------------------------------------------------------
    {
        "id": "029_splits_dividends_timescale",
        "description": (
            "Create splits and dividends tables in TimescaleDB, mirroring the "
            "MarketDB schema (slice 152). Idempotent — IF NOT EXISTS."
        ),
        "sql": """
            CREATE TABLE IF NOT EXISTS splits (
                symbol     TEXT            NOT NULL,
                ex_date    DATE            NOT NULL,
                ratio_to   NUMERIC(20, 8)  NOT NULL,
                ratio_from NUMERIC(20, 8)  NOT NULL,
                source     TEXT            NOT NULL DEFAULT 'eodhd',
                fetched_at TIMESTAMPTZ     NOT NULL DEFAULT NOW(),
                PRIMARY KEY (symbol, ex_date)
            );

            CREATE TABLE IF NOT EXISTS dividends (
                symbol     TEXT            NOT NULL,
                ex_date    DATE            NOT NULL,
                amount     NUMERIC(20, 8)  NOT NULL,
                currency   TEXT            NOT NULL DEFAULT 'USD',
                source     TEXT            NOT NULL DEFAULT 'eodhd',
                fetched_at TIMESTAMPTZ     NOT NULL DEFAULT NOW(),
                PRIMARY KEY (symbol, ex_date)
            );
        """,
    },
    {
        "id": "030_drop_adj_columns_daily_ohlcv",
        "description": (
            "Drop adjusted-on-write columns from daily_ohlcv and "
            "last_adjusted_ca_snapshot_id from acquisition_state (slice 152). "
            "Idempotent — DROP COLUMN IF EXISTS."
        ),
        "sql": """
            ALTER TABLE daily_ohlcv
                DROP COLUMN IF EXISTS adj_open,
                DROP COLUMN IF EXISTS adj_high,
                DROP COLUMN IF EXISTS adj_low,
                DROP COLUMN IF EXISTS adj_close,
                DROP COLUMN IF EXISTS k_factor,
                DROP COLUMN IF EXISTS adjusted_at;

            ALTER TABLE acquisition_state
                DROP COLUMN IF EXISTS last_adjusted_ca_snapshot_id;
        """,
    },
    {
        "id": "031_drop_adj_columns_minute_ohlcv",
        "description": (
            "Drop adjusted-on-write columns from minute_ohlcv (slice 152). "
            "Idempotent — DROP COLUMN IF EXISTS."
        ),
        "sql": """
            ALTER TABLE minute_ohlcv
                DROP COLUMN IF EXISTS adj_open,
                DROP COLUMN IF EXISTS adj_high,
                DROP COLUMN IF EXISTS adj_low,
                DROP COLUMN IF EXISTS adj_close,
                DROP COLUMN IF EXISTS k_factor,
                DROP COLUMN IF EXISTS adjusted_at;
        """,
    },
    {
        "id": "032_drop_legacy_minute_caggs",
        "description": (
            "Drop all 11 legacy minute continuous aggregates (slice 152). "
            "CASCADE removes associated refresh-policy jobs. Idempotent — "
            "IF EXISTS."
        ),
        "sql": """
            DROP MATERIALIZED VIEW IF EXISTS minute_5min_ohlcv     CASCADE;
            DROP MATERIALIZED VIEW IF EXISTS minute_5min_ohlcv_v2  CASCADE;
            DROP MATERIALIZED VIEW IF EXISTS minute_15min_ohlcv    CASCADE;
            DROP MATERIALIZED VIEW IF EXISTS minute_15min_ohlcv_v2 CASCADE;
            DROP MATERIALIZED VIEW IF EXISTS minute_hourly_ohlcv   CASCADE;
            DROP MATERIALIZED VIEW IF EXISTS minute_hourly_ohlcv_v2 CASCADE;
            DROP MATERIALIZED VIEW IF EXISTS minute_4hour_ohlcv    CASCADE;
            DROP MATERIALIZED VIEW IF EXISTS minute_4hour_ohlcv_v2 CASCADE;
            DROP MATERIALIZED VIEW IF EXISTS minute_daily_ohlcv    CASCADE;
            DROP MATERIALIZED VIEW IF EXISTS minute_weekly_ohlcv   CASCADE;
            DROP MATERIALIZED VIEW IF EXISTS minute_monthly_ohlcv  CASCADE;
        """,
    },
    {
        "id": "033_create_minute_caggs",
        "description": (
            "Create 4 raw-projection minute continuous aggregates over "
            "minute_ohlcv (slice 152): 5min, 15min, 1h, 4h. "
            "Each view is a separate execute() call — Timescale forbids "
            "multiple continuous-aggregate DDL statements in one call."
        ),
        # Each CREATE MATERIALIZED VIEW must be its own execute() call.
        # Multi-statement SQL causes psycopg3 to wrap in an implicit transaction,
        # which Timescale rejects for continuous-aggregate DDL.
        "requires_autocommit": True,
        "python_fn": lambda conn: [
            conn.execute(sql) for sql in [
                """
                CREATE MATERIALIZED VIEW IF NOT EXISTS minute_5min_ohlcv
                WITH (timescaledb.continuous) AS
                SELECT
                    time_bucket('5 minutes', time) AS time_bucket,
                    symbol,
                    FIRST(open,  time) AS open,
                    MAX(high)          AS high,
                    MIN(low)           AS low,
                    LAST(close,  time) AS close,
                    SUM(volume)        AS volume,
                    COUNT(*)           AS minute_count
                FROM minute_ohlcv
                GROUP BY time_bucket, symbol
                """,
                """
                CREATE MATERIALIZED VIEW IF NOT EXISTS minute_15min_ohlcv
                WITH (timescaledb.continuous) AS
                SELECT
                    time_bucket('15 minutes', time) AS time_bucket,
                    symbol,
                    FIRST(open,  time) AS open,
                    MAX(high)          AS high,
                    MIN(low)           AS low,
                    LAST(close,  time) AS close,
                    SUM(volume)        AS volume,
                    COUNT(*)           AS minute_count
                FROM minute_ohlcv
                GROUP BY time_bucket, symbol
                """,
                """
                CREATE MATERIALIZED VIEW IF NOT EXISTS minute_hourly_ohlcv
                WITH (timescaledb.continuous) AS
                SELECT
                    time_bucket('1 hour', time) AS time_bucket,
                    symbol,
                    FIRST(open,  time) AS open,
                    MAX(high)          AS high,
                    MIN(low)           AS low,
                    LAST(close,  time) AS close,
                    SUM(volume)        AS volume,
                    COUNT(*)           AS minute_count
                FROM minute_ohlcv
                GROUP BY time_bucket, symbol
                """,
                """
                CREATE MATERIALIZED VIEW IF NOT EXISTS minute_4hour_ohlcv
                WITH (timescaledb.continuous) AS
                SELECT
                    time_bucket('4 hours', time) AS time_bucket,
                    symbol,
                    FIRST(open,  time) AS open,
                    MAX(high)          AS high,
                    MIN(low)           AS low,
                    LAST(close,  time) AS close,
                    SUM(volume)        AS volume,
                    COUNT(*)           AS minute_count
                FROM minute_ohlcv
                GROUP BY time_bucket, symbol
                """,
            ]
        ],
    },
    {
        "id": "034_create_daily_caggs",
        "description": (
            "Create 3 raw-projection daily continuous aggregates over "
            "daily_ohlcv (slice 152): weekly, monthly, quarterly. "
            "Each view is a separate execute() call."
        ),
        "requires_autocommit": True,
        "python_fn": lambda conn: [
            conn.execute(sql) for sql in [
                """
                CREATE MATERIALIZED VIEW IF NOT EXISTS daily_weekly_ohlcv
                WITH (timescaledb.continuous) AS
                SELECT
                    time_bucket('1 week', time) AS time_bucket,
                    symbol,
                    FIRST(open,  time) AS open,
                    MAX(high)          AS high,
                    MIN(low)           AS low,
                    LAST(close,  time) AS close,
                    SUM(volume)        AS volume,
                    COUNT(*)           AS day_count
                FROM daily_ohlcv
                GROUP BY time_bucket, symbol
                """,
                """
                CREATE MATERIALIZED VIEW IF NOT EXISTS daily_monthly_ohlcv
                WITH (timescaledb.continuous) AS
                SELECT
                    time_bucket('1 month', time) AS time_bucket,
                    symbol,
                    FIRST(open,  time) AS open,
                    MAX(high)          AS high,
                    MIN(low)           AS low,
                    LAST(close,  time) AS close,
                    SUM(volume)        AS volume,
                    COUNT(*)           AS day_count
                FROM daily_ohlcv
                GROUP BY time_bucket, symbol
                """,
                """
                CREATE MATERIALIZED VIEW IF NOT EXISTS daily_quarterly_ohlcv
                WITH (timescaledb.continuous) AS
                SELECT
                    time_bucket('3 months', time) AS time_bucket,
                    symbol,
                    FIRST(open,  time) AS open,
                    MAX(high)          AS high,
                    MIN(low)           AS low,
                    LAST(close,  time) AS close,
                    SUM(volume)        AS volume,
                    COUNT(*)           AS day_count
                FROM daily_ohlcv
                GROUP BY time_bucket, symbol
                """,
            ]
        ],
    },
    {
        "id": "035_cagg_refresh_policies",
        "description": (
            "Install refresh policies for all 7 caggs created in 033/034 "
            "(slice 152). Idempotent — policies are added inside a DO block "
            "that checks for existing jobs first."
        ),
        "sql": f"""
            DO $$ BEGIN
                -- Check uses hypertable_name (available across TimescaleDB versions).
                IF NOT EXISTS (
                    SELECT 1 FROM timescaledb_information.jobs
                    WHERE hypertable_name = 'minute_5min_ohlcv'
                      AND proc_name = 'policy_refresh_continuous_aggregate'
                ) THEN
                    PERFORM add_continuous_aggregate_policy('minute_5min_ohlcv',
                        start_offset  => {_MINUTE_REFRESH_START_SQL},
                        end_offset    => INTERVAL '5 minutes',
                        schedule_interval => INTERVAL '5 minutes');
                END IF;

                IF NOT EXISTS (
                    SELECT 1 FROM timescaledb_information.jobs
                    WHERE hypertable_name = 'minute_15min_ohlcv'
                      AND proc_name = 'policy_refresh_continuous_aggregate'
                ) THEN
                    PERFORM add_continuous_aggregate_policy('minute_15min_ohlcv',
                        start_offset  => {_MINUTE_REFRESH_START_SQL},
                        end_offset    => INTERVAL '15 minutes',
                        schedule_interval => INTERVAL '15 minutes');
                END IF;

                IF NOT EXISTS (
                    SELECT 1 FROM timescaledb_information.jobs
                    WHERE hypertable_name = 'minute_hourly_ohlcv'
                      AND proc_name = 'policy_refresh_continuous_aggregate'
                ) THEN
                    PERFORM add_continuous_aggregate_policy('minute_hourly_ohlcv',
                        start_offset  => {_MINUTE_REFRESH_START_SQL},
                        end_offset    => INTERVAL '1 hour',
                        schedule_interval => INTERVAL '1 hour');
                END IF;

                IF NOT EXISTS (
                    SELECT 1 FROM timescaledb_information.jobs
                    WHERE hypertable_name = 'minute_4hour_ohlcv'
                      AND proc_name = 'policy_refresh_continuous_aggregate'
                ) THEN
                    PERFORM add_continuous_aggregate_policy('minute_4hour_ohlcv',
                        start_offset  => {_MINUTE_REFRESH_START_SQL},
                        end_offset    => INTERVAL '4 hours',
                        schedule_interval => INTERVAL '1 hour');
                END IF;

                IF NOT EXISTS (
                    SELECT 1 FROM timescaledb_information.jobs
                    WHERE hypertable_name = 'daily_weekly_ohlcv'
                      AND proc_name = 'policy_refresh_continuous_aggregate'
                ) THEN
                    PERFORM add_continuous_aggregate_policy('daily_weekly_ohlcv',
                        start_offset  => INTERVAL '21 days',
                        end_offset    => INTERVAL '7 days',
                        schedule_interval => INTERVAL '1 day');
                END IF;

                IF NOT EXISTS (
                    SELECT 1 FROM timescaledb_information.jobs
                    WHERE hypertable_name = 'daily_monthly_ohlcv'
                      AND proc_name = 'policy_refresh_continuous_aggregate'
                ) THEN
                    PERFORM add_continuous_aggregate_policy('daily_monthly_ohlcv',
                        start_offset  => {_DAILY_MONTHLY_REFRESH_START_SQL},
                        end_offset    => INTERVAL '30 days',
                        schedule_interval => INTERVAL '1 day');
                END IF;

                IF NOT EXISTS (
                    SELECT 1 FROM timescaledb_information.jobs
                    WHERE hypertable_name = 'daily_quarterly_ohlcv'
                      AND proc_name = 'policy_refresh_continuous_aggregate'
                ) THEN
                    PERFORM add_continuous_aggregate_policy('daily_quarterly_ohlcv',
                        start_offset  => {_DAILY_QUARTERLY_REFRESH_START_SQL},
                        end_offset    => INTERVAL '90 days',
                        schedule_interval => INTERVAL '1 day');
                END IF;
            END $$;
        """,
    },
    {
        "id": "036_copy_splits_dividends_from_marketdb",
        "description": (
            "One-shot copy of splits and dividends rows from MarketDB into "
            "TimescaleDB (slice 152). Skips if MT_MARKET_DB_URL is unset or "
            "unreachable. ON CONFLICT DO NOTHING ensures idempotency."
        ),
        "python_fn": _copy_splits_dividends_from_marketdb,
    },
    {
        "id": "037_widen_minute_cagg_refresh_offsets",
        "description": (
            "Widen 5m and 15m cagg refresh policy start_offset from 2h to "
            "1 day. The 2h window only catches bars written within the last "
            "2 hours; bars older than that (late arrivals, daemon resumes "
            "after pause) never get materialized by the policy. 1 day is "
            "comfortable headroom while keeping each policy run cheap "
            "(<1s on production-shaped data). Idempotent: checks the "
            "current config before mutating."
        ),
        "sql": """
            DO $$
            DECLARE
                cur_start interval;
            BEGIN
                -- 5m cagg
                SELECT (config->>'start_offset')::interval INTO cur_start
                FROM timescaledb_information.jobs
                WHERE hypertable_name = 'minute_5min_ohlcv'
                  AND proc_name = 'policy_refresh_continuous_aggregate';

                IF cur_start IS NOT NULL AND cur_start < INTERVAL '1 day' THEN
                    PERFORM remove_continuous_aggregate_policy('minute_5min_ohlcv');
                    PERFORM add_continuous_aggregate_policy('minute_5min_ohlcv',
                        start_offset  => INTERVAL '1 day',
                        end_offset    => INTERVAL '5 minutes',
                        schedule_interval => INTERVAL '5 minutes');
                END IF;

                -- 15m cagg
                SELECT (config->>'start_offset')::interval INTO cur_start
                FROM timescaledb_information.jobs
                WHERE hypertable_name = 'minute_15min_ohlcv'
                  AND proc_name = 'policy_refresh_continuous_aggregate';

                IF cur_start IS NOT NULL AND cur_start < INTERVAL '1 day' THEN
                    PERFORM remove_continuous_aggregate_policy('minute_15min_ohlcv');
                    PERFORM add_continuous_aggregate_policy('minute_15min_ohlcv',
                        start_offset  => INTERVAL '1 day',
                        end_offset    => INTERVAL '15 minutes',
                        schedule_interval => INTERVAL '15 minutes');
                END IF;
            END $$;
        """,
    },
    {
        "id": "039_create_daemon_heartbeat",
        "description": (
            "Create daemon_heartbeat table (slice 156 follow-up). "
            "The original CREATE was never folded into the migration "
            "chain; trading_test had it from a prior ad-hoc creation. "
            "Required by HeartbeatStore (one row per daemon identity, "
            "upserted on every beat). Idempotent — CREATE TABLE IF NOT "
            "EXISTS — so existing DBs treat this as a no-op."
        ),
        "sql": """
            CREATE TABLE IF NOT EXISTS daemon_heartbeat (
                daemon_id      TEXT NOT NULL PRIMARY KEY,
                status         TEXT NOT NULL,
                started_at     TIMESTAMPTZ NOT NULL,
                last_beat_at   TIMESTAMPTZ NOT NULL,
                current_symbol TEXT,
                cycle_count    INTEGER NOT NULL DEFAULT 0,
                pid            INTEGER,
                hostname       TEXT
            );
        """,
    },
    {
        "id": "040_drop_preferred_stock",
        "description": (
            "Remove Preferred Stock from instruments: drop CHECK constraint, "
            "delete preferred rows, re-add tightened CHECK derived from EodhdType."
        ),
        "sql": f"""
            ALTER TABLE instruments
                DROP CONSTRAINT IF EXISTS instruments_eodhd_type_check;

            DELETE FROM instruments
            WHERE eodhd_type = 'Preferred Stock';

            DO $$
            BEGIN
                IF NOT EXISTS (
                    SELECT 1 FROM pg_constraint
                    WHERE conname = 'instruments_eodhd_type_check'
                ) THEN
                    ALTER TABLE instruments
                        ADD CONSTRAINT instruments_eodhd_type_check
                        CHECK ({_eodhd_type_check_sql()});
                END IF;
            END $$;
        """,
    },
    {
        "id": "041_create_universe_members",
        "description": (
            "Create universe_members table for point-in-time index constituent "
            "tracking (slice 161). Stores daily snapshots of SP500/R2000/NASDAQ-100 "
            "membership with added_date/removed_date lifecycle columns. "
            "To revert manually: DROP TABLE universe_members;"
        ),
        "sql": """
            CREATE TABLE IF NOT EXISTS universe_members (
                universe_name TEXT NOT NULL,
                symbol        TEXT NOT NULL,
                added_date    DATE NOT NULL,
                removed_date  DATE,
                PRIMARY KEY (universe_name, symbol, added_date)
            );
            CREATE INDEX IF NOT EXISTS idx_universe_members_active
                ON universe_members (universe_name, symbol)
                WHERE removed_date IS NULL;
        """,
    },
    {
        "id": "042_enable_columnar_compression",
        "description": (
            "Enable TimescaleDB columnar compression on minute_ohlcv and "
            "daily_ohlcv (slice 160). Segmentby=symbol, orderby=time DESC. "
            "compress_after=7 days policy. Backfill-compresses all existing "
            "chunks older than 7 days. Idempotent."
        ),
        "requires_autocommit": True,
        "python_fn": _setup_and_backfill_compression,
    },
    {
        "id": "043_minute_chunk_interval_7d",
        "description": (
            "Set minute_ohlcv chunk_time_interval to MINUTE_OHLCV_CHUNK_INTERVAL "
            "(7 days, slice 166). Affects FUTURE chunks only; existing 4-hour "
            "chunks are rewritten by the slice 166 `mt data rechunk` maintenance "
            "run. Idempotent — re-applying the same interval is a no-op. "
            "To revert manually: SELECT set_chunk_time_interval('minute_ohlcv', "
            "INTERVAL '4 hours');"
        ),
        "sql": f"""
            SELECT set_chunk_time_interval('minute_ohlcv', {_minute_chunk_interval_sql()});
        """,
    },
    {
        "id": "044_minute_cagg_chunk_interval_70d",
        "description": (
            "Set chunk_time_interval to MINUTE_CAGG_CHUNK_INTERVAL (70 days, "
            "slice 163) on the four minute caggs' materialized hypertables, "
            "resolved by continuous-aggregate VIEW NAME (never mat_N literals). "
            "Affects FUTURE chunks only; the existing ~1.67-day chunks are "
            "rewritten by the `mt data caggs repair` maintenance sweep. "
            "Idempotent — re-applying the same interval is a no-op. Cold-start "
            "no-op: TimescaleDB sizes a new cagg's mat hypertable at 10x the "
            "source interval, and post-043 minute_ohlcv is 7 days -> 70 days "
            "automatic. To revert manually, per cagg: "
            "SELECT set_chunk_time_interval('minute_5min_ohlcv', "
            "INTERVAL '1 day 16 hours')."
        ),
        "sql": f"""
            DO $$
            DECLARE
                cagg TEXT;
            BEGIN
                FOREACH cagg IN ARRAY {_minute_cagg_views_sql_array()}
                LOOP
                    PERFORM set_chunk_time_interval(
                        cagg::regclass,
                        {_interval_seconds_sql(MINUTE_CAGG_CHUNK_INTERVAL)}
                    );
                END LOOP;
            END $$;
        """,
    },
    {
        "id": "045_minute_cagg_columnstore",
        "description": (
            "Enable TimescaleDB columnstore compression + policy on the four "
            "minute caggs (slice 163), by VIEW NAME (enable_columnstore + "
            "segmentby=symbol; orderby defaults to time_bucket). "
            "compress_after=MINUTE_CAGG_COMPRESS_AFTER (7 days, > the refresh "
            "policy's 1-day start_offset). Unlike migration 042, NO "
            "backfill-compress: existing wrong-interval chunks are dropped by "
            "`mt data caggs repair`, which compresses each fresh 70-day chunk "
            "behind the sweep frontier. Idempotent. To revert manually, per "
            "cagg: CALL remove_columnstore_policy('minute_5min_ohlcv'); "
            "ALTER MATERIALIZED VIEW minute_5min_ohlcv "
            "SET (timescaledb.enable_columnstore = false);"
        ),
        "requires_autocommit": True,
        "python_fn": _setup_minute_cagg_columnstore,
    },
    {
        "id": "046_create_coverage_caggs",
        "description": (
            "Create the two coverage continuous aggregates backing "
            "data_status.bars_summary (slice 167): minute_coverage over the "
            "minute_4hour_ohlcv cagg (HIERARCHICAL) and daily_coverage over "
            "raw daily_ohlcv. Both bucket at COVERAGE_BUCKET_INTERVAL (1 year), "
            "so bars_summary groups ~15k rows instead of scanning 4.4B raw "
            "minute rows. "
            "ASYMMETRY, deliberate: minute_coverage's source is a 4-hour cagg, "
            "so its first_bucket/last_bucket are truncated to the parent's "
            "4-hour bucket start; daily_coverage reads the raw hypertable, so "
            "its first_ts/last_ts are EXACT. Slice 167 D3/D7 documents this, "
            "the view doc comment states it, and the equivalence tests assert "
            "the stricter condition on the daily branch. "
            "Each view is a separate execute() call — Timescale forbids "
            "multiple continuous-aggregate DDL statements in one call."
        ),
        # Same constraint as 033/034: one CREATE MATERIALIZED VIEW per
        # execute(), outside an implicit transaction.
        "requires_autocommit": True,
        "python_fn": lambda conn: [
            conn.execute(sql)
            for sql in [
                # The bucket column is named time_bucket, matching all seven
                # pre-167 caggs. This is load-bearing, not cosmetic: slice 168's
                # _cagg_max probes max(time_bucket) by name, so a differently
                # named column makes assert_cagg_fresh fail its probe and report
                # PROBE_FAILED -- a permanently stale verdict on a healthy cagg.
                f"""
                CREATE MATERIALIZED VIEW IF NOT EXISTS {MINUTE_COVERAGE_VIEW}
                WITH (timescaledb.continuous) AS
                SELECT
                    time_bucket(
                        {_interval_seconds_sql(COVERAGE_BUCKET_INTERVAL)},
                        time_bucket
                    ) AS time_bucket,
                    symbol,
                    SUM(minute_count) AS bars,
                    MIN(time_bucket)  AS first_bucket,
                    MAX(time_bucket)  AS last_bucket
                FROM minute_4hour_ohlcv
                GROUP BY 1, symbol
                """,
                f"""
                CREATE MATERIALIZED VIEW IF NOT EXISTS {DAILY_COVERAGE_VIEW}
                WITH (timescaledb.continuous) AS
                SELECT
                    time_bucket(
                        {_interval_seconds_sql(COVERAGE_BUCKET_INTERVAL)},
                        time
                    ) AS time_bucket,
                    symbol,
                    COUNT(*)  AS bars,
                    MIN(time) AS first_bucket,
                    MAX(time) AS last_bucket
                FROM daily_ohlcv
                GROUP BY 1, symbol
                """,
            ]
        ],
    },
    {
        "id": "047_coverage_cagg_refresh_policies",
        "description": (
            "Install refresh policies for the two coverage caggs (slice 167 "
            "D4). Offsets come from constants measured against the parent "
            "policies on prod, never literals: minute_coverage's start_offset "
            "must exceed the parent minute_4hour_ohlcv policy's entire refresh "
            "window (1 day) with margin, because a too-narrow start_offset on "
            "a hierarchical cagg strands older history permanently — the exact "
            "failure slice 163 had to repair. Idempotent — policies are added "
            "inside a DO block that checks for existing jobs first, matching "
            "035/037."
        ),
        "sql": f"""
            DO $$ BEGIN
                IF NOT EXISTS (
                    SELECT 1 FROM timescaledb_information.jobs
                    WHERE hypertable_name = '{MINUTE_COVERAGE_VIEW}'
                      AND proc_name = 'policy_refresh_continuous_aggregate'
                ) THEN
                    PERFORM add_continuous_aggregate_policy(
                        '{MINUTE_COVERAGE_VIEW}',
                        start_offset =>
                            {_interval_seconds_sql(
                                MINUTE_COVERAGE_REFRESH_START_OFFSET
                            )},
                        end_offset =>
                            {_interval_seconds_sql(
                                MINUTE_COVERAGE_REFRESH_END_OFFSET
                            )},
                        schedule_interval =>
                            {_interval_seconds_sql(
                                MINUTE_COVERAGE_REFRESH_SCHEDULE_INTERVAL
                            )});
                END IF;

                IF NOT EXISTS (
                    SELECT 1 FROM timescaledb_information.jobs
                    WHERE hypertable_name = '{DAILY_COVERAGE_VIEW}'
                      AND proc_name = 'policy_refresh_continuous_aggregate'
                ) THEN
                    PERFORM add_continuous_aggregate_policy(
                        '{DAILY_COVERAGE_VIEW}',
                        start_offset =>
                            {_interval_seconds_sql(
                                DAILY_COVERAGE_REFRESH_START_OFFSET
                            )},
                        end_offset =>
                            {_interval_seconds_sql(
                                DAILY_COVERAGE_REFRESH_END_OFFSET
                            )},
                        schedule_interval =>
                            {_interval_seconds_sql(
                                DAILY_COVERAGE_REFRESH_SCHEDULE_INTERVAL
                            )});
                END IF;
            END $$;
        """,
    },
    {
        "id": "048_data_status_cagg_backed",
        "description": (
            "Rewrite data_status so bars_summary reads the coverage caggs "
            "created in 046 instead of scanning raw minute_ohlcv/daily_ohlcv "
            "per symbol (slice 167). Everything outside the bars_summary CTE "
            "is byte-identical to the 028 variant — same CTEs, joins, health "
            "CASE, and output columns in the same order (D2). "
            "Branches on to_regclass the same way 028 does, so cold-start and "
            "existing DBs converge on one definition. Also attaches the D3 doc "
            "comment stating both documented bounds (bucket truncation and "
            "cagg lag) with the intervals rendered from the constants."
        ),
        "sql": f"""
            DO $$ BEGIN
                IF to_regclass('public.daily_ohlcv') IS NOT NULL THEN
                    EXECUTE '{_DATA_STATUS_VIEW_WITH_DAILY_COVERAGE}';
                ELSE
                    EXECUTE '{_DATA_STATUS_VIEW_WITHOUT_DAILY_COVERAGE}';
                END IF;

                EXECUTE 'COMMENT ON VIEW data_status IS '
                     || quote_literal('{_data_status_doc_comment()}');
            END $$;
        """,
    },
    {
        "id": "049_coverage_cagg_bucket_column_rename",
        "description": (
            "Rename the coverage caggs' bucket column yr_bucket -> time_bucket "
            "(slice 167 defect fix). Slice 168's assert_cagg_fresh probes "
            "max(time_bucket) by column NAME, so a cagg whose bucket column is "
            "named anything else fails the probe and returns PROBE_FAILED — a "
            "permanently stale verdict on a perfectly healthy cagg, which "
            "would make the D3a guard useless exactly where this slice needs "
            "it. All seven pre-167 caggs already use time_bucket; this aligns "
            "046's two with that convention. "
            "Corrective rather than folded into 046 because 046 shipped to "
            "production before the defect was found, and CREATE MATERIALIZED "
            "VIEW IF NOT EXISTS will not revise an existing cagg. Cheap: a "
            "catalog rename, no re-materialization. Idempotent — each rename "
            "is guarded on the old column still being present. data_status "
            "does not reference this column (it reads first_bucket/"
            "last_bucket), so the view needs no rebuild."
        ),
        "sql": f"""
            DO $$
            DECLARE
                cov TEXT;
            BEGIN
                FOREACH cov IN ARRAY ARRAY[
                    '{MINUTE_COVERAGE_VIEW}', '{DAILY_COVERAGE_VIEW}'
                ]
                LOOP
                    IF EXISTS (
                        SELECT 1 FROM information_schema.columns
                        WHERE table_name = cov AND column_name = 'yr_bucket'
                    ) THEN
                        EXECUTE format(
                            'ALTER MATERIALIZED VIEW %I RENAME COLUMN '
                            'yr_bucket TO time_bucket', cov
                        );
                    END IF;
                END LOOP;
            END $$;
        """,
    },
    {
        "id": "050_daily_chunk_interval_70d",
        "description": (
            "Set daily_ohlcv chunk_time_interval to DAILY_OHLCV_CHUNK_INTERVAL "
            "(70 days, slice 170). Affects FUTURE chunks only; the existing "
            "7-day chunks are rewritten by `mt data rechunk --table daily`. "
            "The 7-day interval set at creation (023) was never revisited and "
            "produced 3,371 chunks over ~34.7 M rows — the same over-chunking "
            "pathology migration 043 fixed for minute_ohlcv. 70 = 10 x 7, so "
            "existing chunks nest exactly inside the new epoch-aligned grid. "
            "Idempotent — re-applying the same interval is a no-op. Cold-start "
            "no-op: migration 023 now creates the hypertable at this interval "
            "directly. To revert manually: SELECT set_chunk_time_interval("
            "'daily_ohlcv', INTERVAL '7 days');"
        ),
        "sql": f"""
            SELECT set_chunk_time_interval(
                '{DAILY_OHLCV_TABLE}', {_daily_chunk_interval_sql()}
            );
        """,
    },
    {
        "id": "051_coverage_cagg_bucket_narrowing",
        "description": (
            "Drop and recreate both coverage caggs at the narrowed "
            f"COVERAGE_BUCKET_INTERVAL ({_interval_literal(COVERAGE_BUCKET_INTERVAL)}, "
            "slice 169), replacing 046's 1-year width. "
            "WHY A REBUILD: a cagg's time_bucket width is compiled into its view "
            "definition and TimescaleDB has no re-bucket operation, so the width "
            "cannot be ALTERed — the views must be dropped and re-materialized. "
            "WHY NARROWER: a refresh policy's window is truncated to whole "
            "buckets and only re-materializes buckets FULLY CONTAINED in it, so "
            "the open bucket is never written while open. At a 1-year width that "
            "made both hourly policies successful no-ops for 205 consecutive "
            "runs — measured on prod 2026-08-11, both caggs sat at 2025-12-26 "
            "while raw ran to 2026-08-07. Narrowing does not make the engine "
            "refresh an open bucket (nothing does); it bounds how much that "
            "limitation can hide, from up to a year to one bucket width. "
            "ORDERING IS MANDATORY: data_status depends on both caggs, so it is "
            "dropped FIRST and re-installed LAST from 048's unchanged builder. "
            "CASCADE is forbidden — it would silently drop data_status and break "
            "mt data status, /api/v1/status, and /api/v1/health against a "
            "missing relation. "
            "Runs requires_autocommit with NO transactional rollback, so every "
            "statement is IF EXISTS / IF NOT EXISTS and re-running converges "
            "from any point. "
            "This migration creates the caggs EMPTY (WITH NO DATA); "
            "full-history materialization is a separate operational step, not "
            "part of the migration chain — a cold-start database has no history "
            "to materialize and should not pay for the machinery."
        ),
        # Same constraint as 033/034/046: one CREATE MATERIALIZED VIEW per
        # execute(), outside an implicit transaction.
        "requires_autocommit": True,
        "python_fn": lambda conn: [
            conn.execute(sql)
            for sql in [
                # (1) data_status holds a hard relation dependency on both
                # caggs (048's bars_summary CTE selects from them), so it must
                # go first. Without this the DROP below raises "cannot drop ...
                # because other objects depend on it" partway through a
                # non-transactional migration, leaving one cagg dropped and one
                # intact.
                "DROP VIEW IF EXISTS data_status",
                # (2) No CASCADE. See the description.
                f"DROP MATERIALIZED VIEW IF EXISTS {MINUTE_COVERAGE_VIEW}",
                f"DROP MATERIALIZED VIEW IF EXISTS {DAILY_COVERAGE_VIEW}",
                # Column names/types/aliases are identical to 046 (with 049's
                # time_bucket rename already applied), so every downstream query
                # binds unchanged — the payoff of 167 D2's column contract.
                # WITH NO DATA: materialization is the operational step.
                minute_coverage_sql(
                    MINUTE_COVERAGE_VIEW, GRANULARITY_SOURCE[Granularity.H4]
                ),
                f"""
                CREATE MATERIALIZED VIEW IF NOT EXISTS {DAILY_COVERAGE_VIEW}
                WITH (timescaledb.continuous) AS
                SELECT
                    time_bucket(
                        {_interval_seconds_sql(COVERAGE_BUCKET_INTERVAL)},
                        time
                    ) AS time_bucket,
                    symbol,
                    COUNT(*)  AS bars,
                    MIN(time) AS first_bucket,
                    MAX(time) AS last_bucket
                FROM daily_ohlcv
                GROUP BY 1, symbol
                WITH NO DATA
                """,
                # (3) Re-install data_status from 048's definition, unchanged,
                # and re-attach the corrected doc comment. Both are re-executed
                # here rather than rewritten: the view is a pure function of its
                # migration, so this is restoration, not revision.
                f"""
                DO $$ BEGIN
                    IF to_regclass('public.daily_ohlcv') IS NOT NULL THEN
                        EXECUTE '{_DATA_STATUS_VIEW_WITH_DAILY_COVERAGE}';
                    ELSE
                        EXECUTE '{_DATA_STATUS_VIEW_WITHOUT_DAILY_COVERAGE}';
                    END IF;

                    EXECUTE 'COMMENT ON VIEW data_status IS '
                         || quote_literal('{_data_status_doc_comment()}');
                END $$;
                """,
            ]
        ],
    },
    {
        "id": "052_coverage_cagg_refresh_policies_narrowed",
        "description": (
            "Reinstall both coverage caggs' refresh policies after 051's "
            "drop/recreate (slice 169). Dropping a cagg drops its policies with "
            "it, so this is a reinstall rather than an alteration. "
            "start_offset is re-derived at the new width (D4a): the previous "
            "750 days was FORCED by the 1-year bucket's 731-day engine floor, "
            "not independently motivated. Measured policy cost with real "
            "invalidations shows steady-state (head-only) refresh is flat across "
            "a 47x window increase — 0.058 s at 16 days vs 0.072 s at 750 — so "
            "the window is chosen for how far back a deep backfill can self-heal "
            "rather than to minimise per-run work. end_offset and "
            "schedule_interval are unchanged from 047. "
            "Also re-renders COMMENT ON VIEW data_status. 051 step (3) is the "
            "primary install path for that comment — view and comment are "
            "attached together so they can never observably disagree — and this "
            "is a belt-and-braces idempotency guard for the case where 051 "
            "already applied and 052 runs later. Both call the same function, so "
            "this is a no-op in the happy path, not a second source of truth. "
            "Idempotent: policies are added inside a DO block that checks for an "
            "existing job first, matching 047/035/037."
        ),
        "sql": f"""
            DO $$ BEGIN
                IF NOT EXISTS (
                    SELECT 1 FROM timescaledb_information.jobs
                    WHERE hypertable_name = '{MINUTE_COVERAGE_VIEW}'
                      AND proc_name = 'policy_refresh_continuous_aggregate'
                ) THEN
                    PERFORM add_continuous_aggregate_policy(
                        '{MINUTE_COVERAGE_VIEW}',
                        start_offset =>
                            {_interval_seconds_sql(
                                MINUTE_COVERAGE_REFRESH_START_OFFSET
                            )},
                        end_offset =>
                            {_interval_seconds_sql(
                                MINUTE_COVERAGE_REFRESH_END_OFFSET
                            )},
                        schedule_interval =>
                            {_interval_seconds_sql(
                                MINUTE_COVERAGE_REFRESH_SCHEDULE_INTERVAL
                            )});
                END IF;

                IF NOT EXISTS (
                    SELECT 1 FROM timescaledb_information.jobs
                    WHERE hypertable_name = '{DAILY_COVERAGE_VIEW}'
                      AND proc_name = 'policy_refresh_continuous_aggregate'
                ) THEN
                    PERFORM add_continuous_aggregate_policy(
                        '{DAILY_COVERAGE_VIEW}',
                        start_offset =>
                            {_interval_seconds_sql(
                                DAILY_COVERAGE_REFRESH_START_OFFSET
                            )},
                        end_offset =>
                            {_interval_seconds_sql(
                                DAILY_COVERAGE_REFRESH_END_OFFSET
                            )},
                        schedule_interval =>
                            {_interval_seconds_sql(
                                DAILY_COVERAGE_REFRESH_SCHEDULE_INTERVAL
                            )});
                END IF;

                EXECUTE 'COMMENT ON VIEW data_status IS '
                     || quote_literal('{_data_status_doc_comment()}');
            END $$;
        """,
    },
    {
        "id": "053_minute_cagg_refresh_offsets_from_constant",
        "description": (
            "Set every minute cagg refresh policy's start_offset to "
            "MINUTE_CAGG_REFRESH_START_OFFSET (issue #20). 037 widened 5m/15m "
            "from 2h to 1 day, but a restore replay of 035 recreated the "
            "policies at 2h after 037 had run and the forward-only ledger never "
            "re-fired it; the 5m/15m caggs then froze for 24 days with the "
            "policies reporting Success (their window never contained the "
            "nightly, hours-old bars). Guarded: alters only a policy whose "
            "start_offset differs from the constant, so it is safe to re-run "
            "and converges any ledger that replayed 035. 035 now renders the "
            "same constant, so a future replay cannot regress it."
        ),
        "sql": _MINUTE_REFRESH_OFFSETS_SQL,
    },
    {
        "id": "054_daily_monthly_refresh_window",
        "description": (
            "Widen daily_monthly_ohlcv's refresh start_offset to "
            "DAILY_MONTHLY_REFRESH_START_OFFSET (issue #20): the 90-day value "
            "left a 60-day window, narrower than two 31-day month buckets, so "
            "the policy failed with SQLSTATE 22023 on month boundaries. "
            "Guarded: alters only a policy whose start_offset differs from "
            "the constant; 035 renders the same constant."
        ),
        "sql": f"""
            DO $$
            DECLARE
                cur_start interval;
            BEGIN
                SELECT (config->>'start_offset')::interval INTO cur_start
                FROM timescaledb_information.jobs
                WHERE hypertable_name = 'daily_monthly_ohlcv'
                  AND proc_name = 'policy_refresh_continuous_aggregate';

                IF cur_start IS NOT NULL
                   AND cur_start <> {_DAILY_MONTHLY_REFRESH_START_SQL} THEN
                    PERFORM remove_continuous_aggregate_policy('daily_monthly_ohlcv');
                    PERFORM add_continuous_aggregate_policy('daily_monthly_ohlcv',
                        start_offset      => {_DAILY_MONTHLY_REFRESH_START_SQL},
                        end_offset        => INTERVAL '30 days',
                        schedule_interval => INTERVAL '1 day');
                END IF;
            END $$;
        """,
    },
    {
        "id": "056_data_status_open_gaps_and_walk_anchor",
        "description": (
            "Re-issue data_status with two changed meanings (slice 922). "
            "(1) STALE now means 'not attempted in the last recorded universe "
            "walk': last_attempt_ts NULL, or older than the newest "
            "walk_anchor_at among ended pass_runs rows of that granularity. "
            "The two fixed thresholds it replaces called every minute symbol "
            "STALE six days a week once the minute pass moved to a weekly "
            "collecting cadence, which is how a real staleness signal became "
            "noise. (2) gap_count counts OPEN gaps only (UNKNOWN, "
            "FAILED_RETRYABLE); PROVIDER_HOLE is a terminal answer and "
            "RETRY_EXHAUSTED a terminal failure already carried by "
            "has_retry_exhausted, so counting them made gap_count a number "
            "that could never reach zero. "
            "CREATE OR REPLACE: no column added, renamed, reordered or "
            "retyped, so the D2 column contract holds and no dependent object "
            "needs dropping. Branches on to_regclass exactly as 048 does."
        ),
        "sql": _DATA_STATUS_REISSUE_SQL,
    },
    {
        "id": "057_calendar_holidays_seeded_through",
        "description": (
            "Add trading_calendars.holidays_seeded_through (slice 221 D6): the "
            "last date a calendar's holidays are known for. Session extension "
            "clamps to it, so a year with unseeded holidays is never written "
            "as ordinary trading days. NYSE and NASDAQ get Dec 31 of "
            "_SEED_END_YEAR (2026), where migrations 007 and 008 stopped "
            "seeding holidays."
        ),
        "sql": _holidays_seeded_through_sql(),
    },
    {
        "id": "058_seed_cme_equity_calendar",
        "description": (
            "Seed the CME_EQUITY calendar (slice 221 D2, D5): CME Globex "
            "equity hours for ES (17:00 -> 16:00 America/Chicago, sessions "
            "dated by close), every sourced exception from 2020, and its "
            "sessions through the holiday bound via the shared extension. "
            "NYSE and NASDAQ are untouched."
        ),
        "python_fn": _seed_cme_equity_calendar,
    },
    {
        "id": "059_seed_cme_metals_calendar",
        "description": (
            "Seed the CME_METALS calendar (slice 232 TD1, TD2): CME Globex "
            "metals hours for GC (17:00 -> 16:00 America/Chicago, sessions "
            "dated by close), every sourced exception from 2020, and its "
            "sessions through the holiday bound via the shared extension. "
            "NYSE, NASDAQ and CME_EQUITY are untouched."
        ),
        "python_fn": _seed_cme_metals_calendar,
    },
    {
        "id": "060_pass_kind_tick",
        "description": (
            "Re-render pass_runs_pass_check from PassKind so it admits the "
            "tick pass (slice 234)."
        ),
        # Same shape as kalshi_007. On a fresh apply 055 already renders the
        # current enum, so this re-creates the constraint identically.
        # Production's was rendered before PassKind.TICK existed, and the enum
        # member alone changes nothing already in the database. DROP IF
        # EXISTS + ADD keeps it idempotent; the enum stays the single source.
        "sql": f"""
            ALTER TABLE pass_runs
                DROP CONSTRAINT IF EXISTS pass_runs_pass_check;
            ALTER TABLE pass_runs
                ADD CONSTRAINT pass_runs_pass_check
                CHECK ({_pass_kind_check_sql()});
        """,
    },
    {
        "id": "061_minute_cagg_weekly_refresh_window",
        "description": (
            "Widen the four minute caggs' refresh start_offset to "
            "MINUTE_CAGG_REFRESH_START_OFFSET (10 days) and their "
            "compress_after to MINUTE_CAGG_COMPRESS_AFTER (14 days). Under the "
            "weekly minute firing a Saturday pass lands the whole week, and the "
            "3-day window never materialized Monday through early Wednesday. "
            "Re-runs 053's guarded block against the new constant; "
            "compress_after must stay above it."
        ),
        "sql": _MINUTE_COMPRESS_AFTER_SQL + _MINUTE_REFRESH_OFFSETS_SQL,
    },
    {
        "id": "062_minute_ohlcv_off_tape",
        "description": (
            "Add minute_ohlcv.off_tape smallint: the OffTape bitmask of which "
            "of open/high/low/close are off-tape (slice 171). NULL = not "
            "evaluated, 0 = clean. Nullable, no default, no index, so it is a "
            "metadata-only change on the compressed hypertable."
        ),
        "sql": "ALTER TABLE minute_ohlcv ADD COLUMN IF NOT EXISTS off_tape smallint;",
    },
    {
        "id": "063_minute_eligible_rollups_next",
        "description": (
            "Create the eligible minute rollups beside the current ones (slice "
            "172): minute_{5min,15min,hourly,4hour}_ohlcv_next, whose prices "
            "and volume leave out off-tape prints, and minute_coverage_next "
            "over the 4h one. All WITH NO DATA, with the refresh and "
            "columnstore policies of their current twins and the 70-day chunk "
            "interval. Nothing reads them yet: the build is "
            "scripts/cutover_172_eligible_rollups.py and slice 173 swaps them "
            "in. Every statement is guarded, so a rerun converges."
        ),
        # One cagg DDL per execute(), outside a transaction (as 033/051).
        "requires_autocommit": True,
        "python_fn": _create_eligible_rollups_next,
    },
    {
        "id": "064_minute_eligible_rollup_swap",
        "description": (
            "Swap the eligible minute rollups in (slice 173): in one "
            "transaction minute_{5min,15min,hourly,4hour}_ohlcv and "
            "minute_coverage are renamed to _prev, their _next twins take the "
            "current names, and data_status is re-issued over the new "
            "coverage. The old rollups are then dropped. Applied in production "
            "by scripts/cutover_173_eligible_rollup_swap.py. Every step is "
            "guarded, so a rerun finishes a partial apply."
        ),
        # The drops run after the rename transaction commits.
        "requires_autocommit": True,
        "python_fn": _swap_eligible_rollups,
    },
    {
        "id": "065_instruments_name",
        "description": (
            "Add instruments.name (issue #60): the company or index name from "
            "the EODHD symbol list, written by `mt data instruments rebuild`, "
            "so /api/v1/symbols can search by name. Nullable: NULL until the "
            "next rebuild, and for a row EODHD lists without a name."
        ),
        "sql": "ALTER TABLE instruments ADD COLUMN IF NOT EXISTS name text;",
    },
    {
        "id": "066_cme_calendar_history",
        "description": (
            "Fill CME_EQUITY and CME_METALS back to CME_DATASET_START (slice "
            "301 D6): create trading_calendar_hours and "
            "trading_calendars.hours_dated, insert the sourced hours eras and "
            "pre-2020 exceptions, extend both calendars over 2010-06-06.."
            "2019-12-31 through the dated extension path, and abort unless "
            "every session dated 2020-01-01 or later is unchanged. Not "
            "idempotent; a precondition refuses a database that already has "
            "pre-2020 CME rows."
        ),
        "python_fn": _apply_cme_calendar_history,
    },
    {
        "id": "067_index_instruments_indx_symbols",
        "description": (
            "Index instruments take their {code}.INDX symbol and the US equity "
            "calendar (issue #46). Bookkeeping rows of codes no equity shares "
            "follow them; shared codes keep their rows (they are the equity's) "
            "and the index rows lose the equity's first/delisted dates. Bars are "
            "never moved: daily bars under an unshared bare code abort it. "
            "Idempotent."
        ),
        "sql": INDEX_SYMBOLS_SQL,
    },
    {
        "id": "068_nyse_session_bounds",
        "description": (
            "Extended session bounds and explicit NYSE/NASDAQ holidays (slice "
            "174, #26): add trading_sessions.extended_open_utc/"
            "extended_close_utc and trading_holidays.extended_close_time, "
            "replace both calendars' holidays with the dated 2020-2028 rows "
            "(2021-12-31 and 2020/2026-07-02 full days, 2025-01-09 closed, "
            "early closes with a 17:00 extended close), move "
            "holidays_seeded_through to 2028-12-31, rewrite every session with "
            "both extended bounds and delete the dates now closed. Gap rows "
            "over the changed dates are reconciled by "
            "scripts/cutover_174_calendar.py."
        ),
        "python_fn": _apply_nyse_session_bounds,
    },
    {
        "id": "069_daily_coverage_history_policy",
        "description": (
            "Add a second refresh policy to daily_coverage for everything older "
            "than DAILY_COVERAGE_REFRESH_START_OFFSET. The daily pass fetches "
            "each symbol's whole history and inserts old bars the provider "
            "newly publishes, which the first policy never reaches. The two "
            "windows meet exactly: TimescaleDB rejects overlapping policies. "
            "Idempotent: the history policy is the one with no start_offset."
        ),
        "sql": f"""
            DO $$ BEGIN
                IF NOT EXISTS (
                    SELECT 1 FROM timescaledb_information.jobs
                    WHERE hypertable_name = '{DAILY_COVERAGE_VIEW}'
                      AND proc_name = 'policy_refresh_continuous_aggregate'
                      AND config->>'start_offset' IS NULL
                ) THEN
                    PERFORM add_continuous_aggregate_policy(
                        '{DAILY_COVERAGE_VIEW}',
                        start_offset => NULL,
                        end_offset =>
                            {_interval_seconds_sql(
                                DAILY_COVERAGE_REFRESH_START_OFFSET
                            )},
                        schedule_interval =>
                            {_interval_seconds_sql(
                                DAILY_COVERAGE_REFRESH_SCHEDULE_INTERVAL
                            )});
                END IF;
            END $$;
        """,
    },
    {
        "id": "070_rename_symbol_in_rollups",
        "description": (
            "Create rename_symbol_in_rollups (slice 176 D4): a SECURITY DEFINER "
            "function that renames a symbol in the stored tables of the nine "
            "symbol-keyed rollup and coverage views, so a reused ticker's data "
            "can move to its _old symbol without a refresh and without the "
            "application role writing those tables. EXECUTE goes to the "
            "application role only."
        ),
        "sql": rename_symbol_in_rollups_sql(APP_ROLE),
    },
    {
        "id": "071_rollup_refresh_pending",
        "description": (
            "Create rollup_refresh_pending (slice 176 D4): the rollup buckets "
            "that held both a moved ticker's old and new company when "
            "rename_symbol_in_rollups ran. Only a refresh of the bucket "
            "separates them; a row is deleted once the view has a row for "
            "new_symbol at bucket_start."
        ),
        "sql": """
            CREATE TABLE IF NOT EXISTS rollup_refresh_pending (
                view_name    TEXT        NOT NULL,
                bucket_start TIMESTAMPTZ NOT NULL,
                bucket_end   TIMESTAMPTZ NOT NULL,
                old_symbol   TEXT        NOT NULL,
                new_symbol   TEXT        NOT NULL,
                recorded_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
                PRIMARY KEY (view_name, bucket_start, new_symbol)
            );
        """,
    },
    {
        "id": "072_pass_kind_symbols",
        "description": (
            "Re-render pass_runs_pass_check from PassKind so it admits the "
            "symbols pass (slice 176): the daily symbol-list update."
        ),
        # Same shape as 060: a fresh apply already renders the current enum;
        # production's was rendered before PassKind.SYMBOLS existed.
        "sql": f"""
            ALTER TABLE pass_runs
                DROP CONSTRAINT IF EXISTS pass_runs_pass_check;
            ALTER TABLE pass_runs
                ADD CONSTRAINT pass_runs_pass_check
                CHECK ({_pass_kind_check_sql()});
        """,
    },
    {
        "id": "073_minute_ohlcv_provider",
        "description": (
            "Add minute_ohlcv.provider text NOT NULL: which provider a bar came "
            "from (slice 179 D1). TimescaleDB refuses a NOT NULL column without "
            "a default on a compressed hypertable, so the column is added with "
            "the only provider so far as its default, which also labels every "
            "existing row. The default is then dropped, so that a writer that "
            "names no provider fails instead of being recorded as that one. "
            "Idempotent."
        ),
        "sql": f"""
            ALTER TABLE minute_ohlcv
                ADD COLUMN IF NOT EXISTS provider text NOT NULL
                DEFAULT '{MinuteProviderName.EODHD.value}';
            ALTER TABLE minute_ohlcv ALTER COLUMN provider DROP DEFAULT;
        """,
    },
    {
        "id": "074_minute_session_loads",
        "description": (
            "Create minute_session_loads, the ledger of sessions whose minute "
            "bars were built from Alpaca's trades, and the unlogged staging "
            "tables minute_stage_bars and minute_stage_symbols (slice 180 D4). "
            "Reissue data_status so that the minute row of an index or a "
            "delisted symbol is never STALE (D10): the minute pass does not "
            "load them. Its columns do not change. Add the job that refreshes "
            "the rollups over the sessions the ledger lists (D9)."
        ),
        "sql": minute_session_loads_sql()
        + minute_rollup_refresh_sql()
        + _data_status_reissue_sql(
            _DATA_STATUS_VIEW_WITH_DAILY_NEVER_DUE,
            _DATA_STATUS_VIEW_WITHOUT_DAILY_NEVER_DUE,
        ),
    },
    {
        "id": "075_daily_quarterly_refresh_window",
        "description": (
            "Widen daily_quarterly_ohlcv's refresh start_offset to "
            "DAILY_QUARTERLY_REFRESH_START_OFFSET (issue #103): the 270-day "
            "value left a 180-day window, narrower than two quarters, so the "
            "policy failed with 'refresh window too small' on some days near a "
            "quarter's end. Guarded: alters only a policy whose start_offset "
            "differs from the constant; 035 renders the same constant."
        ),
        "sql": f"""
            DO $$
            DECLARE
                v_job     integer;
                v_config  jsonb;
            BEGIN
                SELECT job_id, config INTO v_job, v_config
                FROM timescaledb_information.jobs
                WHERE hypertable_name = 'daily_quarterly_ohlcv'
                  AND proc_name = 'policy_refresh_continuous_aggregate';

                IF v_job IS NOT NULL
                   AND (v_config->>'start_offset')::interval
                       <> {_DAILY_QUARTERLY_REFRESH_START_SQL} THEN
                    PERFORM alter_job(v_job, config => jsonb_set(
                        v_config, '{{start_offset}}',
                        to_jsonb(({_DAILY_QUARTERLY_REFRESH_START_SQL})::text)));
                END IF;
            END $$;
        """,
    },
    {
        "id": "076_daily_rollup_history_policies",
        "description": (
            "Add a second refresh policy to daily_weekly_ohlcv, "
            "daily_monthly_ohlcv and daily_quarterly_ohlcv for everything older "
            "than the first one's start_offset (issue #109), as 069 did for "
            "daily_coverage. The nightly price check corrects daily bars of any "
            "age, and the first policies look back 21 to 365 days. The two "
            "windows meet exactly: TimescaleDB rejects overlapping policies. "
            "Idempotent: the history policy is the one with no start_offset."
        ),
        "sql": "".join(
            f"""
            DO $$ BEGIN
                IF NOT EXISTS (
                    SELECT 1 FROM timescaledb_information.jobs
                    WHERE hypertable_name = '{view}'
                      AND proc_name = 'policy_refresh_continuous_aggregate'
                      AND config->>'start_offset' IS NULL
                ) THEN
                    PERFORM add_continuous_aggregate_policy(
                        '{view}',
                        start_offset => NULL,
                        end_offset => {_interval_seconds_sql(start)},
                        schedule_interval =>
                            {_interval_seconds_sql(
                                DAILY_ROLLUP_HISTORY_SCHEDULE_INTERVAL
                            )});
                END IF;
            END $$;
            """
            for view, start in (
                ("daily_weekly_ohlcv", DAILY_WEEKLY_REFRESH_START_OFFSET),
                ("daily_monthly_ohlcv", DAILY_MONTHLY_REFRESH_START_OFFSET),
                ("daily_quarterly_ohlcv", DAILY_QUARTERLY_REFRESH_START_OFFSET),
            )
        ),
    },
    {
        "id": "077_reload_sessions_missing_auctions",
        "description": (
            "Take the sessions out of the load ledger whose closing auctions "
            "Alpaca holds only as the exchanges' official close reports (issue "
            "#88), so that the minute pass loads them again. The loader counts "
            "those reports now. Their bars stay until the new ones replace them."
        ),
        # Measured 2026-12-29: in each, Alpaca's trades fall more than 5% short of
        # daily volume for 2.8% to 9.6% of the liquid symbols; about 1% is usual.
        # The reports mend 718 of the 1,596 symbols. 2023-06-30 (4.3%) has none.
        "sql": """
            DELETE FROM minute_session_loads
            WHERE session_date IN (
                '2025-08-29', '2025-09-05', '2025-09-11',
                '2026-08-20', '2026-12-17'
            );
        """,
    },
    {
        "id": "078_reload_trade_built_sessions",
        "description": (
            "Empty the load ledger, so that the minute pass builds every session "
            "since 2023-06-20 from trades again. Off-exchange trades far from the "
            "exchanges' prices no longer set prices before the open and after the "
            "close (issue #114), and stored bars do not say which prices are "
            "theirs. The bars stay until the new ones replace them."
        ),
        "sql": """
            DELETE FROM minute_session_loads;
        """,
    },
    {
        "id": "079_reload_regular_hours_odd_lots",
        "description": (
            "Empty the load ledger once more: off-exchange odd lots far from the "
            "exchanges' prices no longer set prices in regular hours either (issue "
            "#114). The bars stay until the new ones replace them."
        ),
        "sql": """
            DELETE FROM minute_session_loads;
        """,
    },
    {
        "id": "080_session_accuracy",
        "description": (
            "Create session_accuracy, what the nightly check of each session's "
            "minute bars against daily bars, bid and ask found (issue #1)."
        ),
        "sql": session_accuracy_sql(APP_ROLE),
    },
    {
        "id": "081_daily_sources",
        "description": (
            "Create daily_session_reads, the sessions whose stock bars were read, "
            "name Polygon as the provider of every stock's daily state row, delete "
            "the daily rows without an instrument, and allow one daily row per "
            "symbol (slice 195 D2)."
        ),
        "sql": daily_sources_sql(APP_ROLE, DAILY_REFRESH_TRAILING_SESSIONS),
    },
    {
        "id": "082_index_sources",
        "description": (
            "Add instruments.close_only_from, the day from which an index has only "
            "a close, and the instruments of the 12 breadth series calculated here "
            "(slice 195 D5, D6)."
        ),
        "sql": INDEX_SOURCES_SQL,
    },
]
