"""One-off: correct stored daily volume from the EODHD copy taken 2026-12-21.

Two faults put wrong volumes in ``daily_ohlcv`` (9eb0083d stops the first):

- ``early``: a bar stored within ``EARLY_DAYS`` of its session holds EODHD's
  volume from before it was final (JPM 2026-12-01: 5,293,775 stored,
  5,735,172 final).
- ``history``: EODHD restates a symbol's whole volume history in current
  shares after a split, so a symbol that split after its history was fetched
  holds volumes in stale share units.

The copy holds EODHD's full daily history for every stored symbol as of
2026-12-21, one ``<symbol>.json.gz`` per symbol. The copy also differs from the
stored bars in ways that are neither fault (volumes once rounded to hundreds,
restated prices); those rows are counted and left alone.

    compare   read-only; writes a plan (per symbol: rule, rows, their span)
    apply     updates ``volume`` for the plan's rows, after writing the old
              values to an undo file

The database URL is read from the named key of the named env file; nothing is
taken from the ambient environment. Only ``volume`` is written.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import re
import sys
from datetime import UTC, date, datetime
from decimal import Decimal
from enum import StrEnum
from pathlib import Path

import psycopg

BATCH_SYMBOLS = 200
EARLY_DAYS = 3
"""A bar stored this soon after its session may hold a volume that was not final.
Measured 2026-12-21: bars stored three or more days after their session match
the final figure; bars stored the next day are short on 16% to 52% of names."""
PRICE_TOLERANCE = "0.00005"
SUFFIX = ".json.gz"


class Rule(StrEnum):
    EARLY = "early"
    HISTORY = "history"


STAGE_DDL = (
    "CREATE TEMP TABLE IF NOT EXISTS _fix_stage "
    "(symbol text, time timestamptz, volume bigint) ON COMMIT DELETE ROWS"
)
EARLY_SQL = f"d.created_at - d.time < interval '{EARLY_DAYS} days'"
EARLY_DIFF = f"d.volume <> s.volume AND {EARLY_SQL}"
COMPARE_SQL = f"""
    SELECT s.symbol
         , count(*) AS in_copy
         , count(d.symbol) AS matched
         , count(*) FILTER (WHERE d.volume <> s.volume) AS differs
         , min(s.time) FILTER (WHERE d.volume <> s.volume) AS first_diff
         , max(s.time) FILTER (WHERE d.volume <> s.volume) AS last_diff
         , count(*) FILTER (WHERE {EARLY_DIFF}) AS early
         , min(s.time) FILTER (WHERE {EARLY_DIFF}) AS first_early
         , max(s.time) FILTER (WHERE {EARLY_DIFF}) AS last_early
         , (min(d.created_at) AT TIME ZONE 'UTC')::date AS history_fetched
         , count(*) FILTER (
               WHERE d.symbol IS NOT NULL
                 AND (abs(d.close - s.close) > {PRICE_TOLERANCE}
                      OR abs(d.open - s.open) > {PRICE_TOLERANCE})
           ) AS price_differs
      FROM unnest(%s::text[], %s::timestamptz[], %s::bigint[],
                  %s::numeric[], %s::numeric[])
           AS s(symbol, time, volume, open, close)
      LEFT JOIN (
               SELECT symbol, time, volume, open, close, created_at
                 FROM daily_ohlcv
                WHERE symbol = ANY(%s)
           ) d ON d.symbol = s.symbol AND d.time = s.time
     GROUP BY s.symbol
"""


def db_url(env_file: Path, key: str) -> str:
    for line in env_file.read_text().splitlines():
        match = re.match(rf"\s*(?:export\s+)?{re.escape(key)}\s*=\s*(.*)", line)
        if match:
            url = match[1].strip().strip("\"'")
            return re.sub(r"^postgresql\+\w+", "postgresql", url)
    raise SystemExit(f"{key} not found in {env_file}")


def copy_rows(copy_dir: Path, symbol: str) -> list[tuple]:
    """The copy's usable bars for one symbol; a bar missing a price is skipped."""
    with gzip.open(copy_dir / f"{symbol}{SUFFIX}") as handle:
        bars = json.load(handle)
    rows = []
    for bar in bars:
        prices = [bar.get(name) for name in ("open", "high", "low", "close")]
        if any(price is None for price in prices) or bar.get("volume") is None:
            continue
        day = date.fromisoformat(bar["date"])
        when = datetime(day.year, day.month, day.day, tzinfo=UTC)
        # JSON mixes 10 and 10.5; one numeric type per column.
        rows.append(
            (symbol, when, int(bar["volume"]), *(Decimal(str(p)) for p in prices))
        )
    return rows


def last_splits(conn: psycopg.Connection) -> dict[str, date]:
    rows = conn.execute("SELECT symbol, max(ex_date) FROM splits GROUP BY symbol")
    return {symbol: ex_date for symbol, ex_date in rows}


def compare(conn: psycopg.Connection, copy_dir: Path, plan_path: Path) -> None:
    symbols = sorted(path.name[: -len(SUFFIX)] for path in copy_dir.glob(f"*{SUFFIX}"))
    splits = last_splits(conn)
    plan: dict[str, dict] = {}
    names = ("in_copy", "matched", "differs", "price_differs", "left_alone")
    totals = dict.fromkeys(names, 0)
    for start in range(0, len(symbols), BATCH_SYMBOLS):
        batch = symbols[start : start + BATCH_SYMBOLS]
        rows = [row for symbol in batch for row in copy_rows(copy_dir, symbol)]
        # Passed as arrays, not staged: this connection is read-only.
        columns = [[row[index] for row in rows] for index in (0, 1, 2, 3, 6)]
        with conn.transaction(), conn.cursor() as cur:
            cur.execute(COMPARE_SQL, (*columns, batch))
            for row in cur:
                sym, in_copy, matched, differs, first, last = row[:6]
                early, first_early, last_early, fetched, price = row[6:]
                totals["in_copy"] += in_copy
                totals["matched"] += matched
                totals["differs"] += differs
                totals["price_differs"] += price
                split = splits.get(sym)
                if differs and split and fetched and split > fetched:
                    entry = (Rule.HISTORY, differs, first, last)
                elif early:
                    entry = (Rule.EARLY, early, first_early, last_early)
                else:
                    totals["left_alone"] += differs
                    continue
                totals["left_alone"] += differs - entry[1]
                plan[sym] = {
                    "rule": str(entry[0]),
                    "rows": entry[1],
                    "first": entry[2].isoformat(),
                    "last": entry[3].isoformat(),
                }
        done = min(start + BATCH_SYMBOLS, len(symbols))
        print(f"compared {done} of {len(symbols)} symbols | {totals}", flush=True)
    plan_path.write_text(json.dumps({"totals": totals, "symbols": plan}))
    for rule in Rule:
        chosen = [entry for entry in plan.values() if entry["rule"] == rule]
        rows_total = sum(entry["rows"] for entry in chosen)
        print(f"rule {rule}: {len(chosen)} symbols, {rows_total} rows")
    print(f"COMPARE_DONE {totals}")


def apply(
    conn: psycopg.Connection, copy_dir: Path, plan_path: Path, undo: Path
) -> None:
    plan = json.loads(plan_path.read_text())["symbols"]
    updated = 0
    with gzip.open(undo, "wt", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("symbol", "time", "old_volume", "new_volume"))
        for number, (symbol, entry) in enumerate(sorted(plan.items()), start=1):
            first = datetime.fromisoformat(entry["first"])
            last = datetime.fromisoformat(entry["last"])
            rows = [r[:3] for r in copy_rows(copy_dir, symbol) if first <= r[1] <= last]
            only_early = f"AND {EARLY_SQL}" if entry["rule"] == Rule.EARLY else ""
            # The span is this symbol's planned rows only, so compressed
            # history outside it is never decompressed.
            where = (
                "d.symbol = %s AND d.time BETWEEN %s AND %s "
                "AND s.symbol = d.symbol AND s.time = d.time "
                f"AND d.volume <> s.volume {only_early}"
            )
            with conn.transaction(), conn.cursor() as cur:
                cur.execute(
                    "SET LOCAL "
                    "timescaledb.max_tuples_decompressed_per_dml_transaction = 0"
                )
                cur.execute(STAGE_DDL)
                with cur.copy("COPY _fix_stage (symbol, time, volume) FROM STDIN") as c:
                    for row in rows:
                        c.write_row(row)
                cur.execute(
                    "SELECT d.symbol, d.time, d.volume, s.volume "
                    f"FROM daily_ohlcv d, _fix_stage s WHERE {where}",
                    (symbol, first, last),
                )
                writer.writerows(cur.fetchall())
                cur.execute(
                    "UPDATE daily_ohlcv d SET volume = s.volume "
                    f"FROM _fix_stage s WHERE {where}",
                    (symbol, first, last),
                )
                updated += cur.rowcount
            if number % 500 == 0 or number == len(plan):
                print(f"applied {number} of {len(plan)} | rows {updated}", flush=True)
    print(f"APPLY_DONE rows updated {updated} | undo file {undo}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=("compare", "apply"))
    parser.add_argument("--env-file", type=Path, required=True)
    parser.add_argument("--url-key", required=True)
    parser.add_argument("--copy-dir", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--undo", type=Path, help="required for apply")
    args = parser.parse_args()
    url = db_url(args.env_file, args.url_key)
    read_only = "on" if args.action == "compare" else "off"
    options = f"-c default_transaction_read_only={read_only} -c timezone=UTC"
    with psycopg.connect(url, options=options) as conn:
        database = conn.execute("SELECT current_database()").fetchone()
        print(f"{args.action} against database {database[0] if database else '?'}")
        if args.action == "compare":
            compare(conn, args.copy_dir, args.plan)
        elif args.undo is None:
            sys.exit("apply needs --undo")
        else:
            apply(conn, args.copy_dir, args.plan, args.undo)


if __name__ == "__main__":
    main()
