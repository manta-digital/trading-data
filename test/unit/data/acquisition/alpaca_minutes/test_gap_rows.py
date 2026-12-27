"""Cutting a gap row around published sessions (slice 180 D6)."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

from alpaca_minutes_support import winter_window

from manta_trading.data.acquisition.alpaca_minutes.gap_rows import (
    GapRow,
    Span,
    cut_row,
)

HOLIDAY = date(2026, 12, 25)
DAYS = [
    day
    for day in (date(2026, 12, 1) + timedelta(days=n) for n in range(31))
    if day.weekday() < 5 and day != HOLIDAY
]
WINDOWS = {
    day: winter_window(day, previous)
    for previous, day in zip(DAYS, DAYS[1:], strict=False)
}
SESSIONS: list[Span] = [(window.open, window.close) for window in WINDOWS.values()]


def december(day: int) -> date:
    return date(2026, 12, day)


def span(day: int) -> Span:
    window = WINDOWS[december(day)]
    return window.start, window.end


def row(first: int, last: int) -> GapRow:
    """A row as the seeder writes it, from an open to a close."""
    return GapRow(
        "ABC",
        WINDOWS[december(first)].open,
        WINDOWS[december(last)].close,
        "UNKNOWN",
        datetime(2026, 12, 5, tzinfo=UTC),
        2,
    )


def test_a_session_in_the_middle_leaves_two_rows() -> None:
    whole = row(7, 24)
    assert cut_row(whole, [span(15)], SESSIONS) == [row(7, 14), row(16, 24)]


def test_several_spans_in_any_order() -> None:
    cut = cut_row(row(7, 24), [span(23), span(8), span(9)], SESSIONS)
    assert cut == [row(7, 7), row(10, 22), row(24, 24)]


def test_a_row_inside_the_span_is_gone() -> None:
    assert cut_row(row(15, 15), [span(15)], SESSIONS) == []


def test_a_row_that_ends_or_starts_inside_the_span() -> None:
    noon = WINDOWS[december(15)].open + timedelta(hours=3)
    assert cut_row(replace(row(10, 15), end=noon), [span(15)], SESSIONS) == [
        row(10, 14)
    ]
    assert cut_row(replace(row(15, 17), start=noon), [span(15)], SESSIONS) == [
        row(16, 17)
    ]


def test_a_part_with_only_a_weekend_is_dropped() -> None:
    until_sunday = replace(row(11, 11), end=datetime(2026, 12, 13, 12, tzinfo=UTC))
    assert cut_row(until_sunday, [span(11)], SESSIONS) == []


def test_an_untouched_row_stays_as_it_is() -> None:
    whole = row(7, 10)
    assert cut_row(whole, [span(15)], SESSIONS) == [whole]
