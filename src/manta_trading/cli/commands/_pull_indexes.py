"""``mt data pull 1d`` reads no index: refuse one that is named (slice 195 D5)."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Final

import psycopg

from manta_trading.data.universe.eodhd_classification import EodhdType

_NAMED: Final = 5
"""The refusal names this many; a list can hold hundreds."""


def index_refusal(database_url: str, symbols: Sequence[str]) -> str | None:
    """Why the run is refused, or None if ``symbols`` holds no index."""
    with psycopg.connect(database_url) as conn:
        rows = conn.execute(
            "SELECT symbol FROM instruments"
            " WHERE symbol = ANY(%s) AND eodhd_type = %s ORDER BY symbol",
            (list(symbols), str(EodhdType.INDEX)),
        ).fetchall()
    if not rows:
        return None
    indexes = [row[0] for row in rows]
    more = f" and {len(indexes) - _NAMED} more" if len(indexes) > _NAMED else ""
    return (
        f"{', '.join(indexes[:_NAMED])}{more}: pull 1d reads stocks only. The daily"
        " pass reads the source of every index whole. Nothing was read."
    )


__all__ = ["index_refusal"]
