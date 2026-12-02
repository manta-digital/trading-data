"""Pydantic response models for ``GET /api/v1/quotes`` (slice 191).

``quote_rows`` computes in quantized ``Decimal`` and converts each value to
``float`` as it builds the row, so prices go out as JSON numbers.
"""

from __future__ import annotations

from datetime import date  # noqa: TC003 — pydantic needs the runtime type

from pydantic import BaseModel, ConfigDict

from manta_trading.constants import QuoteBasis, QuoteStatus


class Quote(BaseModel):
    """One requested symbol's row. Every field is present; nullable ones are
    ``null`` when they do not apply (D3)."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    symbol: str
    status: QuoteStatus
    """Checked in order, first match wins: ``unknown_symbol``,
    ``no_recent_close``, ``realtime_unavailable``, ``ok``."""
    basis: QuoteBasis | None
    """``daily_close`` (raw latest close, split-adjusted previous close) on
    rows with prices; ``null`` otherwise."""
    session_date: date | None
    """The trading day ``close`` belongs to."""
    previous_session_date: date | None
    """The trading day ``previous_close`` belongs to."""
    close: float | None
    previous_close: float | None
    """Put on the latest session's share basis: splits between the two
    sessions applied, dividends never."""
    change: float | None
    change_pct: float | None
    volume: int | None


class QuotesResponse(BaseModel):
    """One row per distinct requested symbol, in request order."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    expected_session_date: date | None
    """The latest NYSE session whose daily close should be stored by now; a
    row with an older ``session_date`` is behind. ``null`` means the server's
    trading calendar is damaged; the rows are still current as of their
    ``session_date``."""
    count: int
    quotes: list[Quote]
