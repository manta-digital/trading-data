"""Filling the holes ``check_195_daily_holes.py`` reported (slice 195 D12).

The run stops the acquisition timers, stores the lines of the file that are the same
company's, one transaction per symbol, and brings the rollups up to them. A stored bar
is never changed, so after a failure or a kill the same command completes the work.

It also settles the old ``UNKNOWN`` gap rows of every compared stock: Alpaca was asked,
so a session that is still empty is a hole of the providers.
"""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import date
from fractions import Fraction
from pathlib import Path
from typing import Any, Final

import cutover_195_common as common
import psycopg
from cutover_common import say

from manta_trading.constants import DAEMON_LOCK_TIMEOUT, CycleGranularity
from manta_trading.data.acquisition.daemon.daily_bars import insert_daily_bars
from manta_trading.data.adjustment.price_level import PRICES
from manta_trading.data.adjustment.split_store import read_splits, volume_factor
from manta_trading.data.adjustment.traded_bars import FIRST_TRADED_DAY
from manta_trading.data.gaps.compute_missing_ranges import fetch_stored_days
from manta_trading.data.gaps.daily_gap_reconcile import (
    release_sessions,
    settle_unknown,
)
from manta_trading.data.locking import advisory_lock
from manta_trading.data.quality.fetch_status import FetchStatus

LABEL: Final = "daily-holes"
HEADER: Final = ("symbol", "day", *PRICES, "volume", "same_company")
SAME: Final = {True: "yes", False: "no"}
PLAN: Final = "plan.json"
"""In the report's folder: which symbols were compared, and up to which session."""

_DAILY: Final = str(CycleGranularity.DAILY)
_SYMBOLS_PER_LINE: Final = 1_000
"""How often the run says how far it is."""


@dataclass
class HolesRun(common.Run):
    file: Path = Path()
    lines: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    """The bars to store, by symbol, as ``insert_daily_bars`` takes them, except that
    the volume is as traded."""
    compared: list[str] = field(default_factory=list)
    last: date = date.min
    """The last session that was compared."""


def step_check(run: HolesRun, step: common.Step) -> None:
    run.commit = common.installed_commit()
    with common.connect() as conn:
        step.note(common.require_loaded_minutes(conn))
    step.note(common.require_passed(common.Name.INDEXES))
    left_out = _read_file(run)
    step.note(f"{len(left_out):,} lines are another company's and stay out")
    step.note(f"{sum(map(len, run.lines.values())):,} bars to store")


def _read_file(run: HolesRun) -> list[list[str]]:
    """Fill ``run`` from the finished report; the lines that are left out."""
    if run.file.resolve() not in {
        path.resolve() for path in common.stamped(LABEL, ".csv").values()
    }:
        raise common.StepFailed(f"{run.file} is not a finished report")
    plan = json.loads((run.file.with_suffix("") / PLAN).read_text(encoding="utf-8"))
    run.last = date.fromisoformat(plan["last"])
    run.compared = [symbol for batch in plan["batches"] for symbol in batch]
    lines: defaultdict[str, list[dict[str, Any]]] = defaultdict(list)
    left_out = []
    for line in common.read_rows(run.file, HEADER):
        bar = dict(zip(HEADER, line, strict=True))
        if bar.pop("same_company") == SAME[True]:
            bar["date"] = bar.pop("day")
            lines[bar.pop("symbol")].append(bar)
        else:
            left_out.append(line)
    run.lines = dict(lines)
    return left_out


def step_fill(run: HolesRun, step: common.Step) -> None:
    stored = settled = gone = 0
    with common.connect() as conn:
        work = _symbols_to_do(conn, run)
        for count, symbol in enumerate(work, 1):
            bars = fill_symbol(conn, symbol, run.lines.get(symbol, []), run.last)
            if bars is None:
                gone += 1
            else:
                stored += bars[0]
                settled += bars[1]
            if count % _SYMBOLS_PER_LINE == 0:
                say(f"  {count:,} of {len(work):,} symbols, {stored:,} bars stored")
    step.note(f"{stored:,} bars stored")
    step.note(f"{settled:,} gap rows that said {FetchStatus.UNKNOWN} are settled")
    if gone:
        step.note(f"{gone:,} symbols are no longer stocks of ours and stay out")


def _symbols_to_do(conn: psycopg.Connection[Any], run: HolesRun) -> list[str]:
    rows = conn.execute(
        "SELECT DISTINCT symbol FROM data_gaps WHERE granularity = %s"
        " AND fetch_status = %s AND symbol = ANY(%s)",
        (_DAILY, FetchStatus.UNKNOWN, run.compared),
    ).fetchall()
    return sorted({symbol for (symbol,) in rows} | run.lines.keys())


def fill_symbol(
    conn: psycopg.Connection[Any],
    symbol: str,
    bars: Sequence[dict[str, Any]],
    last: date,
) -> tuple[int, int] | None:
    """Store the bars of the days that have none, and settle the gap rows.

    One transaction under the symbol's lock. Returns the number of bars stored and of
    gap rows settled, or ``None`` when the symbol is gone.
    """
    with (
        conn.transaction(),
        advisory_lock(conn, symbol, _DAILY, timeout=DAEMON_LOCK_TIMEOUT),
    ):
        known = conn.execute("SELECT 1 FROM instruments WHERE symbol = %s", (symbol,))
        if known.fetchone() is None:
            return None
        # Old bars are compressed; a symbol's whole history may need unpacking.
        conn.execute(
            "SET LOCAL timescaledb.max_tuples_decompressed_per_dml_transaction = 0"
        )
        filled = _store(conn, symbol, bars)
        release_sessions(conn, symbol, filled)
        return len(filled), settle_unknown(conn, symbol, FIRST_TRADED_DAY, last)


def _store(
    conn: psycopg.Connection[Any], symbol: str, bars: Sequence[dict[str, Any]]
) -> set[date]:
    """Store the bars of the days that have none; those days."""
    if not bars:
        return set()
    by_day = {date.fromisoformat(bar["date"]): bar for bar in bars}
    held = fetch_stored_days(conn, symbol, min(by_day), max(by_day))
    splits = read_splits(conn, symbol).values()
    filled = insert_daily_bars(
        conn,
        symbol,
        [
            bar
            | {"volume": round(Fraction(bar["volume"]) * volume_factor(splits, day))}
            for day, bar in by_day.items()
            if day not in held
        ],
    )
    if filled:
        conn.execute(
            "UPDATE instruments SET first_data_date = least(first_data_date, %s)"
            " WHERE symbol = %s",
            (min(filled), symbol),
        )
    return filled


def step_rollups(run: HolesRun, step: common.Step) -> None:
    common.refresh_rollups(step)


STEPS: Final[list[tuple[str, common.Action[HolesRun]]]] = [
    ("check", step_check),
    ("hold", common.hold),
    ("fill", step_fill),
    ("rollups", step_rollups),
]


def fill(file: Path) -> int:
    """Store the holes of a finished report; the exit code."""
    run = HolesRun(common.Name.HOLES, "as installed", file=file)
    return common.cut_over(run, STEPS)


__all__ = ["HEADER", "LABEL", "PLAN", "SAME", "STEPS", "fill", "fill_symbol"]
