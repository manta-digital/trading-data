"""SQL of migration 074: the minute session ledger and its staging (slice 180 D4)."""

from __future__ import annotations

from enum import StrEnum

from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    SessionLoadStatus,
    StageResult,
)


def _values_sql(values: type[StrEnum]) -> str:
    """The enum's values for an IN list, sorted so that the text never varies."""
    return ", ".join(f"'{value}'" for value in sorted(values))


def minute_session_loads_sql() -> str:
    """Create the three tables. Idempotent.

    Both staging tables are UNLOGGED: they take over ten million rows a session,
    and a crash that empties them only makes the pull start over. Neither has a
    foreign key, which would lock ``instruments`` rows for every batch.
    """
    return f"""
        CREATE TABLE IF NOT EXISTS minute_session_loads (
            session_date         DATE        PRIMARY KEY,
            status               TEXT        NOT NULL
                CHECK (status IN ({_values_sql(SessionLoadStatus)})),
            provider             TEXT        NOT NULL,
            span_start           TIMESTAMPTZ NOT NULL,
            span_end             TIMESTAMPTZ NOT NULL,
            symbols              INTEGER     NOT NULL,
            symbols_kept         INTEGER     NOT NULL,
            bars                 BIGINT      NOT NULL,
            out_of_band_before   DOUBLE PRECISION,
            out_of_band_after    DOUBLE PRECISION,
            published_at         TIMESTAMPTZ NOT NULL,
            rollups_refreshed_at TIMESTAMPTZ,
            CHECK (span_start < span_end)
        );

        CREATE UNLOGGED TABLE IF NOT EXISTS minute_stage_bars (
            session_date  DATE           NOT NULL,
            instrument_id BIGINT         NOT NULL,
            time          TIMESTAMPTZ    NOT NULL,
            symbol        TEXT           NOT NULL,
            open          NUMERIC(12, 4) NOT NULL,
            high          NUMERIC(12, 4) NOT NULL,
            low           NUMERIC(12, 4) NOT NULL,
            close         NUMERIC(12, 4) NOT NULL,
            volume        BIGINT         NOT NULL,
            off_tape      SMALLINT       NOT NULL,
            provider      TEXT           NOT NULL,
            PRIMARY KEY (session_date, instrument_id, time)
        );

        CREATE UNLOGGED TABLE IF NOT EXISTS minute_stage_symbols (
            session_date  DATE   NOT NULL,
            instrument_id BIGINT NOT NULL,
            symbol        TEXT   NOT NULL,
            result        TEXT   NOT NULL
                CHECK (result IN ({_values_sql(StageResult)})),
            PRIMARY KEY (session_date, instrument_id)
        );
    """


__all__ = ["minute_session_loads_sql"]
