"""Tests for manta_trading.constants module."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import date, time, timedelta
from decimal import Decimal

import pytest

from manta_trading.constants import (
    ALPACA_MAX_PAGES_PER_SYMBOL,
    ALPACA_TRADES_DELAY,
    ALPACA_TRADES_PAGE_LIMIT,
    API_MAX_BARS_PER_REQUEST,
    API_SERVING_SESSION,
    BARS_PER_TRADING_DAY,
    COVERAGE_BUCKET_INTERVAL,
    COVERAGE_CONTENT_STALENESS,
    COVERAGE_REFRESH_MIN_WINDOW_BUCKETS,
    DAILY_COVERAGE_REFRESH_END_OFFSET,
    DAILY_COVERAGE_REFRESH_SCHEDULE_INTERVAL,
    DAILY_COVERAGE_REFRESH_START_OFFSET,
    DAILY_COVERAGE_VIEW,
    DAILY_CYCLE_RETRY_INTERVAL,
    DAILY_CYCLE_START_OFFSET,
    DAILY_HISTORY_MONTHS,
    DB_BULK_SESSION,
    EODHD_INTRADAY_HORIZON,
    GRANULARITY_BAR_MINUTES,
    HEALTH_MINUTE_RAW_STALE_AFTER,
    HEALTH_MINUTE_SESSION_CALENDAR,
    HEALTH_MINUTE_SESSION_COLLECTION_LAG,
    HEALTH_MINUTE_SESSION_MIN_BARS_PER_MINUTE,
    HEALTH_MINUTE_SESSION_MIN_SYMBOLS,
    HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT,
    HEALTH_MINUTE_SESSION_SYMBOL_MIN_BARS,
    INTRADAY_MINUTES_PER_TRADING_DAY,
    LATE_BAR_GRACE_PERIOD,
    MAX_GAP_STALENESS,
    MAX_RETRY_COUNT,
    MINUTE_CAGG_REFRESH_START_OFFSET,
    MINUTE_COVERAGE_REFRESH_END_OFFSET,
    MINUTE_COVERAGE_REFRESH_SCHEDULE_INTERVAL,
    MINUTE_COVERAGE_REFRESH_START_OFFSET,
    MINUTE_COVERAGE_VIEW,
    MINUTE_PASS_FIRING_TIMES_UTC,
    MINUTE_PASS_MAX_CONSECUTIVE_PROVIDER_FAILURES,
    MINUTE_TRAILING_PRIORITY_WINDOW,
    MINUTE_VOLUME_LIQUID_MIN_SHARES,
    MINUTE_VOLUME_MAX_OUT_OF_BAND,
    MINUTE_VOLUME_MIN_SYMBOLS,
    MINUTE_VOLUME_RATIO_MAX,
    MINUTE_VOLUME_RATIO_MIN,
    OVERNIGHT_VOLUME_FIRST_SESSION,
    PULL_MAX_CONSECUTIVE_PROVIDER_ERRORS,
    SCORECARD_REPEAT_MIN_DAILY_SHARE,
    SCORECARD_REPEAT_VOLUME_TOLERANCE,
    SCORECARD_SESSIONS,
    SCORECARD_SYMBOLS,
    TRADING_DAYS_PER_CALENDAR_DAY,
    Granularity,
)


def test_max_retry_count_type_and_value() -> None:
    assert isinstance(MAX_RETRY_COUNT, int)
    assert MAX_RETRY_COUNT == 5


def test_daily_history_months_is_none() -> None:
    assert DAILY_HISTORY_MONTHS is None
    assert not isinstance(DAILY_HISTORY_MONTHS, int)
    assert not isinstance(DAILY_HISTORY_MONTHS, timedelta)


def test_eodhd_intraday_horizon_type_and_value() -> None:
    assert isinstance(EODHD_INTRADAY_HORIZON, date)
    assert EODHD_INTRADAY_HORIZON == date(2004, 1, 1)


def test_late_bar_grace_period_type_and_value() -> None:
    assert isinstance(LATE_BAR_GRACE_PERIOD, timedelta)
    assert LATE_BAR_GRACE_PERIOD == timedelta(minutes=30)


# The three assertions below are deliberately independent (slice 912 D3).
# LATE_BAR_GRACE_PERIOD is an offset from session_close_utc; the two
# DAILY_CYCLE_* constants govern the daemon's daily-pass gating and are offsets
# from UTC midnight and from the previous cycle's end respectively. As of the
# 912 code review all three carry the same duration — which is precisely when
# collapsing them starts to look reasonable and is exactly when it is most
# wrong. If you are here because tuning one broke another's test, the fix is to
# update only the constant you meant to change, never to re-copy the value
# across and never to define one in terms of another.


def test_daily_cycle_start_offset_type_and_value() -> None:
    assert isinstance(DAILY_CYCLE_START_OFFSET, timedelta)
    assert DAILY_CYCLE_START_OFFSET == timedelta(minutes=30)


def test_daily_cycle_retry_interval_type_and_value() -> None:
    assert isinstance(DAILY_CYCLE_RETRY_INTERVAL, timedelta)
    assert DAILY_CYCLE_RETRY_INTERVAL == timedelta(minutes=30)


def test_cadence_constants_are_separately_defined() -> None:
    """Equal values must not become a shared definition.

    Asserting distinct identity is not pedantry here: the three are equal today,
    so a future edit that aliases one to another would pass every value
    assertion above while silently coupling a retry cadence to a session-close
    offset. Tuning either would then drag the other along.
    """
    values = [
        LATE_BAR_GRACE_PERIOD,
        DAILY_CYCLE_START_OFFSET,
        DAILY_CYCLE_RETRY_INTERVAL,
    ]
    assert len({id(v) for v in values}) == len(values), (
        "cadence constants share an object — they were aliased, not co-tuned"
    )


def test_max_gap_staleness_type_and_value() -> None:
    assert isinstance(MAX_GAP_STALENESS, timedelta)
    assert MAX_GAP_STALENESS == timedelta(minutes=5)


# --- Slice 167: coverage continuous aggregates -----------------------------


def test_coverage_view_names_are_non_empty_strings() -> None:
    for view_name in (MINUTE_COVERAGE_VIEW, DAILY_COVERAGE_VIEW):
        assert isinstance(view_name, str)
        assert view_name.strip() == view_name
        assert view_name


def test_coverage_view_names_are_distinct() -> None:
    assert MINUTE_COVERAGE_VIEW != DAILY_COVERAGE_VIEW


def test_coverage_bucket_interval_type_and_value() -> None:
    """The width is a whole-day timedelta; its *value* is deliberately not pinned.

    Slice 169 narrowed this from 365 days to 7 and D5 forbids a width literal
    anywhere — every derived value renders from the constant instead. Pinning
    the number here would just be a second definition site that has to be
    hand-edited in lockstep, which is the drift D5 exists to prevent. What must
    hold regardless of the chosen width is asserted instead:

    - a ``timedelta``, not a calendar interval, because ``time_bucket`` on a
      ``timestamptz`` column takes a fixed-width interval;
    - whole days, so the width nests cleanly inside ``minute_coverage``'s
      4-hour parent buckets and renders through ``_interval_literal``;
    - positive, and small enough that the two-bucket engine floor stays
      reachable (asserted concretely by the refresh-window test below).
    """
    assert isinstance(COVERAGE_BUCKET_INTERVAL, timedelta)
    assert COVERAGE_BUCKET_INTERVAL > timedelta(0)
    assert COVERAGE_BUCKET_INTERVAL.seconds == 0
    assert COVERAGE_BUCKET_INTERVAL.microseconds == 0


@pytest.mark.parametrize(
    "interval",
    [
        MINUTE_COVERAGE_REFRESH_START_OFFSET,
        MINUTE_COVERAGE_REFRESH_END_OFFSET,
        MINUTE_COVERAGE_REFRESH_SCHEDULE_INTERVAL,
        DAILY_COVERAGE_REFRESH_START_OFFSET,
        DAILY_COVERAGE_REFRESH_END_OFFSET,
        DAILY_COVERAGE_REFRESH_SCHEDULE_INTERVAL,
    ],
)
def test_coverage_refresh_intervals_are_positive_timedeltas(
    interval: timedelta,
) -> None:
    assert isinstance(interval, timedelta)
    assert interval > timedelta(0)


def test_minute_coverage_start_offset_exceeds_parent_refresh_window() -> None:
    """Encodes the slice-167 D4 constraint mechanically.

    ``minute_coverage`` is hierarchical over ``minute_4hour_ohlcv``. A
    ``start_offset`` that does not comfortably exceed the parent's own refresh
    window leaves parent buckets that changed after the coverage cagg last ran
    permanently un-rematerialized — no scheduled run revisits data older than
    ``start_offset``. That is the exact failure that produced the ~79%
    under-materialization slice 163 had to repair.

    Asserted against the measured parent constant, not a literal, so the two
    cannot drift apart.
    """
    assert MINUTE_COVERAGE_REFRESH_START_OFFSET > MINUTE_CAGG_REFRESH_START_OFFSET
    # Strictly greater is not enough on its own -- require real margin, so a
    # future edit cannot shave this down to "parent + one minute" and pass.
    assert MINUTE_COVERAGE_REFRESH_START_OFFSET >= MINUTE_CAGG_REFRESH_START_OFFSET * 7


def test_daily_coverage_start_offset_covers_revision_window() -> None:
    """``daily_coverage`` reads raw ``daily_ohlcv``, which has no refresh policy.

    No parent refresh window to clear, so the binding constraint is the engine's
    two-bucket minimum (asserted below) plus the daily revision window --
    provider restatements and adjustment rebasing.
    """
    assert DAILY_COVERAGE_REFRESH_START_OFFSET >= MINUTE_CAGG_REFRESH_START_OFFSET * 7


@pytest.mark.parametrize(
    ("start_offset", "end_offset"),
    [
        (MINUTE_COVERAGE_REFRESH_START_OFFSET, MINUTE_COVERAGE_REFRESH_END_OFFSET),
        (DAILY_COVERAGE_REFRESH_START_OFFSET, DAILY_COVERAGE_REFRESH_END_OFFSET),
    ],
)
def test_coverage_refresh_window_satisfies_timescale_minimum(
    start_offset: timedelta, end_offset: timedelta
) -> None:
    """TimescaleDB rejects a policy whose window spans under two buckets.

    ``add_continuous_aggregate_policy`` raises ``InvalidParameterValue: policy
    refresh window too small`` unless
    ``start_offset - end_offset >= 2 * bucket``. A refresh only re-materializes
    buckets *fully contained* in its window, so a narrower window can slide into
    a position containing no whole bucket and silently refresh nothing.

    Verified empirically twice, at both widths this project has used:

    - TimescaleDB 2.21.3, 365-day bucket, 4 h end_offset: 730 days rejected,
      731 accepted.
    - TimescaleDB 2.29.1, 7-day bucket, 4 h end_offset (slice 169): 14 days
      rejected, 14 days 4 hours accepted.

    Note what the second measurement pins down: the floor is on the *window*
    (``start_offset - end_offset``), so the smallest usable ``start_offset`` is
    ``2 x bucket + end_offset``, not ``2 x bucket``. Slice 169 initially set
    16 -> 14 days and this assertion caught it before it reached a database,
    which is precisely the job it was written for.

    Asserted here so a change to ``COVERAGE_BUCKET_INTERVAL`` fails at test time
    rather than at migration time against a live database.
    """
    minimum_window = COVERAGE_REFRESH_MIN_WINDOW_BUCKETS * COVERAGE_BUCKET_INTERVAL
    assert start_offset - end_offset >= minimum_window


def test_coverage_start_offsets_exceed_end_offsets() -> None:
    """A refresh window must look further back than it stops -- otherwise the
    policy describes an empty or inverted range."""
    assert MINUTE_COVERAGE_REFRESH_START_OFFSET > MINUTE_COVERAGE_REFRESH_END_OFFSET
    assert DAILY_COVERAGE_REFRESH_START_OFFSET > DAILY_COVERAGE_REFRESH_END_OFFSET


def test_coverage_content_staleness_is_derived_not_literal() -> None:
    """Slice 169 C.3 / criterion 2: the threshold is arithmetic, not a guess.

    ``COVERAGE_CONTENT_STALENESS`` must equal ``COVERAGE_BUCKET_INTERVAL`` plus
    the larger of the two coverage policies' ``end_offset`` values. Computing
    the expectation from the same constants means this fails the moment someone
    hand-edits the threshold back to a literal, which is the drift D5 forbids.

    The bucket-width term is the substance: the open bucket is never
    re-materialized while open, so coverage content can trail its source by a
    full bucket without anything being wrong. The pre-169 derivation
    (``MAX_COVERAGE_SOURCE_STALENESS + end_offset``, 1 d 4 h) omitted it and was
    therefore unreachable at any width compatible with slice 167's purpose --
    it fired permanently, which trains operators to ignore the signal.
    """
    expected = COVERAGE_BUCKET_INTERVAL + max(
        MINUTE_COVERAGE_REFRESH_END_OFFSET, DAILY_COVERAGE_REFRESH_END_OFFSET
    )
    assert COVERAGE_CONTENT_STALENESS == expected


def test_coverage_content_staleness_exceeds_one_bucket() -> None:
    """A full open bucket of content lag must not by itself read as stale.

    This is the same structural tolerance ``COVERAGE_BUCKET_LAG_BUDGET`` grants
    the generic check (D3a), asserted on the content-edge threshold so the two
    signals cannot drift into disagreeing about the same healthy state.
    """
    assert COVERAGE_CONTENT_STALENESS > COVERAGE_BUCKET_INTERVAL


# --- Slice 186: session settings and range-cap derivation inputs -------------


def test_bulk_session_holds_the_historical_values() -> None:
    """The named bulk defaults must equal what every DB class used before 186.

    If this drifts, the CLI and daemon silently change behavior.
    """
    assert DB_BULK_SESSION.work_mem == "512MB"
    assert DB_BULK_SESSION.statement_timeout == "300s"


def test_api_serving_session_is_tighter_than_bulk() -> None:
    assert API_SERVING_SESSION.work_mem == "64MB"
    assert API_SERVING_SESSION.statement_timeout == "20s"
    assert API_SERVING_SESSION != DB_BULK_SESSION


def test_db_session_settings_is_frozen() -> None:
    """Session settings are shared module-level constants; mutation would leak
    across every pool that holds a reference."""
    with pytest.raises(FrozenInstanceError):
        API_SERVING_SESSION.work_mem = "1GB"  # type: ignore[misc]


@pytest.mark.parametrize("granularity", list(Granularity))
def test_bars_per_trading_day_covers_every_granularity(
    granularity: Granularity,
) -> None:
    """A granularity missing from this table would make the admission cap
    (D4) raise a KeyError on a request FastAPI already validated."""
    assert granularity in BARS_PER_TRADING_DAY
    assert BARS_PER_TRADING_DAY[granularity] > 0


@pytest.mark.parametrize(
    ("granularity", "expected"),
    [
        (Granularity.M1, 960.0),
        (Granularity.M5, 192.0),
        (Granularity.M15, 64.0),
        (Granularity.H1, 16.0),
        (Granularity.H4, 4.0),
    ],
)
def test_intraday_bars_per_day_are_derived_not_literal(
    granularity: Granularity, expected: float
) -> None:
    """Pins the derivation, not the numbers: these follow from the measured
    960-minute trading day divided by each bucket width. Correcting the
    measurement must move all five together."""
    assert BARS_PER_TRADING_DAY[granularity] == expected
    assert (
        BARS_PER_TRADING_DAY[granularity]
        == INTRADAY_MINUTES_PER_TRADING_DAY / GRANULARITY_BAR_MINUTES[granularity]
    )


def test_granularity_bar_minutes_covers_only_intraday() -> None:
    """Daily and coarser grains have no minute bucket width; including them
    would make the intraday derivation produce nonsense."""
    assert set(GRANULARITY_BAR_MINUTES) == {
        Granularity.M1,
        Granularity.M5,
        Granularity.M15,
        Granularity.H1,
        Granularity.H4,
    }


def test_range_cap_inputs_are_sane() -> None:
    assert API_MAX_BARS_PER_REQUEST == 75_000
    assert INTRADAY_MINUTES_PER_TRADING_DAY == 960
    assert 0 < TRADING_DAYS_PER_CALENDAR_DAY < 1


# --- Slice 921: minute pass phasing and failure policy ---------------------


def test_minute_trailing_priority_window_type_and_value() -> None:
    assert isinstance(MINUTE_TRAILING_PRIORITY_WINDOW, timedelta)
    assert MINUTE_TRAILING_PRIORITY_WINDOW == timedelta(days=7)


def test_minute_pass_max_consecutive_provider_failures_type_and_value() -> None:
    assert isinstance(MINUTE_PASS_MAX_CONSECUTIVE_PROVIDER_FAILURES, int)
    assert MINUTE_PASS_MAX_CONSECUTIVE_PROVIDER_FAILURES == 5


def test_minute_failure_cap_matches_its_stated_precedent() -> None:
    """The docstring cites PULL_MAX_CONSECUTIVE_PROVIDER_ERRORS as its
    precedent; if one moves without the other, the citation is stale."""
    assert (
        MINUTE_PASS_MAX_CONSECUTIVE_PROVIDER_FAILURES
        == PULL_MAX_CONSECUTIVE_PROVIDER_ERRORS
    )


# --- Slice 921: minute session mass health thresholds ----------------------


def test_minute_session_calendar_type_and_value() -> None:
    assert isinstance(HEALTH_MINUTE_SESSION_CALENDAR, str)
    assert HEALTH_MINUTE_SESSION_CALENDAR == "NYSE"


def test_minute_session_collection_lag_type_and_value() -> None:
    assert isinstance(HEALTH_MINUTE_SESSION_COLLECTION_LAG, timedelta)
    assert HEALTH_MINUTE_SESSION_COLLECTION_LAG == timedelta(hours=3)


def test_minute_session_min_bars_per_minute_type_and_value() -> None:
    assert isinstance(HEALTH_MINUTE_SESSION_MIN_BARS_PER_MINUTE, int)
    assert HEALTH_MINUTE_SESSION_MIN_BARS_PER_MINUTE == 2_500


def test_minute_session_min_symbols_type_and_value() -> None:
    assert isinstance(HEALTH_MINUTE_SESSION_MIN_SYMBOLS, int)
    assert HEALTH_MINUTE_SESSION_MIN_SYMBOLS == 5_000


def test_minute_session_symbol_min_bars_type_and_value() -> None:
    assert isinstance(HEALTH_MINUTE_SESSION_SYMBOL_MIN_BARS, int)
    assert HEALTH_MINUTE_SESSION_SYMBOL_MIN_BARS == 30


def test_minute_session_statement_timeout_type_and_value() -> None:
    assert isinstance(HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT, str)
    assert HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT == "30s"


def test_minute_pass_firing_times_type_and_values() -> None:
    assert isinstance(MINUTE_PASS_FIRING_TIMES_UTC, tuple)
    assert all(isinstance(t, time) for t in MINUTE_PASS_FIRING_TIMES_UTC)
    assert MINUTE_PASS_FIRING_TIMES_UTC == (time(13, 5),)


def test_minute_raw_staleness_limit_covers_a_weekly_cadence() -> None:
    """MT_MINUTE_FIRING_DAYS=Sat leaves the newest bar up to 7 days old; the
    health limit must sit above that plus a holiday and the firing's own
    duration, or a healthy Friday reports as stale."""
    assert HEALTH_MINUTE_RAW_STALE_AFTER > timedelta(days=7 + 2)


def test_minute_session_thresholds_sit_below_their_measurements() -> None:
    """Each floor's docstring cites a measured healthy value; the floor must
    stay below it, or the check fails on a healthy session."""
    measured_bars_per_minute = 5_100  # 2026-08-27, universe-wide
    measured_symbols = 7_259  # same session
    assert HEALTH_MINUTE_SESSION_MIN_BARS_PER_MINUTE < measured_bars_per_minute
    assert HEALTH_MINUTE_SESSION_MIN_SYMBOLS < measured_symbols


def test_symbol_min_bars_is_a_fraction_of_a_regular_session() -> None:
    """A regular session is 390 minutes; the per-symbol floor must be well
    inside it or thinly traded names fail for being thin, not for being
    truncated."""
    regular_session_minutes = 390
    assert 1 < HEALTH_MINUTE_SESSION_SYMBOL_MIN_BARS < regular_session_minutes


# --- Slice 178: minute volume against daily volume ---


def test_overnight_volume_first_session_type_and_value() -> None:
    assert isinstance(OVERNIGHT_VOLUME_FIRST_SESSION, date)
    assert OVERNIGHT_VOLUME_FIRST_SESSION == date(2026, 12, 7)


def test_minute_volume_symbol_thresholds() -> None:
    assert MINUTE_VOLUME_LIQUID_MIN_SHARES == 1_000_000
    assert MINUTE_VOLUME_MIN_SYMBOLS == 500


def test_minute_volume_band_and_limit_are_exact_decimals() -> None:
    assert isinstance(MINUTE_VOLUME_RATIO_MIN, Decimal)
    assert MINUTE_VOLUME_RATIO_MIN == Decimal("0.95")
    assert MINUTE_VOLUME_RATIO_MAX == Decimal("1.05")
    assert MINUTE_VOLUME_MAX_OUT_OF_BAND == Decimal("0.25")


def test_minute_volume_limit_sits_between_its_measurements() -> None:
    """Daily revisions alone reach 8.1%; the least wrong faulty session, 52.8%."""
    assert Decimal("0.081") < MINUTE_VOLUME_MAX_OUT_OF_BAND < Decimal("0.528")


def test_scorecard_repeat_thresholds() -> None:
    """Copies measured differ by up to 1.96%."""
    assert SCORECARD_REPEAT_MIN_DAILY_SHARE == Decimal("0.005")
    assert SCORECARD_REPEAT_VOLUME_TOLERANCE == Decimal("0.02")


def test_scorecard_symbols_and_sessions() -> None:
    assert SCORECARD_SYMBOLS == ("JPM", "XOM", "IBM", "AAPL", "IWM")
    assert SCORECARD_SESSIONS == (
        date(2026, 12, 1),
        date(2026, 11, 27),
        date(2026, 12, 8),
    )


def test_alpaca_fetch_limits() -> None:
    assert ALPACA_TRADES_PAGE_LIMIT == 10_000
    assert ALPACA_MAX_PAGES_PER_SYMBOL == 500
    assert ALPACA_TRADES_DELAY == timedelta(minutes=15)
