"""Integration tests: the reads behind the minute volume check (slice 178)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

import psycopg
import pytest
from minute_volume_support import MarketRow, load_market, seed_market

from manta_trading.constants import HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT
from manta_trading.data.adjustment.k_factor import Split
from manta_trading.data.quality.minute_volume import (
    SymbolVolume,
    VolumeStatus,
    judge_session_volume,
    open_read_only,
    read_daily_volume,
    read_session_windows,
    read_symbol_volumes,
)
from manta_trading.data.universe.eodhd_classification import EodhdType

TUESDAY = date(2026, 12, 8)
OLD_SESSION = date(2020, 6, 1)

#: The day the fixtures were cut from: every split in them has happened.
TODAY = date(2026, 12, 14)

#: A session no fixture covers, for the rows seeded by hand.
HAND_SESSION = date(2026, 12, 10)
AFTER_HAND_SESSION = date(2026, 12, 11)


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
        assert ranged[0].end == ranged[1].start
        assert alone[0].open == datetime(2026, 12, 8, 14, 30, tzinfo=UTC)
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


def _split(symbol: str, ex_date: date, ratio_to: int, ratio_from: int) -> Split:
    return Split(symbol, ex_date, Decimal(ratio_to), Decimal(ratio_from))


#: Seeded by hand on ``HAND_SESSION``, each with 2,000,000 stored daily shares.
HAND_ROWS = [
    MarketRow("ZZPLAIN", 1_900_000, 2_000_000),
    MarketRow(
        "ZZFORWARD",
        500_000,
        2_000_000,
        (_split("ZZFORWARD", AFTER_HAND_SESSION, 4, 1),),
    ),
    MarketRow(
        "ZZREVERSE",
        20_000_000,
        2_000_000,
        (_split("ZZREVERSE", AFTER_HAND_SESSION, 1, 10),),
    ),
    MarketRow(
        "ZZNOFACTOR",
        2_000_000,
        2_000_000,
        (
            _split("ZZNOFACTOR", HAND_SESSION, 2, 1),
            _split("ZZNOFACTOR", date(2026, 12, 15), 2, 1),
        ),
    ),
    MarketRow("ZZNOBARS", None, 2_000_000),
]


@pytest.fixture(scope="module")
def market_db(module_migrated_db: str) -> str:
    """Both market fixtures and the hand-seeded rows in one database."""
    with psycopg.connect(module_migrated_db) as conn:
        for session in (OLD_SESSION, TUESDAY):
            seed_market(conn, session, load_market(session))
        seed_market(conn, HAND_SESSION, HAND_ROWS)
        seed_market(
            conn,
            HAND_SESSION,
            [MarketRow("ZZINDEX", 5_000_000, 5_000_000)],
            eodhd_type=EodhdType.INDEX,
        )
        seed_market(conn, HAND_SESSION, [MarketRow("ZZORPHAN", 3_000_000, 3_000_000)])
        conn.execute("DELETE FROM instruments WHERE symbol = 'ZZORPHAN'")
        conn.execute("UPDATE minute_ohlcv SET off_tape = 1 WHERE symbol = 'ZZPLAIN'")
    return module_migrated_db


@pytest.fixture
def conn(market_db: str) -> Iterator[psycopg.Connection[Any]]:
    with open_read_only(market_db) as connection:
        yield connection


def _read(conn: psycopg.Connection[Any], session: date) -> dict[str, SymbolVolume]:
    (window,) = read_session_windows(conn, session, session)
    volumes = read_symbol_volumes(conn, window, today=TODAY)
    by_symbol = {volume.symbol: volume for volume in volumes}
    assert len(by_symbol) == len(volumes)
    return by_symbol


class TestReadSymbolVolumes:
    @pytest.mark.parametrize(
        ("session", "expected"),
        [(OLD_SESSION, (1169, 21, 636, 611)), (TUESDAY, (2277, 49, 2122, 41))],
    )
    def test_a_fixture_session_gives_its_counts(
        self,
        conn: psycopg.Connection[Any],
        session: date,
        expected: tuple[int, int, int, int],
    ) -> None:
        verdict = judge_session_volume(list(_read(conn, session).values()))
        assert verdict.status is VolumeStatus.OUT_OF_BAND
        assert (
            verdict.with_bars,
            verdict.above,
            verdict.below,
            verdict.without_bars,
        ) == expected

    def test_a_later_4_for_1_split_quarters_the_volume(
        self, conn: psycopg.Connection[Any]
    ) -> None:
        (stored,) = [r for r in load_market(OLD_SESSION) if r.symbol == "AAPL"]
        aapl = _read(conn, OLD_SESSION)["AAPL"]
        assert aapl.daily_volume == Decimal(stored.daily_volume) / 4

    def test_the_split_applies_before_the_liquidity_test(
        self, conn: psycopg.Connection[Any]
    ) -> None:
        forward = _read(conn, HAND_SESSION)["ZZFORWARD"]
        assert forward.daily_volume == 500_000
        padding = [
            SymbolVolume(f"P{i}", 1_000_000, Decimal(1_000_000)) for i in range(500)
        ]
        assert judge_session_volume([*padding, forward]).with_bars == 500

    def test_a_later_reverse_split_multiplies_the_volume(
        self, conn: psycopg.Connection[Any]
    ) -> None:
        assert _read(conn, HAND_SESSION)["ZZREVERSE"].daily_volume == 20_000_000

    def test_splits_on_the_session_and_after_today_change_nothing(
        self, conn: psycopg.Connection[Any]
    ) -> None:
        assert _read(conn, HAND_SESSION)["ZZNOFACTOR"].daily_volume == 2_000_000

    def test_indexes_and_symbols_without_an_instrument_are_left_out(
        self, conn: psycopg.Connection[Any]
    ) -> None:
        assert set(_read(conn, HAND_SESSION)) == {row.symbol for row in HAND_ROWS}

    def test_no_minute_bars_is_none(self, conn: psycopg.Connection[Any]) -> None:
        assert _read(conn, HAND_SESSION)["ZZNOBARS"].minute_volume is None

    def test_off_tape_marks_do_not_remove_volume(
        self, conn: psycopg.Connection[Any]
    ) -> None:
        marked = conn.execute(
            "SELECT off_tape FROM minute_ohlcv WHERE symbol = 'ZZPLAIN'"
        ).fetchall()
        assert marked == [(1,)]
        assert _read(conn, HAND_SESSION)["ZZPLAIN"].minute_volume == 1_900_000


class TestReadDailyVolume:
    @pytest.mark.parametrize(
        ("symbol", "session"),
        [("AAPL", OLD_SESSION), ("ZZREVERSE", HAND_SESSION), ("ZZPLAIN", HAND_SESSION)],
    )
    def test_matches_the_market_query(
        self, conn: psycopg.Connection[Any], symbol: str, session: date
    ) -> None:
        volume = read_daily_volume(conn, symbol, session, today=TODAY)
        assert volume == _read(conn, session)[symbol].daily_volume

    def test_no_daily_bar_is_none(self, conn: psycopg.Connection[Any]) -> None:
        assert read_daily_volume(conn, "ZZPLAIN", TUESDAY, today=TODAY) is None


class TestOpenReadOnly:
    def test_refuses_a_write(self, conn: psycopg.Connection[Any]) -> None:
        with pytest.raises(psycopg.errors.ReadOnlySqlTransaction):
            conn.execute(
                "INSERT INTO splits (symbol, ex_date, ratio_to, ratio_from)"
                " VALUES ('ZZWRITE', '2026-12-10', 2, 1)"
            )

    def test_has_the_statement_timeout(self, conn: psycopg.Connection[Any]) -> None:
        row = conn.execute("SHOW statement_timeout").fetchone()
        assert row == (HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT,)
