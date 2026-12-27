"""Which session is loaded next (slice 180 D6, D7, D10)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

from alpaca_minutes_support import winter_window

from manta_trading.constants import (
    ALPACA_LIVE_FIRST_SESSION,
    ALPACA_MINUTE_FIRST_SESSION,
    OVERNIGHT_VOLUME_FIRST_SESSION,
)
from manta_trading.data.acquisition.alpaca_minutes.plan import (
    choose_due_sessions,
    choose_history_weeks,
    week_start,
)
from manta_trading.data.quality.minute_volume import SessionWindow


def day(text: str) -> date:
    return date.fromisoformat(text)


def windows(*sessions: str) -> list[SessionWindow]:
    days = [day(session) for session in sessions]
    before = [days[0] - timedelta(days=1), *days]
    return [
        winter_window(session, previous)
        for session, previous in zip(days, before, strict=False)
    ]


def test_the_two_ranges_meet() -> None:
    assert ALPACA_LIVE_FIRST_SESSION == OVERNIGHT_VOLUME_FIRST_SESSION
    assert day("2023-06-20") == ALPACA_MINUTE_FIRST_SESSION


def test_a_session_is_due_15_minutes_after_its_extended_close() -> None:
    tuesday = windows("2026-12-08")
    due = datetime(2026, 12, 9, 1, 15, tzinfo=UTC)

    assert choose_due_sessions(tuesday, (), due) == tuesday
    assert choose_due_sessions(tuesday, (), due - timedelta(microseconds=1)) == []


def test_due_sessions_come_newest_first_without_the_listed_and_the_history() -> None:
    week = windows("2026-12-04", "2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10")
    now = datetime(2026, 12, 10, 1, 25, tzinfo=UTC)

    due = choose_due_sessions(week, {day("2026-12-08")}, now)

    assert [window.session for window in due] == [day("2026-12-09"), day("2026-12-07")]


def test_a_week_starts_on_a_thursday() -> None:
    assert week_start(day("2026-12-02")) == day("2026-11-26")
    assert week_start(day("2026-12-03")) == day("2026-12-03")
    assert week_start(day("2026-12-09")) == day("2026-12-03")


def test_history_weeks_come_newest_first() -> None:
    weeks = choose_history_weeks(
        windows("2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04"),
        (),
    )

    assert [week.start for week in weeks] == [day("2026-12-03"), day("2026-11-26")]
    assert [window.session for window in weeks[0].windows] == [
        day("2026-12-04"),
        day("2026-12-03"),
    ]
    assert all(week.whole for week in weeks)


def test_a_week_with_other_sessions_is_not_whole() -> None:
    newest = windows("2026-12-03", "2026-12-04", "2026-12-07")
    oldest = windows("2023-06-15", "2023-06-16", "2023-06-20", "2023-06-21")
    partly_done = windows("2026-11-23", "2026-11-24", "2026-11-25")

    weeks = choose_history_weeks([*oldest, *partly_done, *newest], {day("2026-11-24")})

    assert [(week.start, week.whole) for week in weeks] == [
        (day("2026-12-03"), False),
        (day("2026-11-19"), False),
        (day("2023-06-15"), False),
    ]
    assert [[window.session for window in week.windows] for week in weeks] == [
        [day("2026-12-04"), day("2026-12-03")],
        [day("2026-11-25"), day("2026-11-23")],
        [day("2023-06-21"), day("2023-06-20")],
    ]


def test_a_finished_week_is_left_out() -> None:
    done = {day("2026-12-03"), day("2026-12-04")}

    assert choose_history_weeks(windows("2026-12-03", "2026-12-04"), done) == []
