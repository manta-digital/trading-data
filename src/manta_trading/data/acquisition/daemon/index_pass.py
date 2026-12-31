"""The index step as the daily pass calls it (slice 195 D5)."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import TYPE_CHECKING

from psycopg_pool import ConnectionPool

from manta_trading.constants import DB_BULK_SESSION
from manta_trading.data.acquisition.index_bars.index_step import run_index_step
from manta_trading.market.db_session import make_configure_connection

if TYPE_CHECKING:
    from manta_trading.api.polygon import IndexDays

type IndexStep = Callable[[Callable[[], bool], IndexDays, datetime], None]


def make_index_step_fn(database_url: str) -> IndexStep:
    """A step that stores every index of ``sources.yaml``, with its own connections."""

    def run(
        should_continue: Callable[[], bool], polygon: IndexDays, now: datetime
    ) -> None:
        with ConnectionPool(
            database_url,
            min_size=1,
            max_size=2,
            configure=make_configure_connection(DB_BULK_SESSION),
        ) as pool:
            run_index_step(pool, polygon, now=now, should_continue=should_continue)

    return run


__all__ = ["IndexStep", "make_index_step_fn"]
