"""SQL of migration 079: what the nightly accuracy check found (issue #1)."""

from __future__ import annotations


def session_accuracy_sql() -> str:
    """Create the table, one row for each checked session. Idempotent."""
    return """
        CREATE TABLE IF NOT EXISTS session_accuracy (
            session_date     DATE        PRIMARY KEY,
            checked_at       TIMESTAMPTZ NOT NULL,
            volume_symbols   INTEGER     NOT NULL,
            volume_off       INTEGER     NOT NULL,
            price_symbols    INTEGER     NOT NULL,
            price_off        INTEGER     NOT NULL,
            extended_bars    INTEGER     NOT NULL,
            extended_off     INTEGER     NOT NULL,
            extended_far_off INTEGER     NOT NULL,
            examples         TEXT        NOT NULL
        );
    """


__all__ = ["session_accuracy_sql"]
