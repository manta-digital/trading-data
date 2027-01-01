"""SQL of migration 081: whose daily rows are whose, and which sessions were read.

Slice 195 D2. A symbol has one ``daily`` row in ``acquisition_state``, and it
names the provider the symbol's bars come from: Polygon for a stock, another
source for an index. ``daily_session_reads`` holds the sessions Polygon has
answered for; one that is missing there is owed.
"""

from __future__ import annotations

from typing import Final

from manta_trading.constants import CA_UPDATE_SENTINEL_SYMBOL
from manta_trading.data.universe.eodhd_classification import EodhdType
from manta_trading.providers.types import ProviderType

ONE_DAILY_ROW_INDEX: Final = "ux_acquisition_state_daily_symbol"


def has_stock_sql(symbol: str) -> str:
    """Condition: the SQL expression ``symbol`` names an instrument that is not
    an index."""
    return (
        "EXISTS (SELECT 1 FROM instruments AS stock"
        f" WHERE stock.symbol = {symbol}"
        f" AND stock.eodhd_type <> '{EodhdType.INDEX}')"
    )


def stock_bars_sql(session_date: str) -> str:
    """Query: the stored daily bars of the session ``session_date`` (an SQL
    expression of type date) whose instrument is not an index.

    The one definition of ``daily_session_reads.bars``: migration 081, the daily
    pass and the health row ``stock bars`` count with it.
    """
    return (
        "SELECT count(*) FROM daily_ohlcv AS bar"
        f" WHERE bar.time = ({session_date})::timestamp AT TIME ZONE 'UTC'"
        f" AND {has_stock_sql('bar.symbol')}"
    )


NAME_STOCK_ROWS_SQL: Final = f"""
    UPDATE acquisition_state AS state
    SET provider = '{ProviderType.POLYGON}', updated_at = NOW()
    WHERE state.granularity = 'daily'
      AND state.provider = '{ProviderType.EODHD}'
      AND {has_stock_sql("state.symbol")};
"""
"""Give every stock's daily row to Polygon, listed or delisted.

Part of migration 081. The cutover of stage 1 runs it by itself after an undo
gave the rows back, because the migration counts as applied by then.
"""


def _session_reads_sql(app_role: str, counted_sessions: int) -> str:
    """Create ``daily_session_reads`` and mark what is stored as answered.

    An empty database stays empty: without a stock bar there is no newest
    session, so every session is owed. A filled table is left alone.
    """
    return f"""
        CREATE TABLE IF NOT EXISTS daily_session_reads (
            session_date DATE        PRIMARY KEY,
            answered_at  TIMESTAMPTZ NOT NULL,
            bars         INTEGER
        );

        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = '{app_role}') THEN
                GRANT SELECT, INSERT, UPDATE, DELETE ON daily_session_reads
                    TO {app_role};
            END IF;
        END
        $$;

        WITH newest AS (
            SELECT session_date
            FROM trading_sessions AS session
            WHERE calendar_id = 'NYSE' AND session_date <= CURRENT_DATE
              AND ({stock_bars_sql("session.session_date")}) > 0
            ORDER BY session_date DESC
            LIMIT 1
        ), stored AS (
            SELECT session_date,
                   row_number() OVER (ORDER BY session_date DESC) AS age
            FROM trading_sessions
            WHERE calendar_id = 'NYSE'
              AND session_date <= (SELECT session_date FROM newest)
        )
        INSERT INTO daily_session_reads (session_date, answered_at, bars)
        SELECT stored.session_date, NOW(),
               CASE WHEN stored.age <= {counted_sessions}
                    THEN ({stock_bars_sql("stored.session_date")}) END
        FROM stored
        WHERE NOT EXISTS (SELECT 1 FROM daily_session_reads);
    """


_DROP_STRAY_ROWS_SQL: Final = f"""
    DELETE FROM acquisition_state AS state
    WHERE state.granularity = 'daily'
      AND state.symbol <> '{CA_UPDATE_SENTINEL_SYMBOL}'
      AND (state.provider = 'test_provider'
           OR NOT EXISTS (SELECT 1 FROM instruments AS known
                          WHERE known.symbol = state.symbol));
"""

_ONE_DAILY_ROW_SQL: Final = f"""
    CREATE UNIQUE INDEX IF NOT EXISTS {ONE_DAILY_ROW_INDEX}
        ON acquisition_state (symbol) WHERE granularity = 'daily';
"""


def daily_sources_sql(app_role: str, counted_sessions: int) -> str:
    """Migration 081. Idempotent.

    ``counted_sessions`` is how many of the newest sessions get their number of
    bars; the chunks before them are compressed, and nothing compares with them.
    """
    return "\n".join(
        (
            _session_reads_sql(app_role, counted_sessions),
            _DROP_STRAY_ROWS_SQL,
            NAME_STOCK_ROWS_SQL,
            _ONE_DAILY_ROW_SQL,
        )
    )


__all__ = [
    "NAME_STOCK_ROWS_SQL",
    "ONE_DAILY_ROW_INDEX",
    "daily_sources_sql",
    "has_stock_sql",
    "stock_bars_sql",
]
