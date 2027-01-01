"""Find the tickers EODHD has handed to a new company (slice 176 D2).

Two parts. ``match_date``, ``is_previous_holder`` and ``classify_ticker`` are the
rule of D2 as pure functions over bars already in hand. ``find_moves`` fetches
those bars (our stored closes from ``daily_ohlcv``, EODHD's history of the
``_old`` twin, and one date under the ticker) and returns what to move.
"""

from __future__ import annotations

import time
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Any

import httpx
import psycopg

from manta_trading.api.eodhd_sync import (
    QuotaBucketMisconfiguredError,
    eodhd_get,
    redact_token,
)
from manta_trading.constants import DAILY_OHLCV_TABLE
from manta_trading.data.acquisition.daemon.bar_prices import (
    UNUSABLE_BAR_ERRORS,
    parse_ohlc_prices,
)
from manta_trading.data.acquisition.quota import CallType, QuotaWaitAborted
from manta_trading.data.eodhd_ticker import eodhd_ticker
from manta_trading.data.universe.move_history import MoveKind, TickerMove
from manta_trading.logging import get_logger

_logger = get_logger(__name__)

_EODHD_BASE = "https://eodhd.com/api"
_SAME_CLOSE = Decimal("0.005")
"""Closes within this share are the same. Ours come from the trades, while EODHD
rounds: two sources of one company are rarely equal to the fourth decimal."""

_HALF_A_CENT = Decimal("0.0051")
"""What EODHD's rounding can take from a price below $1."""

_COMPARED_DAYS = 5
"""The newest days both have. Most must agree: one close near another is no proof."""

DEADLINE_ERROR_TYPE = "DeadlineExceeded"
"""The pending error type of a ticker the run's budget never reached."""


class _BudgetExhaustedError(Exception):
    """The run's deadline passed before every ticker was checked."""


class EodhdCallFailedError(Exception):
    """A comparison call returned a status that is neither bars nor "no bar"."""

    def __init__(self, url: str, status: int) -> None:
        super().__init__(f"EODHD returned HTTP {status} for {redact_token(url)}")
        self.status = status


class EodhdAllowanceSpentError(EodhdCallFailedError):
    """HTTP 402: the account's allowance is spent, so every further call fails
    too; the checks end rather than call once per remaining ticker."""


class Verdict(StrEnum):
    """What the rule decided for one ticker."""

    NO_MOVE = "no_move"
    RENAME = "rename"
    SPLIT = "split"
    REFUSED = "refused"


class RefusalReason(StrEnum):
    """Why a ticker is refused (D2)."""

    MULTIPLE_CANDIDATES = "multiple_candidates"
    DELISTED_WITH_LATER_BARS = "delisted_with_later_bars"


@dataclass(frozen=True)
class Classification:
    """The rule's verdict for one ticker, from its qualifying twins."""

    verdict: Verdict
    twin_code: str | None = None
    """The previous holder, for a rename or a split."""
    cutoff_day: date | None = None
    """The holder's last bar date, for a split."""
    candidates: tuple[str, ...] = ()
    reason: RefusalReason | None = None
    last_bar: date | None = None
    """For a refusal because of later bars: the one candidate's last bar date."""


@dataclass(frozen=True)
class RefusedTicker:
    """A ticker the rule cannot name a holder for; nothing moves."""

    ticker: str
    reason: RefusalReason
    candidates: tuple[str, ...]
    last_bar: date | None = None


@dataclass(frozen=True)
class PendingTicker:
    """A ticker whose check could not finish; the next run retries it."""

    ticker: str
    error_type: str


@dataclass
class MoveSearch:
    """What ``find_moves`` decided for every ticker with a new twin."""

    moves: list[TickerMove] = field(default_factory=list)
    refused: list[RefusedTicker] = field(default_factory=list)
    pending: list[PendingTicker] = field(default_factory=list)
    twins_not_holder: int = 0


def _is_same(ours: Decimal, theirs: Decimal) -> bool:
    return abs(ours - theirs) <= max(_SAME_CLOSE * abs(ours), _HALF_A_CENT)


def match_date(
    stored: Mapping[date, Decimal], twin_history: Mapping[date, Decimal]
) -> date | None:
    """D2 steps 1-3: the date ``p`` on which the twin serves our stored close.

    ``stored`` is the daily closes held under the ticker, ``twin_history`` the
    twin's EODHD closes. None when the twin has no bars, nothing is stored on or
    before its last bar ``L``, or the closes on ``p`` or on most of the days just
    before it differ.
    """
    if not twin_history:
        return None
    last_bar = max(twin_history)
    earlier = [day for day in stored if day <= last_bar]
    if not earlier:
        return None
    day = max(earlier)
    served = twin_history.get(day)
    if served is None or not _is_same(stored[day], served):
        return None
    shared = sorted(twin_history.keys() & set(earlier))[-_COMPARED_DAYS:]
    same = sum(_is_same(stored[one], twin_history[one]) for one in shared)
    return day if 2 * same > len(shared) else None


def is_previous_holder(
    stored: Mapping[date, Decimal],
    twin_history: Mapping[date, Decimal],
    served_close: Decimal | None,
) -> bool:
    """D2 steps 1-5. ``served_close`` is the close ``/eod/X`` returns for ``p``,
    None when EODHD returns no bar for that date."""
    day = match_date(stored, twin_history)
    if day is None:
        return False
    return served_close is None or not _is_same(stored[day], served_close)


def classify_ticker(
    holders: Mapping[str, date], stored: Mapping[date, Decimal], *, row_delisted: bool
) -> Classification:
    """Rename, split or refuse, from the twins that qualified.

    ``holders`` maps each qualifying twin code to its last bar date ``L``.
    """
    if not holders:
        return Classification(Verdict.NO_MOVE)
    candidates = tuple(sorted(holders))
    if len(candidates) > 1:
        return Classification(
            Verdict.REFUSED,
            candidates=candidates,
            reason=RefusalReason.MULTIPLE_CANDIDATES,
        )
    twin_code = candidates[0]
    last_bar = holders[twin_code]
    if max(stored) <= last_bar:
        return Classification(
            Verdict.RENAME, twin_code=twin_code, candidates=candidates
        )
    if row_delisted:
        return Classification(
            Verdict.REFUSED,
            candidates=candidates,
            reason=RefusalReason.DELISTED_WITH_LATER_BARS,
            last_bar=last_bar,
        )
    return Classification(
        Verdict.SPLIT, twin_code=twin_code, cutoff_day=last_bar, candidates=candidates
    )


def _fetch_closes(http: httpx.Client, url: str) -> dict[date, Decimal]:
    """The closes ``/eod`` returns; 200 empty and 404 are "no bar" (empty)."""
    response = eodhd_get(http, url, CallType.EOD)
    if response.status_code == httpx.codes.NOT_FOUND:
        return {}
    if response.status_code == httpx.codes.PAYMENT_REQUIRED:
        raise EodhdAllowanceSpentError(url, response.status_code)
    if response.status_code != httpx.codes.OK:
        raise EodhdCallFailedError(url, response.status_code)
    body = response.json()
    if not isinstance(body, list):
        raise ValueError(f"unexpected /eod body {type(body).__name__}")
    closes: dict[date, Decimal] = {}
    for bar in body:
        try:
            closes[date.fromisoformat(bar["date"])] = parse_ohlc_prices(bar)["close"]
        except UNUSABLE_BAR_ERRORS:
            _logger.warning("Skipping unusable EODHD bar in a comparison call: %r", bar)
    if body and not closes:
        # Bars came back and none is usable: that is not "no bar", which would
        # read as the ticker no longer serving our stored bar.
        raise ValueError(f"{len(body)} /eod bar(s) came back and none is usable")
    return closes


def _stored_closes(conn: psycopg.Connection, symbol: str) -> dict[date, Decimal]:
    # A short transaction of its own, so the connection is idle again for move_history.
    with conn.transaction(), conn.cursor() as cur:
        cur.execute(
            f"SELECT (time AT TIME ZONE 'UTC')::date, close FROM {DAILY_OHLCV_TABLE} "
            "WHERE symbol = %s AND close IS NOT NULL",
            (symbol,),
        )
        return {row[0]: row[1] for row in cur.fetchall()}


def _eod_url(symbol: str, api_key: str, window: str = "") -> str:
    return (
        f"{_EODHD_BASE}/eod/{eodhd_ticker(symbol)}?api_token={api_key}&fmt=json{window}"
    )


def _qualifying_twins(
    http: httpx.Client,
    api_key: str,
    ticker: str,
    twins: list[dict[str, Any]],
    stored: Mapping[date, Decimal],
    deadline: float | None,
) -> dict[str, date]:
    """Twin code → its last bar date, for each twin that is the previous holder."""
    holders: dict[str, date] = {}
    for twin in twins:
        if deadline is not None and time.monotonic() > deadline:
            raise _BudgetExhaustedError
        code = twin["Code"]
        history = _fetch_closes(http, _eod_url(code, api_key))
        day = match_date(stored, history)
        if day is None:
            continue
        window = f"&from={day.isoformat()}&to={day.isoformat()}"
        served = _fetch_closes(http, _eod_url(ticker, api_key, window))
        if is_previous_holder(stored, history, served.get(day)):
            holders[code] = max(history)
    return holders


def find_moves(
    conn: psycopg.Connection,
    http: httpx.Client,
    api_key: str,
    new_twins: Mapping[str, list[dict[str, Any]]],
    existing_by_symbol: Mapping[str, Mapping[str, Any]],
    *,
    deadline: float | None,
) -> MoveSearch:
    """Decide, for each base ticker with new twins, whether a twin held it before.

    ``new_twins`` is ``SymbolListDiff.new_twins``; ``existing_by_symbol`` holds
    the ``instruments`` rows (``delisted_at_eodhd``). ``deadline`` is a
    ``time.monotonic()`` instant, None for no limit. A ticker with no row, or
    with no stored daily bars, makes no EODHD call and is not moved.
    """
    result = MoveSearch()
    # Only a ticker with a row and stored bars is checked; the rest make no call
    # and are never pending, whatever ends the checks.
    checked: list[tuple[str, list[dict[str, Any]], Mapping[str, Any], dict]] = []
    for ticker in sorted(new_twins):
        twins = sorted(new_twins[ticker], key=lambda row: row["Code"])
        row = existing_by_symbol.get(ticker)
        stored = _stored_closes(conn, ticker) if row is not None else {}
        if row is None or not stored:
            result.twins_not_holder += len(twins)
        else:
            checked.append((ticker, twins, row, stored))
    tickers = [ticker for ticker, *_ in checked]
    for index, (ticker, twins, row, stored) in enumerate(checked):
        try:
            holders = _qualifying_twins(http, api_key, ticker, twins, stored, deadline)
        except (
            QuotaBucketMisconfiguredError,
            QuotaWaitAborted,
            EodhdAllowanceSpentError,
        ) as exc:
            # Swallowed on purpose (D2): nothing was written; the undecided
            # tickers are pending and the next run checks them again.
            _logger.exception(
                "symbol-list update: quota ended the reused-ticker checks"
            )
            _mark_pending(result, tickers[index:], type(exc).__name__)
            return result
        except _BudgetExhaustedError:
            # The run's budget is spent, not an error: the undecided tickers
            # are pending (D1, D2) and the next run checks them again.
            _mark_pending(result, tickers[index:], DEADLINE_ERROR_TYPE)
            return result
        except (httpx.HTTPError, EodhdCallFailedError, ValueError) as exc:
            # Swallowed on purpose (D2): one ticker's failed comparison leaves
            # only that ticker pending; the others are still checked.
            _logger.exception(
                "symbol-list update: reused-ticker check of %s failed", ticker
            )
            result.pending.append(PendingTicker(ticker, _error_type(exc)))
            continue
        _record(result, ticker, twins, stored, holders, bool(row["delisted_at_eodhd"]))
    return result


def _error_type(exc: Exception) -> str:
    if isinstance(exc, EodhdCallFailedError):
        return f"HTTP {exc.status}"
    return type(exc).__name__


def _mark_pending(result: MoveSearch, tickers: list[str], error_type: str) -> None:
    result.pending.extend(PendingTicker(ticker, error_type) for ticker in tickers)


def _record(
    result: MoveSearch,
    ticker: str,
    twins: list[dict[str, Any]],
    stored: Mapping[date, Decimal],
    holders: Mapping[str, date],
    row_delisted: bool,
) -> None:
    verdict = classify_ticker(holders, stored, row_delisted=row_delisted)
    if verdict.verdict is Verdict.REFUSED:
        assert verdict.reason is not None
        result.refused.append(
            RefusedTicker(ticker, verdict.reason, verdict.candidates, verdict.last_bar)
        )
        return
    if verdict.verdict is Verdict.NO_MOVE:
        result.twins_not_holder += len(twins)
        return
    twin_row = next(twin for twin in twins if twin["Code"] == verdict.twin_code)
    kind = MoveKind.RENAME if verdict.verdict is Verdict.RENAME else MoveKind.SPLIT
    result.moves.append(
        TickerMove(ticker, twin_row["Code"], verdict.cutoff_day, kind, twin_row)
    )
    result.twins_not_holder += len(twins) - 1
