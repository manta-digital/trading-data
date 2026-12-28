"""Unit tests for the minute volume rule and its session window (slice 178)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest
from minute_volume_support import load_market

from manta_trading.data.adjustment.k_factor import compute_k_factor
from manta_trading.data.quality.minute_volume import (
    SessionVerdict,
    SessionWindow,
    SessionWindowError,
    SymbolVolume,
    VolumeStatus,
    build_session_window,
    judge_session_volume,
)

ET = ZoneInfo("America/New_York")


def et(day: date, hour: int, minute: int = 0) -> datetime:
    return datetime(day.year, day.month, day.day, hour, minute, tzinfo=ET)


def window(
    session: date,
    previous: date | None = None,
    previous_close_hour: int = 20,
    close_hour: int = 20,
) -> SessionWindow:
    """A session's window; ``previous`` is the one before it. The hours are of the
    extended closes, 17 on an early close."""
    return build_session_window(
        session,
        open=et(session, 9, 30),
        close=et(session, close_hour - 4),
        extended_open=et(session, 4),
        extended_close=et(session, close_hour),
        previous_extended_close=(
            et(previous, previous_close_hour) if previous else None
        ),
    )


class TestSessionWindow:
    def test_calendar_day_before_overnight_trading(self) -> None:
        thursday, friday = date(2026, 12, 3), date(2026, 12, 4)
        w = window(thursday, previous=date(2026, 12, 2))
        assert (w.start, w.end) == (et(thursday, 0), et(friday, 0))
        assert w.contains(et(thursday, 20))
        assert not w.contains(et(date(2026, 12, 2), 23, 59))

    def test_the_last_calendar_day_ends_at_its_extended_close(self) -> None:
        friday = date(2026, 12, 4)
        w = window(friday, previous=date(2026, 12, 3))
        assert (w.start, w.end) == (et(friday, 0), et(friday, 20))
        monday = window(date(2026, 12, 7), previous=friday)
        assert w.end == monday.start

    def test_first_overnight_session_starts_at_fridays_extended_close(self) -> None:
        monday, friday = date(2026, 12, 7), date(2026, 12, 4)
        w = window(monday, previous=friday)
        assert (w.start, w.end) == (et(friday, 20), et(monday, 20))

    def test_monday_takes_in_sunday_evening(self) -> None:
        w = window(date(2026, 12, 14), previous=date(2026, 12, 11))
        assert w.contains(et(date(2026, 12, 13), 21))

    def test_session_after_an_early_close(self) -> None:
        friday = date(2027, 11, 26)
        w = window(date(2027, 11, 29), previous=friday, previous_close_hour=17)
        assert w.start == et(friday, 17)

    def test_an_early_close_ends_the_span_early(self) -> None:
        christmas_eve = date(2026, 12, 24)
        w = window(christmas_eve, previous=date(2026, 12, 23), close_hour=17)
        assert (w.start, w.end) == (et(date(2026, 12, 23), 20), et(christmas_eve, 17))

    def test_a_bar_at_the_end_is_outside(self) -> None:
        w = window(date(2026, 12, 8), previous=date(2026, 12, 7))
        assert w.contains(w.start)
        assert w.contains(w.end - timedelta(minutes=1))
        assert not w.contains(w.end)

    def test_bounds_are_utc(self) -> None:
        w = window(date(2026, 12, 8), previous=date(2026, 12, 7))
        assert w.open == datetime(2026, 12, 8, 14, 30, tzinfo=UTC)
        assert w.close == datetime(2026, 12, 8, 21, tzinfo=UTC)
        assert w.close.tzinfo is UTC

    @pytest.mark.parametrize(
        "missing", ["open", "close", "extended_open", "extended_close", "previous"]
    )
    def test_a_missing_bound_raises_naming_the_session(self, missing: str) -> None:
        session = date(2026, 12, 8)
        bounds: dict[str, datetime | None] = {
            "open": et(session, 9, 30),
            "close": et(session, 16),
            "extended_open": et(session, 4),
            "extended_close": et(session, 20),
            "previous_extended_close": et(date(2026, 12, 7), 20),
        }
        name = "previous_extended_close" if missing == "previous" else missing
        bounds[name] = None
        with pytest.raises(SessionWindowError, match="2026-12-08"):
            build_session_window(session, **bounds)

    def test_no_previous_session_is_fine_before_overnight_trading(self) -> None:
        session = date(2020, 1, 2)
        assert window(session).start == et(session, 0)


def fixture_volumes(session: date) -> list[SymbolVolume]:
    return [
        SymbolVolume(
            row.symbol,
            row.minute_volume,
            row.daily_volume
            * compute_k_factor(row.symbol, session, row.splits, [], {}),
        )
        for row in load_market(session)
    ]


def volumes(
    *ratios: str | None, daily: int = 1_000_000, prefix: str = "S"
) -> list[SymbolVolume]:
    """One symbol per ratio, all with the same daily volume."""
    return [
        SymbolVolume(
            f"{prefix}{i}",
            None if ratio is None else int(Decimal(ratio) * daily),
            Decimal(daily),
        )
        for i, ratio in enumerate(ratios)
    ]


class TestJudgeFixtures:
    @pytest.mark.parametrize(
        ("session", "expected"),
        [
            (date(2020, 6, 1), (VolumeStatus.OUT_OF_BAND, 1169, 21, 636, 611)),
            (date(2026, 12, 1), (VolumeStatus.OUT_OF_BAND, 2505, 1842, 56, 40)),
            (date(2026, 12, 4), (VolumeStatus.IN_BAND, 2247, 152, 29, 36)),
            (date(2026, 12, 8), (VolumeStatus.OUT_OF_BAND, 2277, 49, 2122, 41)),
        ],
    )
    def test_counts(
        self, session: date, expected: tuple[VolumeStatus, int, int, int, int]
    ) -> None:
        verdict = judge_session_volume(fixture_volumes(session))
        assert (
            verdict.status,
            verdict.with_bars,
            verdict.above,
            verdict.below,
            verdict.without_bars,
        ) == expected


class TestJudgeRule:
    @pytest.mark.parametrize("edge", ["0.95", "1.05"])
    def test_band_ends_are_inside(self, edge: str) -> None:
        verdict = judge_session_volume(volumes(*[edge] * 500))
        assert verdict.status is VolumeStatus.IN_BAND
        assert (verdict.above, verdict.below) == (0, 0)

    def test_just_outside_the_band(self) -> None:
        verdict = judge_session_volume(volumes(*["0.949999", "1.050001"] * 250))
        assert (verdict.above, verdict.below) == (250, 250)

    def test_exactly_a_quarter_out_of_band_passes_and_one_more_fails(self) -> None:
        at_limit = volumes(*["1.2"] * 125, *["1"] * 375)
        assert judge_session_volume(at_limit).out_of_band_share == Decimal("0.25")
        assert judge_session_volume(at_limit).status is VolumeStatus.IN_BAND
        over = volumes(*["1.2"] * 126, *["1"] * 374)
        assert judge_session_volume(over).status is VolumeStatus.OUT_OF_BAND

    def test_a_liquid_symbol_without_bars_is_counted_not_judged(self) -> None:
        verdict = judge_session_volume(volumes(*["1"] * 500, *[None] * 300))
        assert verdict.status is VolumeStatus.IN_BAND
        assert (verdict.with_bars, verdict.without_bars) == (500, 300)

    def test_zero_daily_volume_is_not_liquid(self) -> None:
        verdict = judge_session_volume(
            [*volumes(*["1"] * 500), SymbolVolume("ZERO", 10, Decimal(0))]
        )
        assert (verdict.with_bars, verdict.status) == (500, VolumeStatus.IN_BAND)

    def test_illiquid_symbols_are_not_judged(self) -> None:
        illiquid = volumes(*["3"] * 400, daily=999_999, prefix="THIN")
        verdict = judge_session_volume([*volumes(*["1"] * 500), *illiquid])
        assert (verdict.with_bars, verdict.above) == (500, 0)

    def test_499_symbols_are_too_few_and_500_are_judged(self) -> None:
        few = judge_session_volume(volumes(*["1"] * 499, *[None] * 5))
        assert (few.status, few.with_bars, few.without_bars) == (
            VolumeStatus.TOO_FEW_SYMBOLS,
            499,
            5,
        )
        enough = judge_session_volume(volumes(*["1"] * 500))
        assert enough.status is VolumeStatus.IN_BAND

    def test_no_minute_bars(self) -> None:
        verdict = judge_session_volume(volumes(*[None] * 600))
        assert verdict == SessionVerdict(VolumeStatus.NO_MINUTE_BARS)

    def test_bars_only_on_illiquid_symbols_are_too_few_not_none(self) -> None:
        illiquid = volumes("1", daily=10, prefix="THIN")
        verdict = judge_session_volume([*volumes(*[None] * 600), *illiquid])
        assert verdict.status is VolumeStatus.TOO_FEW_SYMBOLS
        assert (verdict.with_bars, verdict.median_ratio) == (0, None)

    def test_no_daily_bars_wins_over_no_minute_bars(self) -> None:
        assert judge_session_volume([]) == SessionVerdict(VolumeStatus.NO_DAILY_BARS)

    def test_median(self) -> None:
        verdict = judge_session_volume(volumes(*["0.9"] * 250, *["1.1"] * 250))
        assert verdict.median_ratio == 1
