"""The ``splits`` row of ``mt data health`` (issue #107).

Adjusted prices are only right while the stored splits equal EODHD's. The nightly
pass re-reads every symbol's history in turn; this fails when listed symbols wait
longer than ``HEALTH_SPLITS_STALE_AFTER``, or a new one longer than
``HEALTH_SPLITS_NEW_SYMBOL_GRACE`` for its first read.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

import psycopg

from manta_trading.cli.commands.health import HealthCheck
from manta_trading.constants import (
    HEALTH_SPLITS_NEW_SYMBOL_GRACE,
    HEALTH_SPLITS_STALE_AFTER,
)
from manta_trading.data.adjustment.split_refresh import (
    SPLIT_REFRESH_GRANULARITY,
    SPLIT_REFRESH_PROVIDER,
)
from manta_trading.data.universe.eodhd_classification import EodhdType

SPLITS_CHECK = "splits"

# Listed symbols only: the refresh reads delisted ones too, but at once a month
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


def check_splits(listed: int, never_read: int, stale: int) -> HealthCheck:
    """The verdict from how many listed symbols wait for a re-read."""
    if never_read or stale:
        return HealthCheck(
            SPLITS_CHECK,
            False,
            f"split history of {never_read} listed symbols never read, of {stale} "
            f"not for {HEALTH_SPLITS_STALE_AFTER.days} days; adjusted prices of "
            "these may be wrong",
        )
    return HealthCheck(
        SPLITS_CHECK,
        True,
        f"split history of all {listed} listed symbols re-read within "
        f"{HEALTH_SPLITS_STALE_AFTER.days} days",
    )


def gather_splits(conn: psycopg.Connection[Any], now: datetime) -> HealthCheck:
    """Count the waiting symbols through ``conn`` and judge them."""
    row = conn.execute(
        _WAITING,
        {
            "new": now - HEALTH_SPLITS_NEW_SYMBOL_GRACE,
            "stale": now - HEALTH_SPLITS_STALE_AFTER,
            "granularity": SPLIT_REFRESH_GRANULARITY,
            "provider": SPLIT_REFRESH_PROVIDER,
            "index_type": EodhdType.INDEX,
        },
    ).fetchone()
    assert row is not None  # an aggregate always returns a row
    return check_splits(*row)
