"""Unit tests for minute_coverage (slice 162 coverage-aware minute seeding).

Uses a mocked psycopg connection; no live DB required. Mocks the DB I/O
boundary (cursor execute/fetchall, patched clamp/session helpers) and tests
the diff/grouping logic with real data.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from datetime import date, datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import pytest

from manta_trading.data.gaps.compute_missing_ranges import fetch_session_bounds
from manta_trading.data.gaps.minute_coverage import (
    compute_missing_minute_sessions,
)

UTC = timezone.utc


def _dt(y: int, m: int, d: int, h: int = 14, mi: int = 30) -> datetime:
    return datetime(y, m, d, h, mi, 0, tzinfo=UTC)


# ---------------------------------------------------------------------------
# compute_missing_minute_sessions
# ---------------------------------------------------------------------------


# Real trading_sessions values in both DST regimes (slice 921 SC1). The close
# must be READ, never computed as open + a fixed offset: EST and EDT sessions
# differ in UTC, and an early close differs in span.
_REGULAR_SPAN = timedelta(minutes=390)


def _closes_for(sessions: list[datetime]) -> dict[datetime, datetime]:
    """Default open→close mapping: a regular 6.5-hour session per open."""
    return {s: s + _REGULAR_SPAN for s in sessions}


def _patched_run(
    *,
    lifecycle_from: datetime,
    lifecycle_to: datetime,
    sessions: list[datetime],
    coverage_index: dict[str, set[date]],
    symbol: str = "AAPL",
    session_closes: dict[datetime, datetime] | None = None,
    terminal_rows: list[tuple[datetime, datetime]] | None = None,
):
    conn = MagicMock()
    closes = _closes_for(sessions) if session_closes is None else session_closes
    with (
        patch(
            "manta_trading.data.gaps.minute_coverage.fetch_terminal_rows",
            return_value=terminal_rows or [],
        ),
        patch(
            "manta_trading.data.gaps.minute_coverage.clamp_to_lifecycle",
            return_value=(lifecycle_from, lifecycle_to),
        ),
        patch(
            "manta_trading.data.gaps.minute_coverage.fetch_sessions",
            return_value=sessions,
        ),
        patch(
            "manta_trading.data.gaps.minute_coverage.fetch_session_bounds",
            return_value=closes,
        ),
    ):
        return compute_missing_minute_sessions(
            conn,
            symbol,
            coverage_index,
            lifecycle_from,
            lifecycle_to,
        )


class TestComputeMissingMinuteSessions:
    def test_past_hole_seeds_only_the_hole(self) -> None:
        s1, s2, s3, s4 = (
            _dt(2024, 1, 2),
            _dt(2024, 1, 3),
            _dt(2024, 1, 4),
            _dt(2024, 1, 5),
        )
        sessions = [s1, s2, s3, s4]
        # s1, s4 covered; s2, s3 (interior hole) missing
        coverage_index = {"AAPL": {s1.date(), s4.date()}}
        result = _patched_run(
            lifecycle_from=s1,
            lifecycle_to=s4,
            sessions=sessions,
            coverage_index=coverage_index,
        )
        assert len(result) == 1
        assert result[0].gap_start_utc == s2
        # Slice 921: the range ends at the last missing session's CLOSE.
        assert result[0].gap_end_utc == s3 + _REGULAR_SPAN

    def test_fully_covered_returns_empty(self) -> None:
        sessions = [_dt(2024, 1, 2), _dt(2024, 1, 3)]
        coverage_index = {"AAPL": {s.date() for s in sessions}}
        result = _patched_run(
            lifecycle_from=sessions[0],
            lifecycle_to=sessions[-1],
            sessions=sessions,
            coverage_index=coverage_index,
        )
        assert result == []

    def test_empty_symbol_spans_full_history(self) -> None:
        sessions = [_dt(2024, 1, 2), _dt(2024, 1, 3), _dt(2024, 1, 4)]
        coverage_index: dict[str, set[date]] = {}
        result = _patched_run(
            lifecycle_from=sessions[0],
            lifecycle_to=sessions[-1],
            sessions=sessions,
            coverage_index=coverage_index,
        )
        assert len(result) == 1
        assert result[0].gap_start_utc == sessions[0]
        assert result[0].gap_end_utc == sessions[-1] + _REGULAR_SPAN

    def test_delisted_clamp_limits_sessions(self) -> None:
        # clamp_to_lifecycle is patched directly, so the delisted clamp is
        # exercised by only returning sessions up to the (patched) clamped
        # window — sessions past delisting never appear in `sessions`.
        sessions = [_dt(2024, 1, 2), _dt(2024, 1, 3)]
        coverage_index: dict[str, set[date]] = {}
        result = _patched_run(
            lifecycle_from=sessions[0],
            lifecycle_to=sessions[-1],
            sessions=sessions,
            coverage_index=coverage_index,
        )
        assert result[-1].gap_end_utc == sessions[-1] + _REGULAR_SPAN

    def test_no_lifecycle_anchor_returns_empty(self) -> None:
        conn = MagicMock()
        with (
            patch(
                "manta_trading.data.gaps.minute_coverage.clamp_to_lifecycle",
                return_value=(None, None),
            ),
            patch(
                "manta_trading.data.gaps.minute_coverage.fetch_sessions",
                return_value=[],
            ),
        ):
            result = compute_missing_minute_sessions(
                conn, "AAPL", {}, _dt(2024, 1, 1), _dt(2024, 1, 31)
            )
        assert result == []

    def test_no_sessions_returns_empty(self) -> None:
        result = _patched_run(
            lifecycle_from=_dt(2024, 1, 1),
            lifecycle_to=_dt(2024, 1, 31),
            sessions=[],
            coverage_index={},
        )
        assert result == []


class TestMinuteRangeEndsAtSessionClose:
    """The range end is the last missing session's ``session_close_utc``.

    Root cause this covers: ``group_sessions_into_ranges`` ends every range at
    the last missing session's OPEN, and the EODHD fetch asked up to exactly that
    time. So a trailing session was
    fetched as a one-minute window and returned a single bar — the 70,298
    UNKNOWN / 42,775 zero-width rows measured on 2026-09-07.

    Fixtures use real ``trading_sessions`` values in BOTH DST regimes —
    13:30/20:00 UTC in summer (EDT) and 14:30/21:00 UTC in winter (EST). A
    single-regime fixture cannot distinguish a close that is read from one
    computed as the open plus a fixed offset.
    """

    # Summer (EDT): 09:30–16:00 ET == 13:30–20:00 UTC.
    _SUMMER_OPEN = 13
    _SUMMER_CLOSE = 20
    # Winter (EST): 09:30–16:00 ET == 14:30–21:00 UTC.
    _WINTER_OPEN = 14
    _WINTER_CLOSE = 21

    @staticmethod
    def _summer(day: int) -> tuple[datetime, datetime]:
        return (
            datetime(2026, 7, day, 13, 30, tzinfo=UTC),
            datetime(2026, 7, day, 20, 0, tzinfo=UTC),
        )

    @staticmethod
    def _winter(day: int) -> tuple[datetime, datetime]:
        return (
            datetime(2026, 1, day, 14, 30, tzinfo=UTC),
            datetime(2026, 1, day, 21, 0, tzinfo=UTC),
        )

    def test_single_missing_summer_session_spans_open_to_close(self) -> None:
        open_utc, close_utc = self._summer(15)
        result = _patched_run(
            lifecycle_from=open_utc,
            lifecycle_to=close_utc,
            sessions=[open_utc],
            coverage_index={},
            session_closes={open_utc: close_utc},
        )
        assert len(result) == 1
        assert result[0].gap_start_utc == open_utc
        # Asserted against the fixture's close value, not open + an offset.
        assert result[0].gap_end_utc == close_utc
        assert result[0].gap_end_utc.hour == self._SUMMER_CLOSE

    def test_single_missing_winter_session_spans_open_to_close(self) -> None:
        open_utc, close_utc = self._winter(15)
        result = _patched_run(
            lifecycle_from=open_utc,
            lifecycle_to=close_utc,
            sessions=[open_utc],
            coverage_index={},
            session_closes={open_utc: close_utc},
        )
        assert len(result) == 1
        assert result[0].gap_start_utc == open_utc
        assert result[0].gap_end_utc == close_utc
        assert result[0].gap_end_utc.hour == self._WINTER_CLOSE
        assert result[0].gap_start_utc.hour == self._WINTER_OPEN

    def test_contiguous_run_spans_first_open_to_last_close(self) -> None:
        bounds = [self._summer(day) for day in (13, 14, 15)]
        sessions = [open_utc for open_utc, _ in bounds]
        result = _patched_run(
            lifecycle_from=sessions[0],
            lifecycle_to=bounds[-1][1],
            sessions=sessions,
            coverage_index={},
            session_closes=dict(bounds),
        )
        assert len(result) == 1
        assert result[0].gap_start_utc == bounds[0][0]
        assert result[0].gap_end_utc == bounds[-1][1]

    def test_two_runs_separated_by_a_covered_day_each_end_at_their_close(
        self,
    ) -> None:
        bounds = [self._winter(12), self._winter(13), self._winter(14)]
        sessions = [open_utc for open_utc, _ in bounds]
        # The middle session is covered, splitting the run in two.
        coverage_index = {"AAPL": {sessions[1].date()}}
        result = _patched_run(
            lifecycle_from=sessions[0],
            lifecycle_to=bounds[-1][1],
            sessions=sessions,
            coverage_index=coverage_index,
            session_closes=dict(bounds),
        )
        assert len(result) == 2
        assert (result[0].gap_start_utc, result[0].gap_end_utc) == bounds[0]
        assert (result[1].gap_start_utc, result[1].gap_end_utc) == bounds[2]

    def test_early_close_session_ends_at_its_real_close(self) -> None:
        # 2026-07-03 half day: 09:30–13:00 ET == 13:30–17:00 UTC.
        open_utc = datetime(2026, 7, 3, 13, 30, tzinfo=UTC)
        early_close = datetime(2026, 7, 3, 17, 0, tzinfo=UTC)
        result = _patched_run(
            lifecycle_from=open_utc,
            lifecycle_to=early_close,
            sessions=[open_utc],
            coverage_index={},
            session_closes={open_utc: early_close},
        )
        assert len(result) == 1
        assert result[0].gap_end_utc == early_close
        regular_close = open_utc + _REGULAR_SPAN
        assert result[0].gap_end_utc != regular_close, (
            "an early close proves the close is read, not open + a fixed span"
        )

    def test_missing_close_logs_error_and_drops_the_range(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        # A NULL session_close_utc is dropped from fetch_session_bounds, so the
        # open has no close. Keeping the open would silently reintroduce the
        # one-minute provider window this slice exists to remove.
        open_utc, _ = self._summer(15)
        with caplog.at_level(logging.ERROR):
            result = _patched_run(
                lifecycle_from=open_utc,
                lifecycle_to=open_utc,
                sessions=[open_utc],
                coverage_index={},
                session_closes={},
            )
        assert result == []
        assert "session_close_utc" in caplog.text
        assert "AAPL" in caplog.text

    def test_one_run_without_a_close_does_not_drop_the_others(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        bounds = [self._winter(12), self._winter(13), self._winter(14)]
        sessions = [open_utc for open_utc, _ in bounds]
        coverage_index = {"AAPL": {sessions[1].date()}}
        # The FIRST run's close is missing; the second must still be returned.
        with caplog.at_level(logging.ERROR):
            result = _patched_run(
                lifecycle_from=sessions[0],
                lifecycle_to=bounds[-1][1],
                sessions=sessions,
                coverage_index=coverage_index,
                session_closes={bounds[2][0]: bounds[2][1]},
            )
        assert len(result) == 1
        assert (result[0].gap_start_utc, result[0].gap_end_utc) == bounds[2]


class TestFetchSessionBounds:
    """``fetch_session_bounds`` is the query that supplies those closes."""

    @staticmethod
    def _conn(rows: Sequence[tuple[datetime, datetime | None]]) -> MagicMock:
        conn = MagicMock()
        cur = MagicMock()
        cur.__enter__ = MagicMock(return_value=cur)
        cur.__exit__ = MagicMock(return_value=False)
        cur.fetchall = MagicMock(return_value=rows)
        conn.cursor = MagicMock(return_value=cur)
        return conn

    def test_returns_open_to_close_mapping(self) -> None:
        rows = [
            (
                datetime(2026, 7, 15, 13, 30, tzinfo=UTC),
                datetime(2026, 7, 15, 20, 0, tzinfo=UTC),
            ),
            (
                datetime(2026, 1, 15, 14, 30, tzinfo=UTC),
                datetime(2026, 1, 15, 21, 0, tzinfo=UTC),
            ),
        ]
        result = fetch_session_bounds(
            self._conn(rows),
            "AAPL",
            datetime(2026, 1, 1, tzinfo=UTC),
            datetime(2026, 12, 31, tzinfo=UTC),
        )
        assert result == dict(rows)

    def test_null_close_is_omitted_rather_than_defaulted(self) -> None:
        open_utc = datetime(2026, 7, 15, 13, 30, tzinfo=UTC)
        result = fetch_session_bounds(
            self._conn([(open_utc, None)]),
            "AAPL",
            datetime(2026, 1, 1, tzinfo=UTC),
            datetime(2026, 12, 31, tzinfo=UTC),
        )
        assert result == {}, "a null close must not become a usable range end"

    def test_symbol_and_window_are_bound_parameters(self) -> None:
        conn = self._conn([])
        from_ts = datetime(2026, 1, 1, tzinfo=UTC)
        to_ts = datetime(2026, 12, 31, tzinfo=UTC)
        fetch_session_bounds(conn, "AAPL", from_ts, to_ts)
        sql, params = conn.cursor.return_value.execute.call_args.args
        assert params == ("AAPL", from_ts, to_ts)
        assert "AAPL" not in sql, "the symbol must never be interpolated"
        assert "session_close_utc" in sql


class TestTerminalRowsAreNotReseeded:
    """#22: a session a PROVIDER_HOLE / RETRY_EXHAUSTED row covers has been
    judged; seeding it again re-asks the provider on every walk."""

    def test_a_terminal_covered_session_is_skipped(self) -> None:
        opens = [_dt(2026, 9, 1), _dt(2026, 9, 2), _dt(2026, 9, 3)]
        closes = _closes_for(opens)
        result = _patched_run(
            lifecycle_from=opens[0],
            lifecycle_to=closes[opens[-1]],
            sessions=opens,
            coverage_index={"AAPL": set()},
            terminal_rows=[(opens[1], closes[opens[1]])],
        )
        seeded = {r.gap_start_utc for r in result}
        assert opens[1] not in seeded
        assert opens[0] in seeded and opens[2] in seeded

    def test_a_terminal_row_that_only_overlaps_does_not_cover(self) -> None:
        opens = [_dt(2026, 9, 1), _dt(2026, 9, 2)]
        closes = _closes_for(opens)
        # Ends an hour before the close: the session is not judged, seed it.
        partial = (opens[1], closes[opens[1]] - timedelta(hours=1))
        result = _patched_run(
            lifecycle_from=opens[0],
            lifecycle_to=closes[opens[-1]],
            sessions=opens,
            coverage_index={"AAPL": set()},
            terminal_rows=[partial],
        )
        assert any(r.gap_start_utc <= opens[1] <= r.gap_end_utc for r in result)
