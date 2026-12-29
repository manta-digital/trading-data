"""The ``splits``, ``dividends`` and ``daily prices`` rows of ``mt data health``.

The nightly pass takes every symbol in turn: it re-reads its split and dividend
histories (issues #107, #109) and holds its daily bars against the traded prices.
Adjusted prices are only right while that goes on. A row fails when listed symbols
wait longer than ``HEALTH_ROUND_STALE_AFTER`` for their turn, or a new one longer
than ``HEALTH_ROUND_NEW_SYMBOL_GRACE`` for its first.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Final

import psycopg

from manta_trading.cli.commands.health import HealthCheck
from manta_trading.constants import (
    HEALTH_ROUND_NEW_SYMBOL_GRACE,
    HEALTH_ROUND_STALE_AFTER,
)
from manta_trading.data.adjustment.refresh_queue import (
    DAILY_PRICES,
    DIVIDENDS,
    SPLITS,
    Round,
)
from manta_trading.data.universe.eodhd_classification import EodhdType

ROUND_CHECKS: Final[dict[str, Round]] = {
    "splits": SPLITS,
    "dividends": DIVIDENDS,
    "daily prices": DAILY_PRICES,
}

# Listed symbols only: the rounds take delisted ones too, but at once a month
# for all, a late delisted symbol is no reason to alarm.
_WAITING = """
SELECT count(*)
     , count(*) FILTER (WHERE a.last_attempt_ts IS NULL AND i.created_at < %(new)s)
     , count(*) FILTER (WHERE a.last_attempt_ts < %(stale)s)
FROM (
    SELECT symbol, min(created_at) AS created_at
    FROM instruments
    WHERE eodhd_type <> %(index_type)s
      AND delisted_date IS NULL
      AND NOT delisted_at_eodhd
    GROUP BY symbol
) AS i
LEFT JOIN acquisition_state AS a
       ON a.symbol = i.symbol AND a.granularity = %(granularity)s
      AND a.provider = %(provider)s
"""


def check_round(name: str, listed: int, never: int, stale: int) -> HealthCheck:
    """The verdict from how many listed symbols wait for their turn."""
    days = HEALTH_ROUND_STALE_AFTER.days
    if never or stale:
        return HealthCheck(
            name,
            False,
            f"{never} listed symbols never checked, {stale} not for {days} days; "
            "adjusted prices of these may be wrong",
        )
    return HealthCheck(
        name, True, f"all {listed} listed symbols checked within {days} days"
    )


def gather_rounds(conn: psycopg.Connection[Any], now: datetime) -> list[HealthCheck]:
    """Count the waiting symbols of each round through ``conn`` and judge them."""
    checks: list[HealthCheck] = []
    for name, kind in ROUND_CHECKS.items():
        row = conn.execute(
            _WAITING,
            {
                "new": now - HEALTH_ROUND_NEW_SYMBOL_GRACE,
                "stale": now - HEALTH_ROUND_STALE_AFTER,
                "granularity": kind.granularity,
                "provider": kind.provider,
                "index_type": EodhdType.INDEX,
            },
        ).fetchone()
        assert row is not None  # an aggregate always returns a row
        checks.append(check_round(name, *row))
    return checks
