"""Printer for the coverage parity check (slice 175).

Shared by ``mt data caggs rebuild-coverage`` (``--verify`` and the post-rebuild
report) and ``mt data caggs repair-coverage``. A module of its own because
``data.py`` is already far past the size limit; it imports nothing from it.
"""

from __future__ import annotations

from datetime import datetime

from manta_trading.cli.output import print_result
from manta_trading.market.maintenance.cagg_parity import WindowParity
from manta_trading.market.maintenance.coverage_parity import CoverageParity


def _day(moment: datetime | None) -> str:
    return "-" if moment is None else f"{moment:%Y-%m-%d}"


def summary_line(parity: CoverageParity) -> str:
    """``N of M windows DONE``, or the empty-case reason."""
    if parity.empty_reason is not None:
        return f"{parity.view_name}: {parity.empty_reason}"
    done = sum(1 for w in parity.windows if w.status is WindowParity.DONE)
    return f"{parity.view_name}: {done} of {len(parity.windows)} windows DONE"


def parity_payload(parity: CoverageParity) -> dict[str, object]:
    """The parity verdict as a JSON-ready dict (the same fields as the table)."""
    return {
        "family": parity.family.value,
        "view": parity.view_name,
        "source": parity.source,
        "judged_start": parity.judged_start,
        "boundary": parity.boundary,
        "ok": parity.ok,
        "empty_reason": parity.empty_reason,
        "pending": len(parity.pending),
        "summary": summary_line(parity),
        "windows": [
            {
                "start": w.start,
                "end": w.end,
                "coverage": w.coverage_bars,
                "source": w.source_bars,
                "shortfall": w.shortfall,
                "status": w.status.value,
            }
            for w in parity.windows
        ],
    }


def print_parity(parity: CoverageParity, *, json_output: bool) -> None:
    """Print the header, one row per window, and the summary line."""
    if json_output:
        print_result(parity_payload(parity), json_mode=True)
        return

    lines = [
        f"\nCoverage parity: {parity.view_name} vs {parity.source}",
        f"  judged range : {_day(parity.judged_start)} .. {_day(parity.boundary)}"
        " (history older than the refresh policy window)",
    ]
    if parity.windows:
        lines.append(
            f"  {'start':<10}  {'end':<10}  {'coverage':>14}  {'source':>14}"
            f"  {'shortfall':>12}  status"
        )
        lines.extend(
            f"  {_day(w.start):<10}  {_day(w.end):<10}  {w.coverage_bars:>14,}"
            f"  {w.source_bars:>14,}  {w.shortfall:>12,}  {w.status.value}"
            for w in parity.windows
        )
    lines.append(summary_line(parity))
    print_result("\n".join(lines), json_mode=False)


__all__ = ["parity_payload", "print_parity", "summary_line"]
