"""Coverage cagg parity: per-window coverage totals against the source
(slice 175, issue #18).

**What is judged.** ``minute_coverage`` and ``daily_coverage`` are refreshed by
policies that look back ``*_COVERAGE_REFRESH_START_OFFSET`` (365 days). A bucket
older than that is never refreshed again, so history written or restated there
after its last refresh is never counted: it is *stranded*. The judged range
therefore runs from the bucket holding the source's first row up to the
**boundary**, the start of the first coverage bucket that begins at or after
``now - START_OFFSET``. Inside the boundary the policy re-materializes every
hour, and the freshness check judges the head.

The range is cut with ``coverage_rebuild.plan_windows``, so the windows printed
here are exactly the windows ``repair-coverage`` refreshes (D1). Per window, the
coverage side is ``SUM(bars)`` of the coverage cagg; the source side is
``COUNT(*)`` of ``daily_ohlcv`` (daily) or ``SUM(minute_count)`` of
``minute_4hour_ohlcv`` (minute). Equal totals are DONE, anything else PENDING.
Both sides are one grouped scan per family, cheap enough to run unsampled (D2).

**What is not detected.** The minute check stops at the 4h rollup, the coverage
cagg's own parent. A minute backfill older than the rollup's 10-day policy
window strands in the rollup first, and coverage built from that rollup then
matches it. That stranding is slice 163's (``caggs verify`` / ``caggs repair``).

**No mutation path.** This module only reads. The caller owns the statement
timeout (the CLI through ``_TimeoutConnection``, health through ``SET LOCAL``).
A unit test parses this file and fails on any mutating SQL keyword in a string.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any, cast

import psycopg
from psycopg.rows import dict_row

from manta_trading.constants import (
    COVERAGE_BUCKET_INTERVAL,
    COVERAGE_BUCKET_ORIGIN,
    DAILY_COVERAGE_REFRESH_START_OFFSET,
    MINUTE_COVERAGE_REFRESH_START_OFFSET,
    CaggTarget,
)
from manta_trading.market.maintenance.cagg_parity import WindowParity
from manta_trading.market.maintenance.coverage_rebuild import (
    FAMILY_TIME_COLUMN,
    REBUILD_SUBWINDOW,
    CoverageFamily,
    family_source,
    family_view,
    plan_windows,
)

SOURCE_EMPTY = "source empty"
"""Empty-case reason: the source has no rows (a fresh install)."""

NO_HISTORY = "no history older than the refresh policy window"
"""Empty-case reason: every source row is inside the policy window."""

_START_OFFSET: dict[CoverageFamily, timedelta] = {
    CoverageFamily.MINUTE: MINUTE_COVERAGE_REFRESH_START_OFFSET,
    CoverageFamily.DAILY: DAILY_COVERAGE_REFRESH_START_OFFSET,
}
"""Each family's refresh policy ``start_offset``: what bounds the judged range."""

_SOURCE_TOTAL: dict[CoverageFamily, str] = {
    CoverageFamily.DAILY: "COUNT(*)",
    CoverageFamily.MINUTE: "SUM(minute_count)",
}
"""The source-side bar total per family (design, Data Flow table)."""


@dataclass(frozen=True)
class CoverageWindow:
    """One planned window's totals, counted over ``[start, min(end, boundary))``.

    ``end`` is the planned window end, so a repair refreshes
    ``SubWindow(start, end)`` exactly as planned.
    """

    start: datetime
    end: datetime
    coverage_bars: int
    source_bars: int

    @property
    def shortfall(self) -> int:
        """Bars the source holds that the coverage cagg does not count."""
        return self.source_bars - self.coverage_bars

    @property
    def status(self) -> WindowParity:
        if self.coverage_bars == self.source_bars:
            return WindowParity.DONE
        return WindowParity.PENDING


@dataclass(frozen=True)
class CoverageParity:
    """The parity verdict for one coverage family."""

    family: CoverageFamily
    view_name: str
    source: str
    boundary: datetime
    judged_start: datetime | None
    windows: list[CoverageWindow]
    pending: list[CoverageWindow]
    empty_reason: str | None

    @property
    def ok(self) -> bool:
        return not self.pending


def coverage_boundary(family: CoverageFamily, now: datetime) -> datetime:
    """Start of the first coverage bucket beginning at or after
    ``now - START_OFFSET`` for ``family``, on the ``COVERAGE_BUCKET_ORIGIN`` grid.

    UTC arithmetic: a timedelta added in a DST-observing zone drifts off the grid.
    """
    edge = now.astimezone(UTC) - _START_OFFSET[family]
    steps = -((COVERAGE_BUCKET_ORIGIN - edge) // COVERAGE_BUCKET_INTERVAL)
    return COVERAGE_BUCKET_ORIGIN + steps * COVERAGE_BUCKET_INTERVAL


def _fetch_all(
    conn: psycopg.Connection[Any], sql: str, params: dict[str, object] | None = None
) -> list[dict[str, Any]]:
    # Own dict_row cursor: health passes its tuple-row connection.
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(sql, params)  # type: ignore[arg-type]
        return cur.fetchall()


def _first_source_time(
    conn: psycopg.Connection[Any], source: str, column: str
) -> datetime | None:
    rows = _fetch_all(conn, f"SELECT min({column}) AS lo FROM {source}")  # noqa: S608
    return cast("datetime | None", rows[0]["lo"]) if rows else None


def _bucket_totals(
    conn: psycopg.Connection[Any],
    relation: str,
    column: str,
    total: str,
    lo: datetime,
    hi: datetime,
) -> dict[datetime, int]:
    """``total`` per coverage bucket of ``relation`` over ``[lo, hi)``, one scan."""
    rows = _fetch_all(
        conn,
        f"SELECT time_bucket(%(width)s::interval, {column}, "  # noqa: S608
        f"origin => %(origin)s::timestamptz) AS bucket, {total} AS n "
        f"FROM {relation} WHERE {column} >= %(lo)s AND {column} < %(hi)s "
        "GROUP BY 1",
        {
            "width": COVERAGE_BUCKET_INTERVAL,
            "origin": COVERAGE_BUCKET_ORIGIN,
            "lo": lo,
            "hi": hi,
        },
    )
    return {cast("datetime", r["bucket"]): int(r["n"] or 0) for r in rows}


def _sum_window(totals: dict[datetime, int], start: datetime, end: datetime) -> int:
    return sum(n for bucket, n in totals.items() if start <= bucket < end)


def compute_coverage_parity(
    conn: psycopg.Connection[Any],
    family: CoverageFamily,
    target: CaggTarget = CaggTarget.CURRENT,
    *,
    now: Callable[[], datetime] | None = None,
) -> CoverageParity:
    """Per-window coverage totals against the source over the judged range.

    Args:
        conn: Any connection; queries run on their own ``dict_row`` cursors.
            The caller owns the statement timeout.
        family: Which coverage cagg to judge.
        target: ``next`` exists only on databases before migration 064.
        now: Clock seam for tests.
    """
    clock = now or (lambda: datetime.now(tz=UTC))
    view_name = family_view(family, target)
    source = family_source(family, target)
    column = FAMILY_TIME_COLUMN[family]
    boundary = coverage_boundary(family, clock())

    def verdict(
        judged_start: datetime | None,
        windows: list[CoverageWindow],
        reason: str | None,
    ) -> CoverageParity:
        return CoverageParity(
            family=family,
            view_name=view_name,
            source=source,
            boundary=boundary,
            judged_start=judged_start,
            windows=windows,
            pending=[w for w in windows if w.status is WindowParity.PENDING],
            empty_reason=reason,
        )

    first_time = _first_source_time(conn, source, column)
    if first_time is None:
        return verdict(None, [], SOURCE_EMPTY)
    if first_time >= boundary:
        return verdict(None, [], NO_HISTORY)

    planned = plan_windows(first_time, boundary, REBUILD_SUBWINDOW)
    judged_start = planned[0].start
    coverage = _bucket_totals(
        conn, view_name, "time_bucket", "SUM(bars)", judged_start, boundary
    )
    source_totals = _bucket_totals(
        conn, source, column, _SOURCE_TOTAL[family], judged_start, boundary
    )
    windows = [
        CoverageWindow(
            start=w.start,
            end=w.end,
            coverage_bars=_sum_window(coverage, w.start, min(w.end, boundary)),
            source_bars=_sum_window(source_totals, w.start, min(w.end, boundary)),
        )
        for w in planned
    ]
    return verdict(judged_start, windows, None)


__all__ = [
    "NO_HISTORY",
    "SOURCE_EMPTY",
    "CoverageParity",
    "CoverageWindow",
    "compute_coverage_parity",
    "coverage_boundary",
]
