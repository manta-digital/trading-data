"""Pure rules that turn a ``LatestQuotesRead`` into quote rows (slice 191).

Status precedence (D3), the per-symbol split window and the split-only previous
close (D2), and the Decimal arithmetic; values become floats only when the row
is built. No database. The one side effect is a WARNING per row whose data
cannot be priced; that row is still served.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_EVEN, Decimal

from manta_trading.api_server.models.quotes import Quote
from manta_trading.constants import QuoteBasis, QuoteStatus
from manta_trading.data.adjustment.k_factor import Split, compute_k_factor
from manta_trading.logging import get_logger
from manta_trading.market.latest_quotes import LatestQuotesRead, RawBar, SymbolRead

_logger = get_logger(__name__)

PRICE_QUANTUM = Decimal("0.0001")
"""Every computed value is quantized to this, half-even (D2)."""

_HUNDRED = Decimal(100)


def build_quotes(read: LatestQuotesRead, realtime: bool) -> list[Quote]:
    """One row per symbol in ``read``, in its (request) order."""
    return [_row(entry, read.splits, realtime) for entry in read.symbols]


def _status(entry: SymbolRead, realtime: bool) -> QuoteStatus:
    if not entry.known:
        return QuoteStatus.UNKNOWN_SYMBOL
    if not entry.bars:
        return QuoteStatus.NO_RECENT_CLOSE
    if realtime:
        return QuoteStatus.REALTIME_UNAVAILABLE
    return QuoteStatus.OK


def _row(entry: SymbolRead, splits: tuple[Split, ...], realtime: bool) -> Quote:
    status = _status(entry, realtime)
    if status in (QuoteStatus.UNKNOWN_SYMBOL, QuoteStatus.NO_RECENT_CLOSE):
        return Quote(
            symbol=entry.symbol,
            status=status,
            basis=None,
            session_date=None,
            previous_session_date=None,
            close=None,
            previous_close=None,
            change=None,
            change_pct=None,
            volume=None,
        )
    latest = entry.bars[0]
    priced = (
        _priced(entry.symbol, latest, entry.bars[1], splits)
        if len(entry.bars) == 2
        else None
    )
    return Quote(
        symbol=entry.symbol,
        status=status,
        basis=QuoteBasis.DAILY_CLOSE,
        session_date=latest.session_date,
        previous_session_date=None if priced is None else priced.previous_session_date,
        close=float(latest.close),
        previous_close=None if priced is None else float(priced.previous_close),
        change=None if priced is None else float(priced.change),
        change_pct=None if priced is None else float(priced.change_pct),
        volume=latest.volume,
    )


@dataclass(frozen=True)
class _Priced:
    previous_session_date: date
    previous_close: Decimal
    change: Decimal
    change_pct: Decimal


def _in_window(
    symbol: str, latest: RawBar, previous: RawBar, splits: tuple[Split, ...]
) -> list[Split]:
    return [
        s
        for s in splits
        if s.symbol == symbol
        and previous.session_date < s.ex_date <= latest.session_date
    ]


def _priced(
    symbol: str, latest: RawBar, previous: RawBar, splits: tuple[Split, ...]
) -> _Priced | None:
    """The split-adjusted previous close and the change, or ``None`` with a WARNING
    when the data cannot be priced (D2, bad data stays on its row)."""
    window = _in_window(symbol, latest, previous, splits)
    if previous.close <= 0:
        _logger.warning(
            "quote %s: previous close %s is not positive", symbol, previous.close
        )
        return None
    if any(s.ratio_to <= 0 or s.ratio_from <= 0 for s in window):
        _logger.warning(
            "quote %s: a split between its sessions has a non-positive ratio", symbol
        )
        return None
    k = compute_k_factor(
        symbol, previous.session_date, splits=window, dividends=(), prev_closes={}
    )
    previous_close = _quantize(previous.close * k)
    if previous_close <= 0:  # a tiny close can round to zero after a split
        _logger.warning(
            "quote %s: split-adjusted previous close %s rounds to zero",
            symbol,
            previous.close * k,
        )
        return None
    change = _quantize(latest.close - previous_close)
    change_pct = _quantize(change / previous_close * _HUNDRED)
    return _Priced(previous.session_date, previous_close, change, change_pct)


def _quantize(value: Decimal) -> Decimal:
    return value.quantize(PRICE_QUANTUM, rounding=ROUND_HALF_EVEN)
