"""The steps of one daily pass: a step that raises stops no other (slice 195)."""

from __future__ import annotations

from collections.abc import Callable

from manta_trading.logging import get_logger

_logger = get_logger(__name__)


class DailySteps:
    """Runs the steps of one pass and remembers which of them raised."""

    def __init__(self) -> None:
        self.failures: list[str] = []
        """``step: error type`` of each step that raised. Never the error's text, which
        can hold an address with a key."""

    def run[T](self, name: str, step: Callable[[], T]) -> T | None:
        """The result of ``step``, or None if it raised."""
        try:
            return step()
        except Exception as exc:
            # Isolation boundary: the later steps do not depend on this one, and the
            # pass row says FAILED with the step's name.
            _logger.exception("daily pass: the step %r raised — continuing", name)
            self.failures.append(f"{name}: {type(exc).__name__}")
            return None

    @property
    def detail(self) -> str:
        """The failures in one line, for the pass row."""
        return "; ".join(self.failures)


__all__ = ["DailySteps"]
