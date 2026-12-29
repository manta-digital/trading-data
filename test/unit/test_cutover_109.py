"""What the issue #109 cutover reads from ``mt data health``."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from cutover_109_daily_prices import CHECKS, read_checks  # noqa: E402
from cutover_common import CutoverError  # noqa: E402

HEALTH = "\n".join(f"OK   {check:<26} fine" for check in CHECKS)


def test_all_lines_are_returned() -> None:
    assert len(read_checks(f"{HEALTH}\nFAIL backup /data/backup  GROWTH")) == 6


@pytest.mark.parametrize(
    ("health", "says"),
    [
        (HEALTH.replace("OK   dividends", "FAIL dividends"), "FAIL dividends"),
        (HEALTH.replace("daily prices", "other"), "no line for daily prices"),
    ],
)
def test_a_failing_or_missing_line_stops_the_cutover(health: str, says: str) -> None:
    with pytest.raises(CutoverError, match=says):
        read_checks(health)
