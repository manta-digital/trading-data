"""Which provider a symbol's ``daily`` row in ``acquisition_state`` names.

Slice 195 D2. A symbol has one such row (migration 081); the provider says where
its daily bars come from.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from manta_trading.data.acquisition.index_bars.sources import index_sources
from manta_trading.data.universe.eodhd_classification import EodhdType
from manta_trading.providers.types import ProviderType

if TYPE_CHECKING:
    import psycopg


def daily_provider(conn: psycopg.Connection[Any], symbol: str) -> str:
    """Polygon for a stock; ``sources.yaml`` says it for an index.

    Raises:
        LookupError: If no instrument has the symbol. A row without one would
            make a later listing look as if its history had been read. Also for an
            index that ``sources.yaml`` does not name: nobody reads its bars.
    """
    row = conn.execute(
        "SELECT bool_or(eodhd_type <> %s) FROM instruments WHERE symbol = %s",
        (str(EodhdType.INDEX), symbol),
    ).fetchone()
    if row is None or row[0] is None:
        raise LookupError(f"no instrument has the symbol {symbol}")
    if row[0]:
        return str(ProviderType.POLYGON)
    source = index_sources().get(symbol)
    if source is None:
        raise LookupError(f"sources.yaml names no source for the index {symbol}")
    return str(source.provider)


__all__ = ["daily_provider"]
