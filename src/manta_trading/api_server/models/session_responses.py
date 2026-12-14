"""The session bars response for ``GET /api/v1/bars/{symbol}`` (slice 174 D9).

Only a session request (``session=regular|extended``) returns ``session_date``
and ``phase``; they are the only fields a default request's bars do not have.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import cast

import pandas as pd

from manta_trading.api_server.models.responses import (
    AppliedEquityBarParams,
    BarRecord,
    BarsResponse,
    bar_values,
)
from manta_trading.constants import SessionPhase


class SessionBarRecord(BarRecord):
    """A session-aligned bar. ``timestamp`` is the bucket's start; the last bar
    of a phase can be shorter than the granularity, and ``period_end`` says where
    it ends. ``closing_print`` is always ``false``."""

    period_end: datetime
    """Where the bar ends: one granularity after ``timestamp``, or the end of
    its phase when that comes first."""
    session_date: date
    """The exchange session the bar belongs to (its date in the calendar's zone)."""
    phase: SessionPhase
    """``pre``, ``regular`` or ``post``; a bar never crosses a phase."""


class SessionBarsResponse(BarsResponse):
    """Response body for a session request to ``GET /api/v1/bars/{symbol}``."""

    bars: list[SessionBarRecord]  # type: ignore[assignment]

    @classmethod
    def from_dataframe(
        cls,
        symbol: str,
        df: pd.DataFrame,
        *,
        applied: AppliedEquityBarParams,
        is_stale: bool,
    ) -> SessionBarsResponse:
        """Build from ``get_session_bars``' frame (OHLCV, ``session_date``,
        ``phase``, ``period_end``, ``closing_print``, indexed by bucket
        start)."""
        bars = [
            SessionBarRecord(
                **bar_values(idx, row),
                period_end=cast(pd.Timestamp, row["period_end"]).to_pydatetime(),
                session_date=row["session_date"],
                phase=SessionPhase(row["phase"]),
            )
            for idx, row in df.iterrows()
        ]
        return cls(
            symbol=symbol,
            granularity=applied.granularity,
            adjusted=applied.adjusted,
            prints=applied.prints,
            is_stale=is_stale,
            applied=applied,
            count=len(bars),
            bars=bars,
        )
