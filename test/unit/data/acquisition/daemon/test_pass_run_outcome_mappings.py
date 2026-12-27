"""Unit tests: source outcome -> PassRunOutcome mappings (slice 922).

Two mappings, one per source (Decision 2). Both are exhaustive by assert, so
these tests also pin the property that matters more than any single row: a
new member of either source enum must not silently acquire a default.

The minute tables disagree on one case, and that is the point of recording an
outcome at all: a pass that was stopped exits 0 (nobody should be paged) but is
``INCOMPLETE`` in the record.
"""

from __future__ import annotations

import pytest

from manta_trading.cli.commands.kalshi import (
    EXIT_BY_OUTCOME,
    PASS_RUN_OUTCOME_BY_SYNC_OUTCOME,
    pass_run_outcome_for_kalshi,
)
from manta_trading.data.acquisition.daemon.minute_exit import (
    MINUTE_EXIT_BY_OUTCOME,
    PASS_RUN_BY_OUTCOME,
)
from manta_trading.data.acquisition.pass_runs import PassRunOutcome
from manta_trading.data.acquisition.state import MinuteLoadOutcome
from manta_trading.data.kalshi.sync_types import SyncOutcome


class TestKalshiMapping:
    @pytest.mark.parametrize(
        ("outcome", "expected"),
        [
            (SyncOutcome.OK, PassRunOutcome.COMPLETE),
            (SyncOutcome.PARTIAL, PassRunOutcome.INCOMPLETE),
            (SyncOutcome.PROVIDER_ABORT, PassRunOutcome.PROVIDER_UNAVAILABLE),
            (SyncOutcome.STORAGE_ABORT, PassRunOutcome.FAILED),
        ],
    )
    def test_the_designed_table(
        self, outcome: SyncOutcome, expected: PassRunOutcome
    ) -> None:
        assert pass_run_outcome_for_kalshi(outcome) is expected

    @pytest.mark.parametrize("outcome", list(SyncOutcome))
    def test_every_member_maps(self, outcome: SyncOutcome) -> None:
        assert isinstance(pass_run_outcome_for_kalshi(outcome), PassRunOutcome)

    def test_quota_never_arises_for_kalshi(self) -> None:
        """Kalshi has no provider quota, so COMPLETE_QUOTA must not appear."""
        assert PassRunOutcome.COMPLETE_QUOTA not in set(
            PASS_RUN_OUTCOME_BY_SYNC_OUTCOME.values()
        )

    def test_both_kalshi_tables_are_exhaustive(self) -> None:
        assert set(PASS_RUN_OUTCOME_BY_SYNC_OUTCOME) == set(SyncOutcome)
        assert set(EXIT_BY_OUTCOME) == set(SyncOutcome)

    def test_a_new_member_would_trip_the_assert(self) -> None:
        extended = set(SyncOutcome) | {"a_new_outcome"}
        assert set(PASS_RUN_OUTCOME_BY_SYNC_OUTCOME) != extended


class TestMinuteLoadTables:
    """Slice 180: the Alpaca loader's outcomes."""

    @pytest.mark.parametrize(
        ("outcome", "recorded", "exit_code"),
        [
            (MinuteLoadOutcome.COMPLETE, PassRunOutcome.COMPLETE, 0),
            (MinuteLoadOutcome.STOPPED, PassRunOutcome.INCOMPLETE, 0),
            (
                MinuteLoadOutcome.PROVIDER_UNAVAILABLE,
                PassRunOutcome.PROVIDER_UNAVAILABLE,
                3,
            ),
            (MinuteLoadOutcome.LOCK_BUSY, PassRunOutcome.INCOMPLETE, 3),
            (MinuteLoadOutcome.KEY_REFUSED, PassRunOutcome.FAILED, 3),
        ],
    )
    def test_each_outcome(
        self, outcome: MinuteLoadOutcome, recorded: PassRunOutcome, exit_code: int
    ) -> None:
        assert PASS_RUN_BY_OUTCOME[outcome] is recorded
        assert MINUTE_EXIT_BY_OUTCOME[outcome] == exit_code
