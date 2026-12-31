"""The index sources' saved answers for the tests of slice 195."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from pathlib import Path

import httpx

from manta_trading.api.http_retry import RetryPolicy
from manta_trading.data.acquisition.index_bars.answers import THREE_TRIES

FIXTURES = Path(__file__).parent / "fixtures"

NO_PAUSE = RetryPolicy(
    retries=THREE_TRIES.retries,
    backoff_seconds=[0.0] * THREE_TRIES.retries,
    retryable_status_codes=THREE_TRIES.retryable_status_codes,
    retryable_errors=THREE_TRIES.retryable_errors,
)
"""The downloads' three tries without the pauses."""


def cboe_file(code: str) -> str:
    return (FIXTURES / "cboe" / f"{code}_History.csv").read_text(encoding="utf-8")


def yields_file(year: int) -> str:
    return (FIXTURES / "treasury" / f"yields_{year}.csv").read_text(encoding="utf-8")


def web(
    answers: Mapping[str, str | httpx.Response | Exception],
    asked: list[str] | None = None,
) -> Callable[[httpx.Request], httpx.Response]:
    """Answers by a part of the URL; a text is sent with status 200."""

    def answer(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        if asked is not None:
            asked.append(url)
        found = next(found for part, found in answers.items() if part in url)
        if isinstance(found, Exception):
            raise found
        return httpx.Response(200, text=found) if isinstance(found, str) else found

    return answer
