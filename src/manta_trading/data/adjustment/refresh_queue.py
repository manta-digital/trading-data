"""Whose turn it is in a check that goes round all symbols (issues #107, #109).

The nightly pass re-reads or re-checks some symbols of each kind, so that every
symbol gets its turn about once a month. A symbol's last turn is its
``acquisition_state`` row with the kind's granularity. One without a row is new
and goes first.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Final

import psycopg

from manta_trading.data.universe.eodhd_classification import EodhdType


@dataclass(frozen=True, slots=True)
class Round:
    """One kind of check, by its key in ``acquisition_state``."""

    granularity: str
    provider: str


SPLITS: Final = Round("splits", "eodhd")
DIVIDENDS: Final = Round("dividends", "eodhd")
DAILY_PRICES: Final = Round("daily_prices", "alpaca")

_EODHD_MIXES_FORMER_HOLDERS: Final = (SPLITS, DIVIDENDS)
"""EODHD's history of an ``X_old`` is often that of the company that has ``X`` now
(issue #123). Nothing new can happen to the former one, so it has no turn."""

_FORMER_HOLDER: Final = r"_old[0-9]*$"


def read_due_symbols(
    conn: psycopg.Connection[Any], kind: Round, limit: int
) -> list[str]:
    """The ``limit`` symbols whose last turn is longest ago, new ones first."""
    rows = conn.execute(
        """
        SELECT i.symbol
        FROM (SELECT DISTINCT symbol FROM instruments WHERE eodhd_type <> %s) AS i
        LEFT JOIN acquisition_state AS a
               ON a.symbol = i.symbol AND a.granularity = %s AND a.provider = %s
        WHERE NOT (%s AND i.symbol ~ %s)
        ORDER BY a.last_attempt_ts NULLS FIRST, i.symbol
        LIMIT %s
        """,
        (
            EodhdType.INDEX,
            kind.granularity,
            kind.provider,
            kind in _EODHD_MIXES_FORMER_HOLDERS,
            _FORMER_HOLDER,
            limit,
        ),
    ).fetchall()
    return [row[0] for row in rows]


def stamp_turn(conn: psycopg.Connection[Any], kind: Round, symbols: list[str]) -> None:
    """Record that ``symbols`` had their turn now."""
    conn.execute(
        """
        INSERT INTO acquisition_state
            (symbol, granularity, provider, last_attempt_ts, updated_at)
        SELECT symbol, %s, %s, NOW(), NOW() FROM unnest(%s::text[]) AS symbol
        ON CONFLICT (symbol, granularity, provider) DO UPDATE SET
            last_attempt_ts = NOW(),
            updated_at      = NOW()
        """,
        (kind.granularity, kind.provider, symbols),
    )


__all__ = [
    "DAILY_PRICES",
    "DIVIDENDS",
    "SPLITS",
    "Round",
    "read_due_symbols",
    "stamp_turn",
]
