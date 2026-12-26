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
from datetime import UTC, date, datetime, timedelta
from statistics import median
from typing import Any

import psycopg
from cutover_172_build import BuildRefused, json_list
from cutover_172_eligible_rollups import StepFailed
from cutover_176_checks import CheckFailed, health_checks
from minute_restore import CUTOFF, LAST_SESSION
from minute_restore_map import SymbolMap, mapped_symbol, read_map
from psycopg import sql
from psycopg.rows import class_row

from manta_trading.cli.commands.data import EXIT_COVERAGE_PENDING, EXIT_PARITY_FAILURE
from manta_trading.cli.commands.health_backup import CHECK_PREFIX, PROBLEM_SEPARATOR
from manta_trading.constants import (
    BACKUP_GROWTH_FLAG,
    MINUTE_COVERAGE_VIEW,
    MINUTE_OHLCV_TABLE,
    CycleGranularity,
)
from manta_trading.data.historical_minute.provider import MinuteProviderName
from manta_trading.data.maintenance.status_coverage import CONTENT_EDGE_COLUMN
from manta_trading.data.maintenance.status_queries import (
    fetch_all_health_counts_with_freshness,
    fetch_status_rows_with_freshness,
)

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


# --- rollups and coverage -----------------------------------------------------

#: ``mt data caggs <args>``: its exit code and its output.
Command = Callable[..., tuple[int, str]]

_VERIFY_ROLLUPS = ("verify", "--granularity", "all", "--json")
REBUILD_COVERAGE = ("rebuild-coverage", "--family", "minute")
_VERIFY_COVERAGE = (*REBUILD_COVERAGE, "--verify")
_REPAIR_COVERAGE = ("repair-coverage", "--family", "minute")


def check_rollups(caggs: Command, repair: Callable[[list[str]], None]) -> str:
    """Every rollup counts the bars of the raw table. ``repair`` gets the views
    that do not, once."""
    code, output = caggs(*_VERIFY_ROLLUPS)
    if code == 0:
        return "every rollup at parity"
    if code != EXIT_PARITY_FAILURE:
        raise CheckFailed(f"caggs verify exited {code}")
    failing = [str(r["view"]) for r in json_list(output) if not r["in_parity"]]
    repair(failing)
    code, _ = caggs(*_VERIFY_ROLLUPS)
    if code != 0:
        raise CheckFailed(
            f"caggs verify exited {code} after the repair of {', '.join(failing)}"
        )
    return f"every rollup at parity after a repair of {', '.join(failing)}"


def check_coverage(caggs: Command) -> str:
    code, _ = caggs(*_VERIFY_COVERAGE)
    if code == 0:
        return "every window matches the 4h rollup"
    if code != EXIT_COVERAGE_PENDING:
        raise CheckFailed(f"rebuild-coverage --verify exited {code}")
    code, _ = caggs(*_REPAIR_COVERAGE)
    if code != 0:
        raise CheckFailed(f"repair-coverage exited {code}")
    code, _ = caggs(*_VERIFY_COVERAGE)
    if code != 0:
        raise CheckFailed(f"rebuild-coverage --verify exited {code} after the repair")
    return "every window matches the 4h rollup after a repair"


# --- times --------------------------------------------------------------------

#: Architecture 140's bounds: the scan slice 167 removed, and a quarter of the
#: freshness probe's statement timeout.
STATUS_LIMIT = timedelta(seconds=7.8)
PROBE_LIMIT = timedelta(seconds=2.5)
_TIMES_MEASURED = 3


@dataclass(frozen=True)
class TimedRead:
    name: str
    limit: timedelta
    read: Callable[[], object]


def status_reads(
    conn: psycopg.Connection[Any], health_filter: list[str]
) -> list[TimedRead]:
    """What ``mt data status --detail`` reads, and the two sides of the
    coverage freshness probe."""

    def status() -> None:
        fetch_status_rows_with_freshness(conn, symbol=None, health_filter=health_filter)
        fetch_all_health_counts_with_freshness(conn)

    def newest(relation: str, column: str) -> TimedRead:
        query = sql.SQL("SELECT max({}) FROM {}").format(
            sql.Identifier(column), sql.Identifier(relation)
        )
        return TimedRead(
            f"max({column}) of {relation}",
            PROBE_LIMIT,
            lambda: conn.execute(query).fetchone(),
        )

    return [
        TimedRead("mt data status", STATUS_LIMIT, status),
        newest(MINUTE_COVERAGE_VIEW, CONTENT_EDGE_COLUMN),
        newest(MINUTE_OHLCV_TABLE, "time"),
    ]


def check_times(reads: Iterable[TimedRead], clock: Callable[[], float]) -> str:
    """Each read's median of three stays under its limit."""
    seen: list[str] = []
    slow: list[str] = []
    for timed in reads:
        taken: list[float] = []
        for _ in range(_TIMES_MEASURED):
            began = clock()
            timed.read()
            taken.append(clock() - began)
        limit = timed.limit.total_seconds()
        seen.append(f"{timed.name} {median(taken):.2f} s (limit {limit} s)")
        if median(taken) >= limit:
            slow.append(timed.name)
    if slow:
        raise CheckFailed(f"too slow: {', '.join(slow)}; {', '.join(seen)}")
    return ", ".join(seen)


# --- API ----------------------------------------------------------------------

#: A moved ticker, and the symbol its bars must be gone from, if one is listed.
MOVED_TICKERS = (("SATS_old", None), ("BCOM_old", "BCOM"), ("NINE_old3", "NINE"))
ROLLED_TICKER = "AAPL"
ROLLED_DAYS = (date(2004, 1, 5), LAST_SESSION)
ROLLED_GRANULARITIES = ("5m", "15m", "1h", "4h")


def last_bar_day(conn: psycopg.Connection[Any], symbol: str) -> date:
    """The UTC day of the symbol's last stored bar: the API's days are UTC."""
    query = sql.SQL("SELECT max(time) FROM {} WHERE symbol = %s")
    row = conn.execute(
        query.format(sql.Identifier(MINUTE_OHLCV_TABLE)), (symbol,)
    ).fetchone()
    if row is None or row[0] is None:
        raise CheckFailed(f"no bar of {symbol} is stored")
    last: datetime = row[0]
    return last.astimezone(UTC).date()


def check_api(get: Callable[[str], Any], last_day: Callable[[str], date]) -> str:
    """Through mt-serve: moved tickers answer under their new symbol only, and
    every rollup answers at both ends of the history."""

    def bars(symbol: str, granularity: str, day: date) -> int:
        answer = get(
            f"/api/v1/bars/{symbol}?granularity={granularity}&start={day}&end={day}"
        )
        return len(answer["bars"])

    problems: list[str] = []
    for moved, holder in MOVED_TICKERS:
        day = last_day(moved)
        if not bars(moved, "1m", day):
            problems.append(f"no 1m bars of {moved} on {day}")
        if holder is not None and bars(holder, "1m", day):
            problems.append(f"{holder} still has the 1m bars of {moved} on {day}")
    for day in ROLLED_DAYS:
        for granularity in ROLLED_GRANULARITIES:
            if not bars(ROLLED_TICKER, granularity, day):
                problems.append(f"no {granularity} bars of {ROLLED_TICKER} on {day}")
    if problems:
        raise CheckFailed("; ".join(problems))
    return (
        f"{', '.join(moved for moved, _ in MOVED_TICKERS)} and every rollup of "
        f"{ROLLED_TICKER} answer"
    )


# --- health -------------------------------------------------------------------


def judge_health(baseline: Iterable[str], health_json: str) -> str:
    """No check that passed before the first run fails now.

    A backup row whose only problem is the growth flag is left out: the restore
    writes far more than the alarm's daily limit, and the flag clears by itself.
    """
    now = {row["name"]: row for row in health_checks(health_json)}
    names = list(baseline)
    left_out: list[str] = []
    problems: list[str] = []
    for name in names:
        row = now.get(name)
        if row is None:
            problems.append(f"{name}: no longer reported")
        elif not row["ok"]:
            if _only_growth(name, row["detail"]):
                left_out.append(name)
            else:
                problems.append(f"{name}: {row['detail']}")
    if problems:
        raise CheckFailed("; ".join(problems))
    note = f"; left out for {BACKUP_GROWTH_FLAG}: {', '.join(left_out)}"
    return (
        f"{len(names) - len(left_out)} checks that passed before still pass"
        f"{note if left_out else ''}"
    )


def _only_growth(name: str, detail: str) -> bool:
    return name.startswith(CHECK_PREFIX) and all(
        problem.startswith(BACKUP_GROWTH_FLAG)
        for problem in detail.split(PROBLEM_SEPARATOR)
    )
