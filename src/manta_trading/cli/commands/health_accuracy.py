"""The accuracy rows of ``mt data health``: are the stored minutes right? (issue #1)

``data/quality/accuracy.py`` measures each session in the nightly pass. Here its
newest results are judged against fixed limits, so that a slow drift cannot become
the new normal. A bad session keeps its row failing until it is loaded again or
``ACCURACY_JUDGED_SESSIONS`` newer ones have been checked.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

import psycopg

from manta_trading.cli.commands.health import HealthCheck
from manta_trading.constants import (
    ACCURACY_CHECK_WITHIN,
    ACCURACY_EXTENDED_MAX_OFF,
    ACCURACY_FAR_OFF,
    ACCURACY_JUDGED_SESSIONS,
    ACCURACY_PRICE_BAND,
    ACCURACY_PRICES_MAX_OFF,
    ACCURACY_VOLUME_MAX_OFF,
    ALPACA_LIVE_FIRST_SESSION,
    MINUTE_VOLUME_RATIO_MAX,
)
from manta_trading.data.quality.accuracy import SessionAccuracy, read_newest_results

VOLUME_CHECK = "minute volume vs Polygon"
REGULAR_CHECK = "minute prices vs daily"
EXTENDED_CHECK = "extended-hours prices"
RUN_CHECK = "accuracy check"


def check_run(waiting: Sequence[tuple[date, datetime]], now: datetime) -> HealthCheck:
    """Whether the nightly check keeps up. ``waiting``: unchecked, with load time."""
    late = [day for day, loaded in waiting if now - loaded > ACCURACY_CHECK_WITHIN]
    days = ACCURACY_CHECK_WITHIN.days
    if late:
        return HealthCheck(
            RUN_CHECK,
            False,
            f"{len(late)} sessions not checked {days} days after loading, first"
            f" {min(late)}; see the journal of mt-daily-pass.service",
        )
    return HealthCheck(RUN_CHECK, True, f"no session waits longer than {days} days")


def check_volume(results: Sequence[SessionAccuracy]) -> HealthCheck:
    """The volume of whole sessions against Polygon's daily bars."""
    return _judge(
        VOLUME_CHECK,
        results,
        lambda one: _share(one.volume_off, one.volume_symbols),
        ACCURACY_VOLUME_MAX_OFF,
        lambda one: (
            f"of {one.volume_symbols:,} liquid symbols off the daily volume by"
            f" more than {MINUTE_VOLUME_RATIO_MAX - 1:.0%}"
        ),
    )


def check_regular(results: Sequence[SessionAccuracy]) -> HealthCheck:
    """Regular-hours highs and lows against Polygon's daily bars."""
    return _judge(
        REGULAR_CHECK,
        results,
        lambda one: _share(one.price_off, one.price_symbols),
        ACCURACY_PRICES_MAX_OFF,
        lambda one: (
            f"of {one.price_symbols:,} liquid symbols off the daily high or low by"
            f" more than {ACCURACY_PRICE_BAND:.1%}"
        ),
    )


def check_extended(results: Sequence[SessionAccuracy]) -> HealthCheck:
    """Extended-hours prices against the bid and ask."""
    return _judge(
        EXTENDED_CHECK,
        results,
        lambda one: _share(one.extended_off, one.extended_bars),
        ACCURACY_EXTENDED_MAX_OFF,
        lambda one: (
            f"of {one.extended_bars:,} sampled bars more than"
            f" {ACCURACY_PRICE_BAND:.1%} outside the bid and ask,"
            f" {one.extended_far_off} more than {ACCURACY_FAR_OFF:.0%}"
        ),
    )


def _share(off: int, judged: int) -> Decimal | None:
    return Decimal(off) / judged if judged else None


def _judge(
    name: str,
    results: Sequence[SessionAccuracy],
    share: Callable[[SessionAccuracy], Decimal | None],
    limit: Decimal,
    describe: Callable[[SessionAccuracy], str],
) -> HealthCheck:
    """The worst of ``results``. One without anything to judge by fails too."""
    if not results:
        return HealthCheck(name, True, "no session is checked yet")
    for one in results:
        if share(one) is None:
            return HealthCheck(name, False, f"{one.session}: nothing to judge by")
    worst = max(results, key=lambda one: share(one) or Decimal(0))
    worst_share = share(worst) or Decimal(0)
    ok = worst_share <= limit
    detail = (
        f"worst of the last {len(results)} sessions, {worst.session}:"
        f" {worst_share:.2%} {describe(worst)} (limit {limit:.2%})"
    )
    return HealthCheck(name, ok, detail if ok else f"{detail}; {worst.examples}")


_WAITING = """
SELECT loads.session_date, loads.published_at
FROM minute_session_loads AS loads
LEFT JOIN session_accuracy AS checked USING (session_date)
WHERE loads.session_date >= %s
  AND (checked.checked_at IS NULL OR checked.checked_at < loads.published_at)
"""


def gather_accuracy(
    conn: psycopg.Connection[Any], *, now: datetime
) -> list[HealthCheck]:
    """Read and judge on ``gather``'s connection.

    History sessions may wait: a reload publishes hundreds within a day.
    """
    waiting = conn.execute(_WAITING, (ALPACA_LIVE_FIRST_SESSION,)).fetchall()
    results = read_newest_results(conn, ACCURACY_JUDGED_SESSIONS)
    return [
        check_run(waiting, now.astimezone(UTC)),
        check_volume(results),
        check_regular(results),
        check_extended(results),
    ]


__all__ = [
    "EXTENDED_CHECK",
    "REGULAR_CHECK",
    "RUN_CHECK",
    "VOLUME_CHECK",
    "check_extended",
    "check_regular",
    "check_run",
    "check_volume",
    "gather_accuracy",
]
