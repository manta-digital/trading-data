#!/usr/bin/env python
"""Report the daily bars of stocks that are missing and that Alpaca has (195 D12).

    uv run python scripts/check_195_daily_holes.py
    uv run python scripts/check_195_daily_holes.py --fill FILE

The report compares every session since 2016-01-04, where Alpaca's history begins, up
to the last one read from Polygon. It writes nothing to the database. Each finished
batch of symbols is a file in ``/data/backup/195-daily-holes-{stamp}/``; after the last
one they become ``195-daily-holes-{stamp}.csv``. After a failure or a kill the same
command goes on with the batches that are missing.

A line of the file is a session with trades and without a stored bar: the symbol, the
day, Alpaca's bar as traded, and whether it is the same company's, which
``cutover_195_hole_rule.py`` decides. ``--fill`` stores the lines that say ``yes``; see
``cutover_195_hole_fill.py``.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from collections import defaultdict
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import asdict, dataclass
from datetime import date
from itertools import batched
from pathlib import Path
from typing import Any, Final

import httpx
import pandas as pd
import psycopg

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import cutover_195_common as common  # noqa: E402
from cutover_195_hole_fill import HEADER, LABEL, PLAN, SAME, fill  # noqa: E402
from cutover_195_hole_rule import find_missing_days  # noqa: E402
from cutover_195_price_bars import TradedBars  # noqa: E402
from cutover_common import say  # noqa: E402

from manta_trading.constants import (  # noqa: E402
    ALPACA_SYMBOLS_PER_REQUEST,
    US_EQUITY_CALENDAR_ID,
)
from manta_trading.data.acquisition.daemon.daily_bars import (  # noqa: E402
    former_holder_end,
)
from manta_trading.data.adjustment.price_check import (  # noqa: E402
    read_daily_bars,
    read_recent_splits,
)
from manta_trading.data.adjustment.price_level import PRICES  # noqa: E402
from manta_trading.data.adjustment.split_store import new_york_today  # noqa: E402
from manta_trading.data.adjustment.traded_bars import (  # noqa: E402
    FIRST_TRADED_DAY,
    TradedBarsError,
)
from manta_trading.data.historical_minute.alpaca_symbols import (  # noqa: E402
    to_alpaca_symbol,
)
from manta_trading.data.universe.eodhd_classification import EodhdType  # noqa: E402

_FORMER_HOLDER: Final = "_old"
"""In the symbol of a ticker that another company took over."""


@dataclass(frozen=True)
class Plan:
    """What one report compares. A rerun goes on with the same one."""

    last: str
    """Its last session."""
    batches: list[list[str]]
    former: list[str]
    """Left out: Alpaca knows a ticker's present holder only."""
    unspelled: list[str]
    """Left out: the symbol has no spelling at Alpaca."""


# --- the plan -----------------------------------------------------------------


def make_plan(conn: psycopg.Connection[Any]) -> Plan:
    """Every stock, listed or not, that traded since Alpaca's history begins."""
    newest = conn.execute("SELECT max(session_date) FROM daily_session_reads")
    last = (newest.fetchone() or (None,))[0]
    if last is None:
        raise common.StepFailed("no session was read from Polygon yet")
    rows = conn.execute(
        "SELECT symbol FROM instruments WHERE eodhd_type <> %s"
        " AND (delisted_date IS NULL OR delisted_date >= %s) ORDER BY symbol",
        (EodhdType.INDEX, FIRST_TRADED_DAY),
    ).fetchall()
    symbols = [symbol for (symbol,) in rows]
    former = [one for one in symbols if _FORMER_HOLDER in one]
    named = {one: to_alpaca_symbol(one) for one in symbols if one not in former}
    return Plan(
        last=last.isoformat(),
        batches=_batches({one: name for one, name in named.items() if name}),
        former=former,
        unspelled=[one for one, name in named.items() if not name],
    )


def _batches(named: dict[str, str]) -> list[list[str]]:
    """Batches of our symbols. Two with one spelling at Alpaca, such as ``BA-PA`` and
    ``BA-P-A``, never share one: an answer has room for one of them."""
    rounds: defaultdict[int, list[str]] = defaultdict(list)
    seen: defaultdict[str, int] = defaultdict(int)
    for symbol, name in named.items():
        rounds[seen[name]].append(symbol)
        seen[name] += 1
    return [
        list(batch)
        for symbols in rounds.values()
        for batch in batched(symbols, ALPACA_SYMBOLS_PER_REQUEST)
    ]


def open_folder(conn: psycopg.Connection[Any]) -> tuple[Path, Plan]:
    """The newest folder without an end result, or a new one."""
    finished = common.stamped(LABEL, ".csv")
    folders = [
        folder
        for stamp, folder in common.stamped(LABEL).items()
        if stamp not in finished
    ]
    folder = folders[-1] if folders else None
    if folder is None:
        folder = common.BACKUPS / f"195-{LABEL}-{common.new_stamp()}"
        folder.mkdir(parents=True)
    path = folder / PLAN
    if not path.exists():
        text = json.dumps(asdict(make_plan(conn)))
        unfinished = path.with_name(f"{PLAN}.part")
        unfinished.write_text(text, encoding="utf-8")
        unfinished.rename(path)
    return folder, Plan(**json.loads(path.read_text(encoding="utf-8")))


# --- the holes ----------------------------------------------------------------

type Line = tuple[str, date, float, float, float, float, int, str]


def find_holes(
    conn: psycopg.Connection[Any],
    alpaca: TradedBars,
    symbols: Sequence[str],
    last: date,
) -> Iterator[Line]:
    """The lines of one batch."""
    traded = asyncio.run(alpaca.fetch(symbols, FIRST_TRADED_DAY, last))
    stored = read_daily_bars(conn, list(traded), FIRST_TRADED_DAY, last)
    splits = read_recent_splits(conn, list(traded), FIRST_TRADED_DAY, new_york_today())
    ends = _read_ends(conn, symbols)
    sessions = _read_sessions(conn, last)
    calendar_begins = min(sessions)

    def is_session(day: date) -> bool:
        # Before our calendar begins, a day with trades was one.
        return day in sessions or day < calendar_begins

    for symbol in symbols:
        if symbol not in traded:
            continue
        bars = stored.get(symbol)
        held_until = former_holder_end(conn, symbol)
        end = ends.get(symbol, last) or (last if bars is None else bars.index[-1])
        for day, same in find_missing_days(
            bars,
            traded[symbol],
            splits.get(symbol, []),
            is_session=is_session,
            end=end,
        ):
            # Alpaca has the days of a ticker's former holder under it too, and
            # nothing says when after them the present one began.
            if held_until is None:
                yield _line(symbol, day, traded[symbol], same=same)
            elif day > held_until:
                begun = bars is not None and day > bars.index[0]
                yield _line(symbol, day, traded[symbol], same=same and begun)


def _line(symbol: str, day: date, traded: pd.DataFrame, *, same: bool) -> Line:
    bar = traded.loc[day]
    opened, high, low, close = (float(bar[name]) for name in PRICES)
    volume = int(bar["volume"])
    return symbol, day, opened, high, low, close, volume, SAME[same]


def _read_ends(
    conn: psycopg.Connection[Any], symbols: Iterable[str]
) -> dict[str, date | None]:
    """The last day of those no longer listed, as far as it is known. What Alpaca has
    under the ticker after it may be the next holder's."""
    return dict(
        conn.execute(
            "SELECT symbol, delisted_date FROM instruments"
            " WHERE symbol = ANY(%s)"
            " AND (delisted_at_eodhd OR delisted_date IS NOT NULL)",
            (list(symbols),),
        ).fetchall()
    )


def _read_sessions(conn: psycopg.Connection[Any], last: date) -> set[date]:
    """The sessions of our calendar, which begins in 2020."""
    rows = conn.execute(
        "SELECT session_date FROM trading_sessions"
        " WHERE calendar_id = %s AND session_date <= %s",
        (US_EQUITY_CALENDAR_ID, last),
    ).fetchall()
    if not rows:
        raise common.StepFailed("no NYSE session is stored")
    return {row[0] for row in rows}


# --- the report ---------------------------------------------------------------


def report() -> int:
    """Write the file; the exit code."""
    try:
        with psycopg.connect(
            common.database_url(),
            autocommit=True,
            options="-c default_transaction_read_only=on",
        ) as conn:
            say(common.require_loaded_minutes(conn))
            _write_report(conn, common.alpaca_client())
    except (httpx.HTTPError, TradedBarsError, common.StepFailed) as exc:
        say(f"FAIL: {exc}; the same command goes on from here")
        return 1
    return 0


def _write_report(conn: psycopg.Connection[Any], alpaca: TradedBars) -> None:
    folder, plan = open_folder(conn)
    last = date.fromisoformat(plan.last)
    files = [folder / f"batch-{n:04}.csv" for n in range(1, len(plan.batches) + 1)]
    for path, symbols in zip(files, plan.batches, strict=True):
        if not path.exists():
            common.write_rows(path, HEADER, find_holes(conn, alpaca, symbols, last))
            say(f"  {path.name} of {len(files)} written")
    lines = [line for path in files for line in common.read_rows(path, HEADER)]
    whole = folder.with_name(f"{folder.name}.csv")
    common.write_rows(whole, HEADER, lines)
    same = sum(line[-1] == SAME[True] for line in lines)
    say(f"{sum(map(len, plan.batches)):,} symbols compared up to {last}")
    say(
        f"left out: {len(plan.former):,} former holders of a ticker,"
        f" {len(plan.unspelled):,} without a spelling at Alpaca"
    )
    say(f"{len(lines):,} holes, {same:,} of them in the same company's history")
    say(f"written to {whole}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--fill", metavar="FILE", type=Path)
    args = parser.parse_args(argv)
    return report() if args.fill is None else fill(args.fill)


if __name__ == "__main__":
    sys.exit(main())
