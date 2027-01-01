"""What a source says about an index, and how it is downloaded (slice 195 D5)."""

from __future__ import annotations

import csv
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from enum import StrEnum
from typing import Final

import httpx

from manta_trading.api.http_retry import RetryPolicy, request_with_retry
from manta_trading.api.polygon import DailyBar

_DATE: Final = "date"
_DATE_FORMAT: Final = "%m/%d/%Y"
_NO_VOLUME: Final = Decimal(0)

THREE_TRIES: Final = RetryPolicy(
    retries=2,
    backoff_seconds=[2.0, 5.0],
    retryable_status_codes=frozenset({403, 429, 500, 502, 503, 504}),
    retryable_errors=(httpx.TransportError,),
)
"""How Cboe and the Treasury are asked. A refusal is tried again as well: both sites
sit behind a network that now and then turns a client away."""


class IndexSourceError(RuntimeError):
    """A source did not answer, or its answer cannot be used."""

    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


class AnswerState(StrEnum):
    """How far an answer reaches."""

    CURRENT = "current"
    BEHIND = "behind"
    """The newest session is not in it yet, which is usual in the evening."""
    BROKEN = "broken"
    """It ends more than one session before the newest bar we hold."""


@dataclass(frozen=True)
class IndexAnswer:
    """One index's values by day."""

    bars: Mapping[date, DailyBar]
    close_only: bool
    """Open, high and low are the close, because the source has no other."""

    def state(self, sessions: Sequence[date], stored_until: date | None) -> AnswerState:
        """How far it reaches, against the completed ``sessions`` and our newest bar.

        That bar can be EODHD's, and so one session newer than the source.
        """
        last = max(self.bars, default=date.min)
        missing = [day for day in sessions if day > last]
        if not missing:
            return AnswerState.CURRENT
        held = sum(day <= stored_until for day in missing) if stored_until else 0
        return AnswerState.BROKEN if held > 1 else AnswerState.BEHIND


def index_bar(bar: DailyBar, scale: Decimal) -> DailyBar:
    """``bar`` in our units. No free source has an index's volume, so it is 0."""
    return DailyBar(
        bar.open * scale,
        bar.high * scale,
        bar.low * scale,
        bar.close * scale,
        _NO_VOLUME,
    )


def close_only_bar(close: Decimal) -> DailyBar:
    """The bar of an index whose source has just the close."""
    return DailyBar(close, close, close, close, _NO_VOLUME)


async def download(client: httpx.AsyncClient, url: str, policy: RetryPolicy) -> str:
    """The text at ``url``, asked for as often as ``policy`` says."""
    try:
        response = await request_with_retry(client, "GET", url, policy)
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        raise IndexSourceError(f"{url} was answered with {status}", status) from exc
    except (httpx.TransportError, httpx.TooManyRedirects) as exc:
        raise IndexSourceError(f"no answer from {url}: {exc!r}") from exc
    return response.text


def read_table(text: str) -> tuple[frozenset[str], dict[date, dict[str, str]]]:
    """The columns of a file with a ``date`` column, and its rows by day.

    Column names are in lower case. Raises :class:`IndexSourceError` for anything that
    is no such file, an HTML page above all.
    """
    lines = csv.reader(text.lstrip("\ufeff").splitlines(), skipinitialspace=True)
    header = [name.strip().lower() for name in next(lines, [])]
    if _DATE not in header:
        raise IndexSourceError(f"no date column in {','.join(header)[:80]!r}")
    rows: dict[date, dict[str, str]] = {}
    for line in lines:
        if not any(line):
            continue
        if len(line) != len(header):
            raise IndexSourceError(f"{len(header)} columns, but the line {line!r}")
        row = dict(zip(header, line, strict=True))
        try:
            day = datetime.strptime(row[_DATE].strip(), _DATE_FORMAT).date()
        except ValueError as exc:
            raise IndexSourceError(f"no date: {row[_DATE]!r}") from exc
        rows[day] = row
    return frozenset(header) - {_DATE}, rows


def read_number(text: str) -> Decimal | None:
    """The number in a field, or ``None`` if it is empty."""
    if not text.strip():
        return None
    try:
        number = Decimal(text.strip())
    except InvalidOperation as exc:
        raise IndexSourceError(f"no number: {text!r}") from exc
    if not number.is_finite():
        raise IndexSourceError(f"no number: {text!r}")
    return number


__all__ = [
    "THREE_TRIES",
    "AnswerState",
    "IndexAnswer",
    "IndexSourceError",
    "close_only_bar",
    "download",
    "index_bar",
    "read_number",
    "read_table",
]
