"""The minute restore's reports (slice 179)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import Any

from script_loader import load_script

from manta_trading.data.quality.minute_volume import SessionVerdict, VolumeStatus

report: Any = load_script("cutover_179_report")

DAY = date(2026, 12, 27)


def judged(session: date, status: VolumeStatus, above: int = 0, median: str = "1.00"):
    if status in (VolumeStatus.NO_DAILY_BARS, VolumeStatus.NO_MINUTE_BARS):
        return report.JudgedSession(session, SessionVerdict(status))
    verdict = SessionVerdict(
        status, with_bars=1_000, above=above, median_ratio=Decimal(median)
    )
    return report.JudgedSession(session, verdict)


SESSIONS = [
    judged(date(2022, 1, 3), VolumeStatus.OUT_OF_BAND, 400, "0.91"),
    judged(date(2022, 1, 4), VolumeStatus.IN_BAND, 100, "0.99"),
    judged(date(2022, 1, 5), VolumeStatus.TOO_FEW_SYMBOLS, 9, "7.00"),
    judged(date(2023, 8, 1), VolumeStatus.OUT_OF_BAND, 791, "1.13"),
]


def test_the_summary_counts_each_year() -> None:
    summary = report.volume_summary(SESSIONS)
    assert "sessions 2022-01-03 to 2023-08-01" in summary
    assert "1 of 4 sessions pass" in summary
    rows = [line for line in summary.splitlines() if line.startswith("| 20")]
    # The session with too few symbols fails, and is no part of the ranges.
    assert rows == [
        "| 2022 | 3 | 1 | 2 | 0.91 to 0.99 | 10.0% to 40.0% |",
        "| 2023 | 1 | 0 | 1 | 1.13 to 1.13 | 79.1% to 79.1% |",
    ]


def test_a_year_without_a_judged_session_has_no_range() -> None:
    summary = report.volume_summary(
        [judged(date(2022, 1, 3), VolumeStatus.NO_MINUTE_BARS)]
    )
    assert "| 2022 | 1 | 0 | 1 | none | none |" in summary


def test_the_note_holds_the_summary_and_a_line_per_session() -> None:
    note = report.volume_note(SESSIONS, DAY)
    assert note.startswith("---\ndocType: notes\n")
    assert "dateCreated: 20261227" in note
    assert report.volume_summary(SESSIONS) in note
    lines = [line for line in note.splitlines() if line.startswith(("OK  ", "FAIL"))]
    assert [line[:15] for line in lines] == [
        "FAIL 2022-01-03",
        "OK   2022-01-04",
        "FAIL 2022-01-05",
        "FAIL 2023-08-01",
    ]


def test_the_cutover_note_shows_what_each_step_saw() -> None:
    steps = [
        SimpleNamespace(title="map", outcome="PASS", seen=["133 renames"]),
        SimpleNamespace(title="load", outcome="FAIL", seen=["FAIL: one week"]),
    ]
    note = report.cutover_note("v0.33.0", "abc123def456789", False, steps, DAY)
    assert note.startswith("---\n")
    assert "Release v0.33.0 (abc123def456): FAIL." in note
    assert note.endswith(
        "- **map**: PASS\n  - 133 renames\n- **load**: FAIL\n  - FAIL: one week\n"
    )
