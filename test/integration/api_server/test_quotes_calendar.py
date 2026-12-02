"""The calendar facts ``expected_session_date`` rests on (slice 191 D8).

- One calendar: NYSE and NASDAQ sessions are identical, and every equity is
  assigned one of them, so the NYSE lookup speaks for every quoted symbol.
- The allowance guard: ``DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS`` lands after
  the daily pass that stores a session (plus an hour) and before its retry, so
  a missed pass shows as "behind" instead of hiding until the retry.

Bounds are not repeated here: ``test_migration_nyse_session_bounds.py`` owns them.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import psycopg
from quote_support.seed import PREFIX, seed_instrument

from manta_trading.constants import (
    DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS,
    DAILY_PASS_FIRING_TIMES_UTC,
    US_EQUITY_CALENDAR_ID,
    AssetClass,
)
from manta_trading.market.schema.nyse_calendar_history import US_EQUITY_CALENDAR_IDS

_SESSIONS_ONLY_IN_ONE = """
    (SELECT session_date, session_open_utc, session_close_utc
     FROM trading_sessions WHERE calendar_id = %(a)s
     EXCEPT
     SELECT session_date, session_open_utc, session_close_utc
     FROM trading_sessions WHERE calendar_id = %(b)s)
    UNION ALL
    (SELECT session_date, session_open_utc, session_close_utc
     FROM trading_sessions WHERE calendar_id = %(b)s
     EXCEPT
     SELECT session_date, session_open_utc, session_close_utc
     FROM trading_sessions WHERE calendar_id = %(a)s)
"""


def test_us_equity_calendars_are_one_calendar(migrated_db: str) -> None:
    first, second = US_EQUITY_CALENDAR_IDS
    with psycopg.connect(migrated_db) as conn:
        for symbol in (f"{PREFIX}A", f"{PREFIX}B"):
            seed_instrument(conn, symbol)
        counts = conn.execute(
            "SELECT count(*) FROM trading_sessions WHERE calendar_id = ANY(%s) "
            "GROUP BY calendar_id",
            (list(US_EQUITY_CALENDAR_IDS),),
        ).fetchall()
        differing = conn.execute(
            _SESSIONS_ONLY_IN_ONE, {"a": first, "b": second}
        ).fetchall()
        equities = conn.execute(
            "SELECT count(*) FROM instruments WHERE asset_class = %s",
            (AssetClass.EQUITY,),
        ).fetchone()
        # The explicit IS NULL arm: a NULL calendar fails, never slips past ANY.
        stray = conn.execute(
            "SELECT symbol, trading_calendar_id FROM instruments "
            "WHERE asset_class = %s "
            "AND (trading_calendar_id IS NULL OR NOT trading_calendar_id = ANY(%s))",
            (AssetClass.EQUITY, list(US_EQUITY_CALENDAR_IDS)),
        ).fetchall()
    assert len(counts) == 2 and counts[0][0] > 0
    assert differing == []
    assert equities is not None and equities[0] >= 2
    assert stray == []


def _firings_after(close: datetime, count: int) -> list[datetime]:
    """The next ``count`` daily-pass firings strictly after ``close``."""
    found: list[datetime] = []
    day = close.date()
    while len(found) < count:
        found += sorted(
            at
            for at in (
                datetime.combine(day, t, tzinfo=UTC)
                for t in DAILY_PASS_FIRING_TIMES_UTC
            )
            if at > close
        )
        day += timedelta(days=1)
    return found[:count]


def test_allowance_falls_after_the_pass_and_before_its_retry(migrated_db: str) -> None:
    allowance = timedelta(hours=DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS)
    with psycopg.connect(migrated_db) as conn:
        closes = [
            row[0].astimezone(UTC)
            for row in conn.execute(
                "SELECT session_close_utc FROM trading_sessions WHERE calendar_id = %s",
                (US_EQUITY_CALENDAR_ID,),
            ).fetchall()
        ]
    assert closes
    too_early = []
    too_late = []
    for close in closes:
        first, second = _firings_after(close, 2)
        if close + allowance < first + timedelta(hours=1):
            too_early.append(close)
        if close + allowance >= second:
            too_late.append(close)
    assert too_early == []
    assert too_late == []
