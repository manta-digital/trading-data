"""SQL of migration 080: what the nightly accuracy check found (issue #1)."""

from __future__ import annotations


def session_accuracy_sql(app_role: str) -> str:
    """Create the table, one row for each checked session. Idempotent.

    ``app_role`` runs the nightly pass. It is granted here what
    ``provision_roles.sql`` lists, so that a deploy needs no second step; a test
    database may lack the role.
    """
    return f"""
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

        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = '{app_role}') THEN
                GRANT SELECT, INSERT, UPDATE, DELETE ON session_accuracy TO {app_role};
            END IF;
        END
        $$;
    """


__all__ = ["session_accuracy_sql"]
