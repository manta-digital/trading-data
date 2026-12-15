"""SQL for ``rename_symbol_in_rollups`` (slice 176 D4, migration 070).

When a reused ticker's stored data moves to its ``_old`` symbol, the rollups'
stored tables must follow. Refreshing them would rebuild most of the minute
history; every rollup row is keyed by bucket and symbol and the new symbol has
no rows, so renaming the stored rows gives exactly what a refresh would.

The application role cannot write those tables and the daily pass has no other
credential, so the rename is a ``SECURITY DEFINER`` function owned by the
migration role. Kept out of ``migrations/minute.py`` so that file does not grow.
"""

from __future__ import annotations

from datetime import timedelta
from enum import StrEnum

from manta_trading.constants import (
    COVERAGE_BUCKET_INTERVAL,
    DAILY_COVERAGE_VIEW,
    MINUTE_COVERAGE_VIEW,
    SYMBOL_KEYED_ROLLUP_VIEWS,
)

RENAME_FUNCTION = "rename_symbol_in_rollups"


class BucketKind(StrEnum):
    """How a view's rows are matched against the cutoff."""

    MINUTE = "minute"
    """A bucket is renamed when it starts before the cutoff instant."""

    DAILY = "daily"
    """A bucket is renamed when all its days are on or before the cutoff day."""


def _seconds(width: timedelta) -> str:
    return f"{int(width.total_seconds())} seconds"


#: Bucket width of each daily-kind view, as a PostgreSQL interval literal. The
#: widths are the ``time_bucket`` widths in migrations 034, 046 and 051; month
#: and quarter widths are calendar intervals, so they are not seconds.
_DAILY_KIND_WIDTHS: dict[str, str] = {
    "daily_weekly_ohlcv": "7 days",
    "daily_monthly_ohlcv": "1 month",
    "daily_quarterly_ohlcv": "3 months",
    MINUTE_COVERAGE_VIEW: _seconds(COVERAGE_BUCKET_INTERVAL),
    DAILY_COVERAGE_VIEW: _seconds(COVERAGE_BUCKET_INTERVAL),
}


def view_specs() -> tuple[tuple[str, BucketKind, str | None], ...]:
    """``(view, kind, width)`` for every view of ``SYMBOL_KEYED_ROLLUP_VIEWS``.

    A view with no entry in ``_DAILY_KIND_WIDTHS`` is a minute rollup. Raises
    when a daily-kind width names a view that is not in the list, so the two
    cannot drift apart silently.
    """
    unknown = set(_DAILY_KIND_WIDTHS) - set(SYMBOL_KEYED_ROLLUP_VIEWS)
    if unknown:
        raise ValueError(f"bucket widths for views not in the list: {sorted(unknown)}")
    return tuple(
        (view, BucketKind.DAILY, _DAILY_KIND_WIDTHS[view])
        if view in _DAILY_KIND_WIDTHS
        else (view, BucketKind.MINUTE, None)
        for view in SYMBOL_KEYED_ROLLUP_VIEWS
    )


def _values_sql() -> str:
    rows = ",\n            ".join(
        f"('{view}', '{kind}', "
        + (f"'{width}'::interval" if width else "NULL::interval")
        + ")"
        for view, kind, width in view_specs()
    )
    return f"(VALUES\n            {rows}\n        ) AS spec(view_name, kind, width)"


def rename_symbol_in_rollups_sql(app_role: str) -> str:
    """CREATE FUNCTION, REVOKE and GRANT (to ``app_role``) for migration 070.

    The caller passes ``APP_ROLE`` from ``migrations/kalshi.py``: importing it
    here would be circular (that package imports the minute migrations).
    """
    specs = _values_sql()
    return f"""
        CREATE OR REPLACE FUNCTION {RENAME_FUNCTION}(
            old_symbol text,
            new_symbol text,
            cutoff_day date,
            cutoff_instant timestamptz
        )
        RETURNS TABLE (
            view_name text,
            rows_renamed bigint,
            cutoff_bucket_start timestamptz,
            cutoff_bucket_end timestamptz
        )
        LANGUAGE plpgsql
        SECURITY DEFINER
        SET search_path = pg_catalog, pg_temp
        SET timezone = 'UTC'
        AS $fn$
        DECLARE
            spec record;
            stored_schema text;
            stored_table text;
            cutoff_ts timestamptz;
            clash boolean;
            renamed bigint;
        BEGIN
            IF old_symbol IS NULL OR new_symbol IS NULL
               OR old_symbol = new_symbol THEN
                RAISE EXCEPTION 'rename_symbol_in_rollups: need two different symbols';
            END IF;
            IF (cutoff_day IS NULL) <> (cutoff_instant IS NULL) THEN
                RAISE EXCEPTION
                    'rename_symbol_in_rollups: cutoff_day and cutoff_instant '
                    'are both set or both NULL';
            END IF;
            cutoff_ts := cutoff_day::timestamp AT TIME ZONE 'UTC';
            -- Compressed stored tables: decompression counts against this limit.
            PERFORM set_config(
                'timescaledb.max_tuples_decompressed_per_dml_transaction',
                '0', true);

            -- Pass 1: every view exists and the new symbol has no row in it.
            FOR spec IN SELECT * FROM {specs} LOOP
                SELECT ca.materialization_hypertable_schema,
                       ca.materialization_hypertable_name
                  INTO stored_schema, stored_table
                  FROM timescaledb_information.continuous_aggregates ca
                 WHERE ca.view_schema = 'public'
                   AND ca.view_name = spec.view_name;
                IF NOT FOUND THEN
                    RAISE EXCEPTION
                        'rename_symbol_in_rollups: view % does not exist',
                        spec.view_name;
                END IF;
                EXECUTE format(
                    'SELECT EXISTS (SELECT 1 FROM %I.%I WHERE symbol = $1)',
                    stored_schema, stored_table)
                  INTO clash USING new_symbol;
                IF clash THEN
                    RAISE EXCEPTION
                        'rename_symbol_in_rollups: % already has rows in %',
                        new_symbol, spec.view_name;
                END IF;
            END LOOP;

            -- Pass 2: rename in each stored table.
            FOR spec IN SELECT * FROM {specs} LOOP
                SELECT ca.materialization_hypertable_schema,
                       ca.materialization_hypertable_name
                  INTO stored_schema, stored_table
                  FROM timescaledb_information.continuous_aggregates ca
                 WHERE ca.view_schema = 'public'
                   AND ca.view_name = spec.view_name;
                view_name := spec.view_name;
                cutoff_bucket_start := NULL;
                cutoff_bucket_end := NULL;

                IF cutoff_day IS NULL THEN
                    EXECUTE format(
                        'UPDATE %I.%I SET symbol = $1 WHERE symbol = $2',
                        stored_schema, stored_table)
                      USING new_symbol, old_symbol;
                ELSIF spec.kind = '{BucketKind.MINUTE}' THEN
                    EXECUTE format(
                        'UPDATE %I.%I SET symbol = $1 '
                        'WHERE symbol = $2 AND time_bucket < $3',
                        stored_schema, stored_table)
                      USING new_symbol, old_symbol, cutoff_instant;
                ELSE
                    -- All of the bucket's days are on or before the cutoff day.
                    EXECUTE format(
                        'UPDATE %I.%I SET symbol = $1 '
                        'WHERE symbol = $2 AND time_bucket + $4 <= $3',
                        stored_schema, stored_table)
                      USING new_symbol, old_symbol,
                            cutoff_ts + interval '1 day', spec.width;
                END IF;
                GET DIAGNOSTICS renamed = ROW_COUNT;
                rows_renamed := renamed;

                IF cutoff_day IS NOT NULL AND spec.kind = '{BucketKind.DAILY}' THEN
                    -- The bucket holding the cutoff day and later days stays
                    -- under old_symbol until a refresh separates the two.
                    EXECUTE format(
                        'SELECT time_bucket, time_bucket + $3 FROM %I.%I '
                        'WHERE symbol = $1 AND time_bucket <= $2 '
                        'AND time_bucket + $3 > $2 + interval ''1 day'' '
                        'LIMIT 1',
                        stored_schema, stored_table)
                      INTO cutoff_bucket_start, cutoff_bucket_end
                      USING old_symbol, cutoff_ts, spec.width;
                END IF;
                RETURN NEXT;
            END LOOP;
        END
        $fn$;

        REVOKE EXECUTE ON FUNCTION {RENAME_FUNCTION}(text, text, date, timestamptz)
            FROM PUBLIC;
        GRANT EXECUTE ON FUNCTION {RENAME_FUNCTION}(text, text, date, timestamptz)
            TO {app_role};
    """
