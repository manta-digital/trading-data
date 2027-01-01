"""Who may call Polygon: one process at a time (slice 195 D1).

The free plan's five calls a minute are the account's, and each client spaces only its
own calls. So whatever calls Polygon goes through :func:`polygon_session`, which holds
a session advisory lock for as long as the client is in use.
"""

from __future__ import annotations

import sys
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from itertools import takewhile
from pathlib import Path
from typing import Any, Final

import psycopg

from manta_trading.api.polygon import PolygonClient
from manta_trading.constants import POLYGON_LOCK_KEY

_NAME_MAX: Final = 63
"""What PostgreSQL keeps of an application name."""

# A bigint key is split over two columns; objsubid 1 marks that form.
_HOLDER: Final = """
SELECT activity.pid, activity.application_name
FROM pg_locks AS held
JOIN pg_stat_activity AS activity USING (pid)
WHERE held.locktype = 'advisory'
  AND held.granted
  AND held.objsubid = 1
  AND (held.classid::bigint << 32) | held.objid::bigint = %s
  AND held.database = (SELECT oid FROM pg_database WHERE datname = current_database())
"""


class PolygonLockHeldError(RuntimeError):
    """Another process is calling Polygon; the message names it."""


@contextmanager
def polygon_session(database_url: str, api_key: str) -> Iterator[PolygonClient]:
    """The Polygon client, for as long as no other process has one.

    Raises :class:`PolygonLockHeldError` at once when one does. The lock ends with its
    connection, so a killed process leaves none behind.
    """
    with psycopg.connect(
        database_url, autocommit=True, application_name=_command(sys.argv)
    ) as conn:
        taken = conn.execute("SELECT pg_try_advisory_lock(%s)", (POLYGON_LOCK_KEY,))
        if taken.fetchone() != (True,):
            raise PolygonLockHeldError(_describe_holder(conn))
        yield PolygonClient(api_key)


def _describe_holder(conn: psycopg.Connection[Any]) -> str:
    holder = conn.execute(_HOLDER, (POLYGON_LOCK_KEY,)).fetchone()
    if holder is None:
        return "another process was calling Polygon and has just ended; try again"
    pid, name = holder
    return (
        f"another process is calling Polygon: {name or 'unnamed'} (database pid {pid})"
    )


def _command(argv: Sequence[str]) -> str:
    """The first words of a command line: ``mt data daemon run``."""
    words = takewhile(lambda word: not word.startswith("-"), argv[1:])
    return " ".join([Path(argv[0]).name, *words])[:_NAME_MAX]


__all__ = ["PolygonLockHeldError", "polygon_session"]
