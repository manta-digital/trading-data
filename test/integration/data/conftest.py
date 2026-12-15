"""Fixtures for the symbol-move tests (slice 176)."""

from __future__ import annotations

import psycopg
import pytest
from rollup_move_support import (
    DAILY_END,
    DAILY_START,
    MovedTicker,
    compress_everything,
    minute_times,
    refresh_all_views,
    seed_bars,
    seed_instrument,
    seed_state_and_gaps,
    weekdays,
)


@pytest.fixture
def moved_ticker(provisioned_roles: tuple[str, str], symbol_prefix: str) -> MovedTicker:
    """``old`` holds bars in both tables, an instrument row, fetch state and
    gaps; every rollup is refreshed and everything is compressed. The app role
    gets ``EXECUTE`` on the rollup rename, which the migration grants only to
    ``trading_app`` (roles are cluster-wide; the suite never uses it)."""
    db_url, app_role = provisioned_roles
    old, new = f"{symbol_prefix}X", f"{symbol_prefix}T"
    with psycopg.connect(db_url, autocommit=True) as admin:
        admin.execute(
            "GRANT EXECUTE ON FUNCTION "
            f'rename_symbol_in_rollups(text, text, date, timestamptz) TO "{app_role}"'
        )
        seed_instrument(admin, old)
        seed_bars(admin, old, weekdays(DAILY_START, DAILY_END), minute_times())
        seed_state_and_gaps(admin, old)
        refresh_all_views(admin)
        compress_everything(admin)
    return MovedTicker(db_url=db_url, old=old, new=new)
