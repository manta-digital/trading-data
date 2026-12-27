"""SQL of migration 074: the job that refreshes loaded sessions (slice 180 D9).

The rollups' own policies look back ten days, and the application role may not
refresh a rollup. So the loader only writes ledger rows, and this job, owned by
the migration role, refreshes what they name.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Final

from manta_trading.constants import (
    COVERAGE_BUCKET_INTERVAL,
    GRANULARITY_SOURCE,
    MINUTE_CAGG_BUCKET_WIDTH,
    MINUTE_CAGG_GRANULARITIES,
    MINUTE_COVERAGE_VIEW,
)
from manta_trading.data.acquisition.alpaca_minutes.ledger import PUBLISHED_STATUSES
from manta_trading.market.maintenance.coverage_jobs import coverage_repair_lock_key
from manta_trading.market.schema.eligible_rollups_sql import interval_seconds_sql

REFRESH_PROCEDURE: Final = "refresh_loaded_minute_sessions"

REFRESH_JOB_INTERVAL: Final = timedelta(minutes=10)
"""How often the job looks for new sessions. It is also the delay of its first run:
on the test cluster a job that starts at once collides with the setup of throwaway
databases (#96)."""

_VIEW_WIDTHS: Final[tuple[tuple[str, timedelta], ...]] = (
    *(
        (GRANULARITY_SOURCE[granularity], MINUTE_CAGG_BUCKET_WIDTH[granularity])
        for granularity in MINUTE_CAGG_GRANULARITIES
    ),
    (MINUTE_COVERAGE_VIEW, COVERAGE_BUCKET_INTERVAL),
)
"""The views in refresh order: coverage reads the four-hour rollup, so it is last."""


def minute_rollup_refresh_sql() -> str:
    """Create the procedure and its job. Idempotent.

    The procedure commits after each view, so it can have no exception handler and
    no settings of its own. Its lock belongs to the session: a job that fails ends
    its process, which releases it.
    """
    lock_key = coverage_repair_lock_key(MINUTE_COVERAGE_VIEW)
    published = ", ".join(f"'{status}'" for status in sorted(PUBLISHED_STATUSES))
    views = ", ".join(f"'{view}'" for view, _ in _VIEW_WIDTHS)
    widths = ", ".join(interval_seconds_sql(width) for _, width in _VIEW_WIDTHS)
    every = interval_seconds_sql(REFRESH_JOB_INTERVAL)
    return f"""
        CREATE OR REPLACE PROCEDURE {REFRESH_PROCEDURE}(job_id INT, config JSONB)
        LANGUAGE plpgsql AS $refresh$
        DECLARE
            views  CONSTANT TEXT[]     := ARRAY[{views}];
            widths CONSTANT INTERVAL[] := ARRAY[{widths}];
            loaded RECORD;
        BEGIN
            -- A coverage repair or rebuild has the lock, or has paused a policy.
            -- It would be undone, or undo this. The next run tries again.
            IF NOT pg_try_advisory_lock({lock_key}) THEN
                RETURN;
            END IF;
            IF EXISTS (
                SELECT 1
                FROM timescaledb_information.jobs AS policy
                WHERE policy.proc_name = 'policy_refresh_continuous_aggregate'
                  AND policy.hypertable_name = ANY(views)
                  AND NOT policy.scheduled
            ) THEN
                PERFORM pg_advisory_unlock({lock_key});
                RETURN;
            END IF;

            FOR loaded IN
                SELECT published_at
                     , min(span_start) AS span_start
                     , max(span_end)   AS span_end
                FROM minute_session_loads
                WHERE status IN ({published})
                  AND rollups_refreshed_at IS NULL
                GROUP BY published_at
                ORDER BY published_at
            LOOP
                FOR i IN 1 .. array_length(views, 1) LOOP
                    -- Only whole buckets are refreshed. The span's end is not
                    -- part of it.
                    CALL refresh_continuous_aggregate(
                        views[i]::regclass,
                        time_bucket(widths[i], loaded.span_start),
                        time_bucket(
                            widths[i], loaded.span_end - INTERVAL '1 microsecond'
                        ) + widths[i]
                    );
                    COMMIT;
                END LOOP;
                -- A session published again meanwhile has another time, and stays
                -- for the next run.
                UPDATE minute_session_loads
                SET rollups_refreshed_at = clock_timestamp()
                WHERE published_at = loaded.published_at
                  AND status IN ({published})
                  AND rollups_refreshed_at IS NULL;
                COMMIT;
            END LOOP;
            PERFORM pg_advisory_unlock({lock_key});
        END
        $refresh$;

        REVOKE ALL ON PROCEDURE {REFRESH_PROCEDURE}(INT, JSONB) FROM PUBLIC;

        DO $job$
        BEGIN
            IF NOT EXISTS (
                SELECT 1
                FROM timescaledb_information.jobs
                WHERE proc_name = '{REFRESH_PROCEDURE}'
            ) THEN
                PERFORM add_job(
                    '{REFRESH_PROCEDURE}',
                    {every},
                    initial_start => now() + {every}
                );
            END IF;
        END
        $job$;
    """


__all__ = ["REFRESH_JOB_INTERVAL", "REFRESH_PROCEDURE", "minute_rollup_refresh_sql"]
