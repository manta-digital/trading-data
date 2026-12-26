"""What the minute restore's verify step checks (slice 179).

A check returns the line for the report or raises. The functions named
``judge_*`` are pure; the others read their input and call one.
"""

from __future__ import annotations

import subprocess
from collections import Counter
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any

import psycopg
from cutover_172_build import BuildRefused
from cutover_172_eligible_rollups import StepFailed
from cutover_176_checks import CheckFailed
from minute_restore import CUTOFF, LAST_SESSION
from minute_restore_map import SymbolMap, mapped_symbol, read_map
from psycopg import sql
from psycopg.rows import class_row

from manta_trading.constants import MINUTE_OHLCV_TABLE, CycleGranularity
from manta_trading.data.historical_minute.provider import MinuteProviderName

_NAMES_SHOWN = 10

Check = Callable[[], str]


def run_checks(
    checks: Iterable[tuple[str, Check]], note: Callable[[str], None]
) -> None:
    """Run every check, then raise :class:`CheckFailed` naming all that failed."""
    failed: list[str] = []
    for name, check in checks:
        try:
            note(f"{name}: {check()}")
        except (
            CheckFailed,
            StepFailed,
            BuildRefused,
            subprocess.SubprocessError,
            psycopg.Error,
            OSError,
        ) as exc:
            # The other checks still say something; the raise below ends the step.
            note(f"{name}: FAIL: {exc}")
            failed.append(name)
    if failed:
        raise CheckFailed(f"{len(failed)} check(s) failed: {', '.join(failed)}")


def _shown(names: Iterable[str]) -> str:
    ordered = sorted(names)
    more = len(ordered) - _NAMES_SHOWN
    return ", ".join(ordered[:_NAMES_SHOWN]) + (
        f" and {more:,} more" if more > 0 else ""
    )


@contextmanager
def _one_state(conn: psycopg.Connection[Any]) -> Iterator[None]:
    """Every read inside sees one state: the daily pass may move a ticker
    between the reading of the instruments and of their rows."""
    with conn.transaction():
        conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        yield


# --- bars ---------------------------------------------------------------------


@dataclass(frozen=True)
class StoredBars:
    """Production's bars of one symbol and one provider."""

    symbol: str
    provider: str
    bars: int
    last: datetime


def compare_bars(
    backup: psycopg.Connection[Any], production: psycopg.Connection[Any]
) -> str:
    """Each symbol's bars, under the map of this moment."""
    table = sql.Identifier(MINUTE_OHLCV_TABLE)
    with _one_state(production):
        symbols = read_map(backup, production)
        with production.cursor(row_factory=class_row(StoredBars)) as cur:
            stored = cur.execute(
                sql.SQL(
                    "SELECT symbol, provider, count(*) AS bars, max(time) AS last"
                    " FROM {} GROUP BY symbol, provider"
                ).format(table)
            ).fetchall()
    mapped = mapped_symbol(symbols, "b", "time")
    supplied = backup.execute(
        sql.SQL("SELECT {}, count(*) FROM {} b {} WHERE b.time < {} GROUP BY 1").format(
            mapped.symbol, table, mapped.join, sql.Literal(CUTOFF)
        )
    ).fetchall()
    return judge_bars({symbol: int(bars) for symbol, bars in supplied}, stored)


def judge_bars(supplied: dict[str, int], stored: list[StoredBars]) -> str:
    held: Counter[str] = Counter()
    for row in stored:
        held[row.symbol] += row.bars
    problems: list[str] = []
    differ = [s for s in supplied.keys() | held.keys() if supplied.get(s, 0) != held[s]]
    if differ:
        problems.append(
            f"{len(differ):,} symbol(s) with another count than the backup's: "
            + _shown(
                f"{s} {held[s]:,} instead of {supplied.get(s, 0):,}" for s in differ
            )
        )
    if held.total() != sum(supplied.values()):
        problems.append(f"{held.total():,} bars instead of {sum(supplied.values()):,}")
    late = {row.symbol for row in stored if row.last >= CUTOFF}
    if late:
        problems.append(f"bars after the restored history: {_shown(late)}")
    others = {row.provider for row in stored} - {str(MinuteProviderName.EODHD)}
    if others:
        problems.append(f"bars of another provider: {_shown(others)}")
    if problems:
        raise CheckFailed("; ".join(problems))
    return f"{held.total():,} bars of {len(held):,} symbols equal the backup's"


# --- gap rows -----------------------------------------------------------------


@dataclass(frozen=True)
class GapRow:
    symbol: str
    gap_start: datetime
    gap_end: datetime
    fetch_status: str
    attempt_count: int


def compare_gap_rows(
    backup: psycopg.Connection[Any], production: psycopg.Connection[Any]
) -> str:
    with _one_state(production):
        symbols = read_map(backup, production)
        stored = _read_gap_rows(production)
    return judge_gap_rows(_read_gap_rows(backup), stored, symbols)


def _read_gap_rows(conn: psycopg.Connection[Any]) -> list[GapRow]:
    """The minute rows that end within the restored history."""
    with conn.cursor(row_factory=class_row(GapRow)) as cur:
        return cur.execute(
            "SELECT symbol, gap_start, gap_end, fetch_status, attempt_count"
            " FROM data_gaps WHERE granularity = %s AND gap_end <= %s",
            (str(CycleGranularity.MINUTE), CUTOFF),
        ).fetchall()


def judge_gap_rows(
    supplied: Iterable[GapRow], stored: Iterable[GapRow], symbols: SymbolMap
) -> str:
    """Split tickers and their twins are left out: the move cut their rows."""
    renamed = {move.old_symbol: move.new_symbol for move in symbols.renames}
    split = {name for m in symbols.splits for name in (m.old_symbol, m.new_symbol)}
    expected = {
        replace(row, symbol=renamed.get(row.symbol, row.symbol)) for row in supplied
    }
    expected = {row for row in expected if row.symbol not in split}
    held = {row for row in stored if row.symbol not in split}
    if expected != held:
        differ = {row.symbol for row in expected ^ held}
        raise CheckFailed(
            f"{len(expected - held):,} of the backup's rows are missing and "
            f"{len(held - expected):,} are not in it; symbols: {_shown(differ)}"
        )
    return (
        f"{len(held):,} rows through {LAST_SESSION} equal the backup's, "
        f"{len(symbols.splits)} split tickers left out"
    )
