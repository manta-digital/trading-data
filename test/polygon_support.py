"""Polygon's saved answers for the tests of slice 195."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import UTC, date, datetime
from pathlib import Path

import httpx

from manta_trading.api.http_retry import RetryPolicy
from manta_trading.api.polygon import PolygonClient

FIXTURES = Path(__file__).parent / "fixtures" / "polygon"

THURSDAY = date(2026, 12, 17)
FRIDAY = date(2026, 12, 18)
"""The two sessions whose answers are saved. Both closed at 21:00 UTC."""


def saved(name: str) -> str:
    return (FIXTURES / f"{name}.json").read_text(encoding="utf-8")


def closed_at(session: date) -> datetime:
    """The regular close of a winter session."""
    return datetime(session.year, session.month, session.day, 21, tzinfo=UTC)


def no_wait(retries: int = 4) -> RetryPolicy:
    """Polygon's retries without the pauses."""
    return RetryPolicy(
        retries=retries,
        backoff_seconds=[0.0] * max(retries, 1),
        retryable_errors=(httpx.TransportError,),
    )


def client_for(
    answer: Callable[[httpx.Request], httpx.Response],
    *,
    now: datetime,
    retries: int = 4,
) -> PolygonClient:
    """A client whose calls ``answer`` serves, without any pause, at ``now``."""

    async def sleep(_seconds: float) -> None:
        return None

    return PolygonClient(
        "a-key",
        policy=no_wait(retries),
        transport=httpx.MockTransport(answer),
        sleep=sleep,
        now=lambda: now,
    )


def serve(answers: Mapping[str, httpx.Response | str]) -> Callable[..., httpx.Response]:
    """Answers by the last part of the path; a text is sent with status 200."""

    def answer(request: httpx.Request) -> httpx.Response:
        found = answers[request.url.path.rsplit("/", 1)[-1]]
        return httpx.Response(200, text=found) if isinstance(found, str) else found

    return answer
