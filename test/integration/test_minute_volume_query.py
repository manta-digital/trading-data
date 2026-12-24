"""Integration tests: the reads behind the minute volume check (slice 178)."""

from __future__ import annotations

from datetime import UTC, date, datetime

import psycopg

from manta_trading.data.quality.minute_volume import read_session_windows

TUESDAY = date(2026, 12, 8)


class TestReadSessionWindows:
    """The migrated NYSE calendar runs from 2020-01-02 to 2028-12-29."""

    def test_a_session_alone_matches_itself_in_a_range(
        self, session_migrated_db: str
    ) -> None:
        with psycopg.connect(session_migrated_db) as conn:
            alone = read_session_windows(conn, TUESDAY, TUESDAY)
            ranged = read_session_windows(conn, date(2026, 12, 4), date(2026, 12, 9))
        assert [w.session.day for w in ranged] == [4, 7, 8, 9]
        assert alone == [ranged[2]]
        assert alone[0].start == datetime(2026, 12, 8, 1, tzinfo=UTC)
        assert alone[0].end == datetime(2026, 12, 9, 1, tzinfo=UTC)

    def test_the_session_after_an_early_close(self, session_migrated_db: str) -> None:
        monday = date(2027, 11, 29)
        with psycopg.connect(session_migrated_db) as conn:
            (window,) = read_session_windows(conn, monday, monday)
        assert window.start == datetime(2027, 11, 26, 22, tzinfo=UTC)  # 17:00 ET

    def test_a_weekend_is_empty(self, session_migrated_db: str) -> None:
        with psycopg.connect(session_migrated_db) as conn:
            assert read_session_windows(conn, date(2026, 12, 5), date(2026, 12, 6)) == (
                []
            )

    def test_the_first_calendar_session_has_no_previous_one(
        self, session_migrated_db: str
    ) -> None:
        first = date(2020, 1, 2)
        with psycopg.connect(session_migrated_db) as conn:
            (window,) = read_session_windows(conn, first, first)
        assert window.start == datetime(2020, 1, 2, 5, tzinfo=UTC)
        assert window.end == datetime(2020, 1, 3, 5, tzinfo=UTC)
