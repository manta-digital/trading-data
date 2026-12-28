"""What the issue #103 cutover reads from ``mt data health``."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from cutover_103_quarterly_window import check_quarterly  # noqa: E402
from cutover_common import CutoverError  # noqa: E402

# Lines as printed on 2026-12-27; the long ones are wrapped.
OK = """OK   cagg daily_monthly_ohlcv     daily_monthly_ohlcv: fresh (lag=26 days)
OK   cagg daily_quarterly_ohlcv   daily_quarterly_ohlcv: fresh (lag=92 days,
0:00:00, threshold=184 days, 0:00:00)
FAIL backup /data/backup          GROWTH-ANOMALY since
"""
STALE = """FAIL cagg daily_quarterly_ohlcv   daily_quarterly_ohlcv: STALE (lag=92 days,
0:00:00, threshold=184 days, 0:00:00, job_id=1127, signals=['LAST_RUN_FAILED'])
"""


def test_other_failures_do_not_count() -> None:
    assert check_quarterly(OK).startswith("OK   cagg daily_quarterly_ohlcv")


@pytest.mark.parametrize(("health", "says"), [(STALE, "STALE"), ("", "no line")])
def test_a_stale_or_missing_line_fails(health: str, says: str) -> None:
    with pytest.raises(CutoverError, match=says):
        check_quarterly(health)
