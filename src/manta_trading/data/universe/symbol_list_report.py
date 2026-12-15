"""The symbol-list update's report and its rendering (slice 176, Report).

The layout is the contract: ``mt data instruments update`` prints it, and its
counts line, followed by the refused and pending tickers, is what the run's
``pass_runs.detail`` holds.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import UTC, date

from manta_trading.data.acquisition.pass_runs import PassRunOutcome
from manta_trading.data.universe.move_history import MoveKind
from manta_trading.data.universe.reused_tickers import (
    PendingTicker,
    RefusalReason,
    RefusedTicker,
)
from manta_trading.data.universe.rollup_pending import PendingBucket


@dataclass(frozen=True)
class MoveLine:
    """One separated ticker, as the report prints it."""

    ticker: str
    twin: str
    kind: MoveKind
    first_bar: date | None
    last_bar: date | None
    daily_bars: int
    minute_bars: int


@dataclass
class SymbolListReport:
    """What one run found and did. ``moves`` holds the moves made (apply) or
    found (dry run)."""

    dry_run: bool
    outcome: PassRunOutcome = PassRunOutcome.COMPLETE
    message: str | None = None
    """Why the run refused or failed; None for a run that finished."""
    eodhd_active: int = 0
    eodhd_delisted: int = 0
    moves: list[MoveLine] = field(default_factory=list)
    waiting_buckets: list[PendingBucket] = field(default_factory=list)
    refused: list[RefusedTicker] = field(default_factory=list)
    pending: list[PendingTicker] = field(default_factory=list)
    twins_not_holder: int = 0
    added_active: int = 0
    added_delisted: int = 0
    marked_delisted: int = 0
    marked_active: int = 0
    refreshed: int = 0

    @property
    def counts_line(self) -> str:
        return (
            f"added={self.added_active + self.added_delisted} "
            f"delisted={self.marked_delisted} relisted={self.marked_active} "
            f"moved={len(self.moves)} refused={len(self.refused)} "
            f"pending={len(self.pending)}"
        )

    @property
    def detail(self) -> str:
        """The counts line, then each refused and pending ticker (and the
        reason a refused or failed run gave, first)."""
        lines = [self.counts_line]
        if self.message:
            lines.insert(0, self.message)
        lines += [_refused_text(item) for item in self.refused]
        lines += [f"{item.ticker}  pending: {item.error_type}" for item in self.pending]
        return "\n".join(lines)


def _count_line(label: str, count: int, suffix: str = "") -> str:
    return f"  {label + ':':<26}{count:>5,}{suffix}"


def _refused_text(item: RefusedTicker) -> str:
    if item.reason is RefusalReason.MULTIPLE_CANDIDATES:
        return f"{item.ticker}  {len(item.candidates)} candidates: " + ", ".join(
            item.candidates
        )
    return f"{item.ticker}  delisted here, bars after {item.candidates[0]}'s last bar"


def _move_text(line: MoveLine) -> str:
    span = (
        f"{line.first_bar}..{line.last_bar}"
        if line.first_bar and line.last_bar
        else "no daily bars"
    )
    return (
        f"{line.ticker}  -> {line.twin}  {span}   {line.daily_bars:,} daily bars, "
        f"{line.minute_bars:,} minute bars"
    )


def _bucket_text(bucket: PendingBucket) -> str:
    start = bucket.bucket_start.astimezone(UTC).date()
    end = bucket.bucket_end.astimezone(UTC).date()
    return f"{bucket.new_symbol}  {bucket.view_name}  {start}..{end}"


def render_report(report: SymbolListReport) -> str:
    """The report in the design's layout, ending in the counts line."""
    renamed = sum(1 for m in report.moves if m.kind is MoveKind.RENAME)
    split = len(report.moves) - renamed
    title = "Symbol list update"
    if report.dry_run:
        title += " (dry run — nothing written)"
    lines = [title]
    if report.message:
        lines.append(f"  {report.outcome}: {report.message}")
    lines.append(
        f"  EODHD: {report.eodhd_active:,} active, {report.eodhd_delisted:,} delisted"
    )
    lines.append(
        _count_line(
            "Reused tickers separated",
            len(report.moves),
            f"   ({renamed:,} renamed, {split:,} split at the old company's last bar)",
        )
    )
    lines += [f"    {_move_text(m)}" for m in report.moves]
    lines.append(f"  Rollup buckets awaiting refresh: {len(report.waiting_buckets):,}")
    lines += [f"    {_bucket_text(b)}" for b in report.waiting_buckets]
    lines.append(_count_line("Reused tickers refused", len(report.refused)))
    lines += [f"    {_refused_text(r)}" for r in report.refused]
    lines.append(_count_line("Reused tickers pending", len(report.pending)))
    lines += [f"    {p.ticker}  {p.error_type}" for p in report.pending]
    lines.append(_count_line("New twins not the holder", report.twins_not_holder))
    lines.append(
        _count_line(
            "Added",
            report.added_active + report.added_delisted,
            f"   ({report.added_active:,} active, {report.added_delisted:,} delisted)",
        )
    )
    lines.append(_count_line("Marked delisted", report.marked_delisted))
    lines.append(_count_line("Marked active again", report.marked_active))
    lines.append(_count_line("Name/type/exchange changed", report.refreshed))
    lines.append(report.counts_line)
    return "\n".join(lines)


_COUNTS_LINE = re.compile(r"^added=\d+ delisted=\d+ relisted=\d+ moved=\d+")
_PENDING_ITEM = re.compile(r"^(?P<ticker>\S+)\s+pending:")


@dataclass(frozen=True)
class ParsedDetail:
    """A run's ``pass_runs.detail`` read back (the health check names these)."""

    counts_line: str | None
    refused: tuple[str, ...]
    pending: tuple[str, ...]


def parse_detail(detail: str | None) -> ParsedDetail:
    """Read the counts line, the refused tickers and the pending tickers back.

    Lenient on purpose: whatever precedes the counts line (a refusal message)
    is skipped, and a line that is neither is ignored. The producer is
    ``SymbolListReport.detail``; the two stay in this module.
    """
    lines = (detail or "").splitlines()
    start = next((i for i, line in enumerate(lines) if _COUNTS_LINE.match(line)), None)
    if start is None:
        return ParsedDetail(None, (), ())
    refused: list[str] = []
    pending: list[str] = []
    for line in lines[start + 1 :]:
        words = line.split()
        if not words:
            continue
        if _PENDING_ITEM.match(line):
            pending.append(words[0])
        else:
            refused.append(words[0])
    return ParsedDetail(lines[start], tuple(refused), tuple(pending))
