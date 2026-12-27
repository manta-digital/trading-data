"""``minute_session_loads``: which sessions hold trade-built bars (slice 180 D4)."""

from __future__ import annotations

from enum import StrEnum


class SessionLoadStatus(StrEnum):
    """What became of a session.

    SQL cross-reference: ``minute_session_loads.status``. Migration 074 renders
    the CHECK constraint from this enum.
    """

    LOADED = "loaded"
    """From 2026-12-07 on: there were no other bars worth keeping."""

    REPLACED = "replaced"
    """History: the trade-built bars are better and took the stored ones' place."""

    KEPT = "kept"
    """History: the stored bars are at least as good. Not tried again."""


PUBLISHED_STATUSES = frozenset({SessionLoadStatus.LOADED, SessionLoadStatus.REPLACED})
"""The session's stored bars are the trade-built ones."""


class StageResult(StrEnum):
    """What the pull of one symbol for one session gave.

    SQL cross-reference: ``minute_stage_symbols.result``. Migration 074 renders
    the CHECK constraint from this enum.
    """

    BARS = "bars"
    NO_TRADES = "no_trades"
    NO_SPELLING = "no_spelling"
    """The ticker has no valid spelling at Alpaca (D8), so it was not asked for."""

    REFUSED = "refused"
    """Alpaca calls the ticker malformed."""


__all__ = ["PUBLISHED_STATUSES", "SessionLoadStatus", "StageResult"]
