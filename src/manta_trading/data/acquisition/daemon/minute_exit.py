"""What the end of a minute load means to systemd and to ``pass_runs`` (180 D10).

Both tables answer for every :class:`MinuteLoadOutcome`. They differ in one place:
a pass that was stopped with sessions left did what it was asked, so it exits 0,
but its row says ``INCOMPLETE``.
"""

from __future__ import annotations

from typing import Final

from manta_trading.data.acquisition.pass_runs import PassRunOutcome
from manta_trading.data.acquisition.state import MinuteLoadOutcome

MINUTE_EXIT_OK: Final = 0
"""The pass did what the firing exists to do, or was asked to stop."""

MINUTE_EXIT_PASS_INCOMPLETE: Final = 3
"""The pass failed with sessions left to load. Chosen as 3 to match kalshi.py's
EXIT_SYNC_PARTIAL — the same meaning at the same code."""

MINUTE_EXIT_BY_OUTCOME: Final[dict[MinuteLoadOutcome, int]] = {
    MinuteLoadOutcome.COMPLETE: MINUTE_EXIT_OK,
    MinuteLoadOutcome.STOPPED: MINUTE_EXIT_OK,
    MinuteLoadOutcome.PROVIDER_UNAVAILABLE: MINUTE_EXIT_PASS_INCOMPLETE,
    MinuteLoadOutcome.LOCK_BUSY: MINUTE_EXIT_PASS_INCOMPLETE,
    MinuteLoadOutcome.KEY_REFUSED: MINUTE_EXIT_PASS_INCOMPLETE,
}

PASS_RUN_BY_OUTCOME: Final[dict[MinuteLoadOutcome, PassRunOutcome]] = {
    MinuteLoadOutcome.COMPLETE: PassRunOutcome.COMPLETE,
    MinuteLoadOutcome.STOPPED: PassRunOutcome.INCOMPLETE,
    MinuteLoadOutcome.PROVIDER_UNAVAILABLE: PassRunOutcome.PROVIDER_UNAVAILABLE,
    MinuteLoadOutcome.LOCK_BUSY: PassRunOutcome.INCOMPLETE,
    MinuteLoadOutcome.KEY_REFUSED: PassRunOutcome.FAILED,
}

# A new outcome must not silently exit 0 or record COMPLETE.
for _table in (MINUTE_EXIT_BY_OUTCOME, PASS_RUN_BY_OUTCOME):
    assert set(_table) == set(MinuteLoadOutcome), (
        "a minute exit table is not exhaustive — update it after adding a "
        "MinuteLoadOutcome member"
    )


__all__ = [
    "MINUTE_EXIT_BY_OUTCOME",
    "MINUTE_EXIT_OK",
    "MINUTE_EXIT_PASS_INCOMPLETE",
    "PASS_RUN_BY_OUTCOME",
]
