"""SQL of migration 082: what the indexes' own sources need (slice 195 D5, D6).

``instruments.close_only_from`` is the first day from which an index has only a
close; open, high and low equal it from then on. The breadth series are calculated
here and get instruments of their own, because EODHD counts another set of stocks.
"""

from __future__ import annotations

from typing import Final

from manta_trading.data.universe.eodhd_classification import EodhdType

BREADTH_VENUE: Final = "CALC"

BREADTH_SYMBOLS: Final = {
    f"{code}.{BREADTH_VENUE}": f"{exchange} {what}, calculated"
    for exchange, codes in (
        ("NYSE", ("ADVN", "DECN", "UNCN", "AVVN", "DVCN", "TRIN")),
        ("NASDAQ", ("ADVQ", "DECQ", "UNCQ", "AVVQ", "DVCQ", "TRINQ")),
    )
    for code, what in zip(
        codes,
        (
            "advancing stocks",
            "declining stocks",
            "unchanged stocks",
            "advancing volume (million shares)",
            "declining volume (million shares)",
            "Arms index (TRIN)",
        ),
        strict=True,
    )
}
"""Each breadth series and its name. The codes are EODHD's."""

_ROWS: Final = ",\n        ".join(
    f"('{symbol}', '{name}')" for symbol, name in BREADTH_SYMBOLS.items()
)

INDEX_SOURCES_SQL: Final = f"""
    ALTER TABLE instruments ADD COLUMN IF NOT EXISTS close_only_from DATE;
    COMMENT ON COLUMN instruments.close_only_from IS
        'From this day on open, high and low equal the close';

    INSERT INTO instruments (
        canonical_id, symbol, name, asset_class, venue, currency,
        trading_calendar_id, eodhd_type, eodhd_exchange
    )
    SELECT symbol, symbol, name, 'index', '{BREADTH_VENUE}', 'USD', 'NYSE',
           '{EodhdType.INDEX}', '{BREADTH_VENUE}'
    FROM (VALUES
        {_ROWS}
    ) AS breadth(symbol, name)
    ON CONFLICT (canonical_id) DO NOTHING;
"""
"""Migration 082. Idempotent; a breadth row that is there is left as it is."""

__all__ = ["BREADTH_SYMBOLS", "BREADTH_VENUE", "INDEX_SOURCES_SQL"]
