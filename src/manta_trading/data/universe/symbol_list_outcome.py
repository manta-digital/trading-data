"""The symbol-list run's guard and outcome mapping, as pure functions (slice 176).

D6 (a collapsed list refuses the run) and D1/D2 (which outcome a run closes
with). No I/O, so each rule is tested without a database.
"""

from __future__ import annotations

from collections.abc import Sequence

import httpx

from manta_trading.constants import SYMBOL_LIST_MAX_DELIST_FRACTION
from manta_trading.data.acquisition.pass_runs import PassRunOutcome
from manta_trading.data.universe.eodhd_symbol_list_client import (
    EodhdAccessError,
    EodhdSchemaError,
)
from manta_trading.data.universe.reused_tickers import PendingTicker

#: A list fetch failing with one of these means the provider, not us: the run
#: closes ``PROVIDER_UNAVAILABLE`` rather than ``FAILED``.
PROVIDER_ERRORS: tuple[type[Exception], ...] = (
    EodhdAccessError,
    EodhdSchemaError,
    httpx.HTTPError,
)


def delist_guard_refusal(marks: int, active_rows: int) -> str | None:
    """The reason to refuse the run, or None when it may write (D6).

    ``marks`` is the number of rows the diff would mark delisted and
    ``active_rows`` the number of active rows here. The guard does not apply
    when there are no active rows (an empty table takes the whole universe).
    """
    if active_rows == 0:
        return None
    if marks / active_rows <= SYMBOL_LIST_MAX_DELIST_FRACTION:
        return None
    return (
        f"refused: {marks:,} of {active_rows:,} active rows would be marked "
        f"delisted ({marks / active_rows:.0%}, limit "
        f"{SYMBOL_LIST_MAX_DELIST_FRACTION:.0%}); nothing was written"
    )


def outcome_for(pending: Sequence[PendingTicker]) -> PassRunOutcome:
    """COMPLETE, or INCOMPLETE when any ticker is pending. Refused tickers do
    not change the outcome (D2)."""
    return PassRunOutcome.INCOMPLETE if pending else PassRunOutcome.COMPLETE


def outcome_for_error(exc: BaseException) -> PassRunOutcome:
    """PROVIDER_UNAVAILABLE for a list-fetch provider error, else FAILED."""
    if isinstance(exc, PROVIDER_ERRORS):
        return PassRunOutcome.PROVIDER_UNAVAILABLE
    return PassRunOutcome.FAILED
