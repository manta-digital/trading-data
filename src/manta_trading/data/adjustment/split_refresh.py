"""Keep the stored splits in line with EODHD's full history (issue #107).

The nightly bulk call returns one day's splits. On its own it never fills the
history of a symbol added later, never sees a split EODHD posts late (one in
eight did, August to December 2026), and never removes a row whose ex-date
EODHD moved. So each nightly pass also re-reads the whole history of

- every symbol whose recent splits differ from EODHD's daily lists, and
- the symbols that have waited longest, so each gets its turn,

and settles the differences by the daily prices (``split_evidence``), because
EODHD's history also lacks real splits and lists some that never happened:

- a split or a ratio EODHD lists is stored unless the prices contradict it;
- a stored split stays, unless the prices contradict it or EODHD now has it
  under a neighbouring date only;
- a split corrected from another source keeps its ratio.

``refresh_queue`` says whose turn it is.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta
from typing import Any, Final

import httpx
import psycopg

from manta_trading.api.eodhd_sync import eodhd_get
from manta_trading.constants import (
    SPLIT_REFRESH_RECENT_DAYS,
    SPLIT_REFRESH_SYMBOLS_PER_DAY,
)
from manta_trading.data.acquisition.quota import CallType
from manta_trading.data.adjustment.k_factor import Split
from manta_trading.data.adjustment.providers.bulk_ca import fetch_bulk_splits
from manta_trading.data.adjustment.providers.eodhd import parse_splits, splits_url
from manta_trading.data.adjustment.refresh_queue import (
    SPLITS,
    read_due_symbols,
    stamp_turn,
)
from manta_trading.data.adjustment.split_evidence import (
    EVIDENCE_WINDOW,
    DailyPrice,
    is_contradicted,
    is_moved,
)
from manta_trading.data.adjustment.split_store import read_splits, store_splits
from manta_trading.data.universe.eodhd_classification import EodhdType
from manta_trading.logging import get_logger
from manta_trading.providers.errors import ProviderPermanentError

_logger = get_logger(__name__)

_DAY: Final = timedelta(days=1)


@dataclass
class SplitRefreshReport:
    """What one refresh did."""

    symbols: int = 0
    added: int = 0
    changed: int = 0
    removed: int = 0
    refused: int = 0
    """Splits EODHD lists that the daily prices contradict."""
    failed: list[str] = field(default_factory=list)
    """Symbols whose answer could not be read; they stay first in line."""


def read_changed_symbols(
    conn: psycopg.Connection[Any], client: httpx.Client, *, api_key: str, today: date
) -> list[str]:
    """Our symbols whose splits of the last days differ from EODHD's daily lists."""
    first = today - timedelta(days=SPLIT_REFRESH_RECENT_DAYS)
    listed = {
        (one.symbol, one.ex_date, one.ratio_to, one.ratio_from)
        for back in range(1, SPLIT_REFRESH_RECENT_DAYS + 1)
        for one in fetch_bulk_splits(
            client, today - timedelta(days=back), api_key=api_key
        )
    }
    stored = set(
        conn.execute(
            "SELECT symbol, ex_date, ratio_to, ratio_from FROM splits"
            " WHERE ex_date >= %s AND ex_date < %s",
            (first, today),
        ).fetchall()
    )
    differing = {row[0] for row in listed ^ stored}
    rows = conn.execute(
        "SELECT DISTINCT symbol FROM instruments"
        " WHERE eodhd_type <> %s AND symbol = ANY(%s) ORDER BY symbol",
        (EodhdType.INDEX, list(differing)),
    ).fetchall()
    return [row[0] for row in rows]


def store_split_history(
    conn: psycopg.Connection[Any],
    symbol: str,
    history: Sequence[Split],
    report: SplitRefreshReport,
) -> None:
    """Bring ``symbol``'s stored splits in line with ``history``; stamp the re-read.

    The stored volumes follow (``split_store``). ``history`` holds no announced
    split.
    """
    with conn.transaction():
        stored = read_splits(conn, symbol)
        listed = {one.ex_date: one for one in history}
        # One corrected from another source stands, whatever EODHD says.
        ours = _read_corrected(conn, symbol)
        news = [
            one
            for day, one in listed.items()
            if stored.get(day) != one and day not in ours
        ]
        refused = [one for one in news if _is_contradicted(conn, one)]
        accepted = [one for one in history if one not in refused]
        gone = [
            one
            for day, one in stored.items()
            if _is_contradicted(conn, one)
            or (day not in listed and is_moved(one, accepted))
        ]
        changes = store_splits(
            conn,
            symbol,
            [(one, SPLITS.provider) for one in news if one not in refused],
            [one.ex_date for one in gone],
        )
        stamp_turn(conn, SPLITS, [symbol])
    report.symbols += 1
    report.added += changes.added
    report.changed += changes.rewritten
    report.removed += len(gone)
    report.refused += len(refused)


def refresh_splits(
    conn: psycopg.Connection[Any],
    client: httpx.Client,
    *,
    api_key: str,
    today: date,
    limit: int = SPLIT_REFRESH_SYMBOLS_PER_DAY,
) -> SplitRefreshReport:
    """Re-read the split history of the changed symbols and of those that are due.

    ``conn`` must be in autocommit: each symbol is stored on its own.
    """
    report = SplitRefreshReport()
    try:
        changed = read_changed_symbols(conn, client, api_key=api_key, today=today)
    except ProviderPermanentError as exc:
        # An unreadable daily list must not stop the symbols that are due; what
        # it would have shown is read when their turn comes.
        _logger.error("split refresh: the daily lists: %s", exc)
        changed = []
    for symbol in dict.fromkeys([*changed, *read_due_symbols(conn, SPLITS, limit)]):
        try:
            refresh_symbol(conn, client, symbol, report, api_key=api_key, today=today)
        except ProviderPermanentError as exc:
            # One unreadable answer must not stop the other symbols. It is
            # reported, and the symbol is due again in the next pass.
            _logger.error("split refresh: %s: %s", symbol, exc)
            report.failed.append(symbol)
    _logger.info(
        "split refresh: %d symbols; %d splits added, %d changed, %d removed; "
        "%d refused, %d symbols failed",
        report.symbols,
        report.added,
        report.changed,
        report.removed,
        report.refused,
        len(report.failed),
    )
    return report


def refresh_symbol(
    conn: psycopg.Connection[Any],
    client: httpx.Client,
    symbol: str,
    report: SplitRefreshReport,
    *,
    api_key: str,
    today: date,
) -> None:
    """Re-read the split history of one symbol, in a transaction of its own.

    Raises ``ProviderPermanentError`` when EODHD's answer cannot be read.
    """
    history = _fetch_history(client, symbol, api_key)
    # An announced split is stored once its ex-date has come (issue #109).
    past = [one for one in history if one.ex_date <= today]
    store_split_history(conn, symbol, past, report)


def _fetch_history(client: httpx.Client, symbol: str, api_key: str) -> list[Split]:
    """EODHD's splits for ``symbol``; none for a ticker it does not know."""
    response = eodhd_get(client, splits_url(symbol, api_key), CallType.EOD)
    if response.status_code == httpx.codes.NOT_FOUND:
        return []
    if response.status_code != httpx.codes.OK:
        # Quota spent, key refused, server down: every symbol would fail alike.
        raise RuntimeError(f"EODHD answered {response.status_code} for {symbol}")
    try:
        payload = response.json()
    except json.JSONDecodeError as exc:
        raise ProviderPermanentError(f"splits of {symbol} are not JSON") from exc
    return parse_splits(symbol, payload)


def _read_corrected(conn: psycopg.Connection[Any], symbol: str) -> set[date]:
    """The ex-dates of the splits that did not come from EODHD."""
    rows = conn.execute(
        "SELECT ex_date FROM splits WHERE symbol = %s AND source <> %s",
        (symbol, SPLITS.provider),
    ).fetchall()
    return {row[0] for row in rows}


def _is_contradicted(conn: psycopg.Connection[Any], split: Split) -> bool:
    """``is_contradicted`` on the stored daily bars around the ex-date."""
    noon = datetime.combine(split.ex_date, time(12), UTC)  # daily bars sit at 00:00
    rows = conn.execute(
        "SELECT (time AT TIME ZONE 'UTC')::date, open, close FROM daily_ohlcv"
        " WHERE symbol = %s AND time > %s AND time < %s ORDER BY time",
        (split.symbol, noon - EVIDENCE_WINDOW - _DAY, noon + EVIDENCE_WINDOW),
    ).fetchall()
    prices = [DailyPrice(day, float(open_), float(close)) for day, open_, close in rows]
    return is_contradicted(split, prices)


__all__ = [
    "SplitRefreshReport",
    "read_changed_symbols",
    "refresh_symbol",
    "refresh_splits",
    "store_split_history",
]
