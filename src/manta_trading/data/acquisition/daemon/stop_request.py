"""How a running pass is asked to stop (slice 180 D10).

``SIGTERM`` calls :meth:`StopRequest.request`. Between two requests to the
provider the pass sees it at once. A publish runs for minutes inside single
statements, so those are cancelled, and the transaction rolls back.
"""

from __future__ import annotations

import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from typing import Any, Final

import psycopg

from manta_trading.logging import get_logger

_logger = get_logger(__name__)

_POLL_S: Final = 0.2
"""How often a watched connection's stop flag is looked at."""


class StopRequest:
    """A flag, a deadline, and the statement to cancel."""

    def __init__(
        self, *, clock: Callable[[], datetime] = lambda: datetime.now(UTC)
    ) -> None:
        self._clock = clock
        self._requested = False
        self.deadline: datetime | None = None
        """Nothing new is started from this time on. ``None``: no limit."""

    @property
    def requested(self) -> bool:
        """Whether someone asked. A deadline that has passed is not a request."""
        return self._requested

    def request(self) -> None:
        """Ask the pass to stop, and have a cancellable statement cancelled.

        Safe in a signal handler: it only sets the flag, takes no lock and waits
        for nothing. The cancelling is done by the thread of :meth:`cancels`.
        """
        self._requested = True

    def should_continue(self) -> bool:
        """Whether to start anything new."""
        in_time = self.deadline is None or self._clock() < self.deadline
        return in_time and not self._requested

    @contextmanager
    def cancels(self, conn: psycopg.Connection[Any]) -> Iterator[None]:
        """Cancel what runs on ``conn`` inside this block once a stop is requested.

        It is cancelled again until the block ends. A cancel that arrives between
        two statements does nothing, and the next one would run to its end.
        """
        ended = threading.Event()

        def watch() -> None:
            while not ended.wait(_POLL_S):
                if self._requested:
                    _cancel(conn)

        watcher = threading.Thread(target=watch, name="stop-request", daemon=True)
        watcher.start()
        try:
            yield
        finally:
            ended.set()
            watcher.join()


def _cancel(conn: psycopg.Connection[Any]) -> None:
    try:
        conn.cancel_safe()
    except psycopg.Error as exc:
        # The server could not be told. The watcher tries again, and if the
        # connection is gone the statement's own error ends the block.
        _logger.warning("could not cancel the running statement: %s", exc)


__all__ = ["StopRequest"]
