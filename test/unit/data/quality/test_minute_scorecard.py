"""Unit tests for the minute volume scorecard's metrics (slice 178, D6)."""

from __future__ import annotations

from datetime import date, datetime, time
from decimal import Decimal

import pytest
from minute_volume_support import load_bars, load_market

from manta_trading.constants import OFF_TAPE_DAY_TZ
from manta_trading.data.historical_minute.data_structures import MinuteVolumeBar
from manta_trading.data.quality.minute_scorecard import ScorecardRow, build_scorecard
from manta_trading.data.quality.minute_volume import (
    SessionWindow,
    build_session_window,
)

REGULAR = date(2026, 12, 1)
EARLY_CLOSE = date(2026, 11, 27)
OVERNIGHT = date(2026, 12, 8)
DAILY = Decimal(1_000_000)
#: The backup's daily volumes on the early close, which has no market file.
EARLY_CLOSE_DAILY = {"JPM": Decimal(3_537_289), "IWM": Decimal(16_120_979)}


def _et(day: date, hour: int, minute: int = 0) -> datetime:
    return datetime.combine(day, time(hour, minute), tzinfo=OFF_TAPE_DAY_TZ)


def _window(session: date) -> SessionWindow:
    """Close at 16:00 and 20:00 ET, or three hours earlier on the early close."""
    early = 3 if session == EARLY_CLOSE else 0
    return build_session_window(
        session,
        open=_et(session, 9, 30),
        close=_et(session, 16 - early),
        extended_open=_et(session, 4),
        extended_close=_et(session, 20 - early),
        previous_extended_close=_et(date(2026, 12, 7), 20),
    )


def _stored(symbol: str, session: date, daily: Decimal | None = None) -> ScorecardRow:
    """The scorecard of one fixture, against the backup's daily volume by default."""
    if daily is None:
        (row,) = [r for r in load_market(session) if r.symbol == symbol]
        daily = Decimal(row.daily_volume)
    bars = [
        MinuteVolumeBar(b.time, b.volume, b.open) for b in load_bars(symbol, session)
    ]
    return build_scorecard(_window(session), daily, bars)


def _bar(when: datetime, volume: int, price: str = "10.00") -> MinuteVolumeBar:
    return MinuteVolumeBar(when, volume, Decimal(price))


def _clock(bars: tuple[MinuteVolumeBar, ...]) -> list[str]:
    return [f"{b.minute.astimezone(OFF_TAPE_DAY_TZ):%H:%M}" for b in bars]


class TestStoredFixtures:
    def test_jpm_with_four_copies_is_the_designs_example(self) -> None:
        row = _stored("JPM", REGULAR, Decimal(5_735_172))
        assert row.minute_volume == 11_051_922
        assert f"{row.ratio:.3f}" == "1.927"
        assert (row.minutes, row.outside_extended_hours) == (735, 0)
        assert _clock((_bar(row.first_minute, 1), _bar(row.last_minute, 1))) == [
            "04:00",
            "19:55",
        ]
        assert [(b.volume, str(b.first_price)) for b in row.after_close] == [
            (2_950_522, "324.3000"),
            (1_329_038, "324.1100"),
            (1_329_015, "324.1100"),
        ]
        assert _clock(row.after_close) == ["16:00", "18:30", "16:10"]
        assert _clock(row.repeated_block) == ["16:10", "18:30", "19:00"]

    @pytest.mark.parametrize(
        ("symbol", "session", "block"),
        [
            ("IWM", REGULAR, ["16:10", "18:30", "20:00"]),
            ("JPM", EARLY_CLOSE, ["13:10", "15:30", "16:00"]),
            ("IWM", EARLY_CLOSE, ["15:30", "17:00"]),
            ("JPM", OVERNIGHT, []),
            ("IWM", OVERNIGHT, []),
        ],
    )
    def test_repeated_blocks(
        self, symbol: str, session: date, block: list[str]
    ) -> None:
        daily = EARLY_CLOSE_DAILY[symbol] if session == EARLY_CLOSE else None
        assert _clock(_stored(symbol, session, daily).repeated_block) == block

    def test_overnight_minutes_are_outside_extended_hours(self) -> None:
        assert _stored("JPM", OVERNIGHT).outside_extended_hours == 79


class TestRepeatedBlock:
    def _block(self, *bars: MinuteVolumeBar) -> list[str]:
        row = build_scorecard(_window(REGULAR), DAILY, bars)
        return _clock(row.repeated_block)

    def test_equal_volumes_at_different_prices(self) -> None:
        assert not self._block(
            _bar(_et(REGULAR, 17), 50_000, "10.00"),
            _bar(_et(REGULAR, 18), 50_000, "10.01"),
        )

    def test_share_of_daily_volume(self) -> None:
        def three(volume: int) -> list[MinuteVolumeBar]:
            return [_bar(_et(REGULAR, hour), volume) for hour in (17, 18, 19)]

        assert not self._block(*three(4_999))
        assert self._block(*three(5_000)) == ["17:00", "18:00", "19:00"]

    def test_volume_tolerance_includes_its_edge(self) -> None:
        largest = _bar(_et(REGULAR, 17), 50_000)
        assert self._block(largest, _bar(_et(REGULAR, 18), 49_000))
        assert not self._block(largest, _bar(_et(REGULAR, 18), 48_999))

    def test_a_larger_print_does_not_hide_the_copies(self) -> None:
        assert self._block(
            _bar(_et(REGULAR, 16), 90_000),
            _bar(_et(REGULAR, 17), 50_000),
            _bar(_et(REGULAR, 18), 49_900),
        ) == ["17:00", "18:00"]

    def test_most_minutes_wins_then_the_larger_volume(self) -> None:
        pair = [_bar(_et(REGULAR, 16, m), 90_000, "11.00") for m in (1, 2)]
        smaller_pair = [_bar(_et(REGULAR, 17, m), 50_000, "10.00") for m in (1, 2)]
        assert self._block(*smaller_pair, *pair) == ["16:01", "16:02"]
        third = _bar(_et(REGULAR, 17, 3), 50_000, "10.00")
        assert self._block(*pair, *smaller_pair, third) == ["17:01", "17:02", "17:03"]

    def test_minutes_before_the_close_are_not_copies(self) -> None:
        assert not self._block(
            _bar(_et(REGULAR, 15, 58), 50_000), _bar(_et(REGULAR, 15, 59), 50_000)
        )


class TestHours:
    def test_early_close(self) -> None:
        row = build_scorecard(
            _window(EARLY_CLOSE),
            DAILY,
            [
                _bar(_et(EARLY_CLOSE, 12, 59), 100),
                _bar(_et(EARLY_CLOSE, 13, 10), 200),
                _bar(_et(EARLY_CLOSE, 17, 30), 100),
            ],
        )
        assert _clock(row.after_close) == ["13:10", "17:30"]
        assert row.outside_extended_hours == 1

    def test_edges_of_extended_hours(self) -> None:
        def outside(*clock: int) -> int:
            bars = [_bar(_et(REGULAR, *clock), 1)]
            return build_scorecard(_window(REGULAR), DAILY, bars).outside_extended_hours

        assert [outside(3, 59), outside(4), outside(19, 59), outside(20)] == [
            1,
            0,
            0,
            1,
        ]

    def test_minutes_without_volume_are_left_out(self) -> None:
        row = build_scorecard(
            _window(REGULAR),
            DAILY,
            [_bar(_et(REGULAR, 3), 0), _bar(_et(REGULAR, 10), 5)],
        )
        assert (row.minutes, row.outside_extended_hours) == (1, 0)
        assert row.first_minute == row.last_minute == _et(REGULAR, 10)

    def test_equal_after_close_minutes_are_shown_earlier_first(self) -> None:
        bars = [_bar(_et(REGULAR, hour), 7) for hour in (19, 17, 18, 16)]
        row = build_scorecard(_window(REGULAR), DAILY, bars)
        assert _clock(row.after_close) == ["16:00", "17:00", "18:00"]
