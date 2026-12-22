"""One-off: correct early-stored daily prices from the EODHD copy taken 2026-12-21.

Companion to ``fix_daily_volume_from_eodhd_copy.py`` and the same fault: a bar
stored within ``EARLY_DAYS`` of its session is preliminary. Besides a short
volume, about one stock in ten per session had an open, high or low that EODHD
later changed; where the two differ, the later value agrees with Polygon 97% of
the time (2026-10-19 and 2026-12-01).

    compare   read-only; writes a plan (per symbol: rows to change, their span)
    apply     updates open, high, low and close for the plan's rows, after
              writing the old values to an undo file

Only bars stored early are touched. A difference under ``PRICE_REVISION`` is
EODHD now serving two decimals where four are stored, and is left alone.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import psycopg

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fix_daily_volume_from_eodhd_copy import (  # noqa: E402
    BATCH_SYMBOLS,
    EARLY_SQL,
    SUFFIX,
    copy_rows,
    db_url,
)

SINCE = datetime(2026, 5, 1, tzinfo=UTC)
"""No bar was stored early before the nightly pass began (first: 2026-05-08)."""
PRICE_REVISION = "0.0051"
FIELDS = ("open", "high", "low", "close")
DIFFERS = " OR ".join(f"abs(d.{name} - s.{name}) > {PRICE_REVISION}" for name in FIELDS)
STAGE_DDL = (
    "CREATE TEMP TABLE IF NOT EXISTS _fix_price_stage (symbol text, "
    "time timestamptz, open numeric, high numeric, low numeric, close numeric) "
    "ON COMMIT DELETE ROWS"
)
COMPARE_SQL = f"""
    SELECT s.symbol
         , count(*) AS changed
         , min(s.time) AS first_diff
         , max(s.time) AS last_diff
      FROM unnest(%s::text[], %s::timestamptz[], %s::numeric[], %s::numeric[],
                  %s::numeric[], %s::numeric[])
           AS s(symbol, time, open, high, low, close)
      JOIN (
               SELECT symbol, time, open, high, low, close, created_at
                 FROM daily_ohlcv
                WHERE symbol = ANY(%s)
                  AND time >= %s
           ) d ON d.symbol = s.symbol AND d.time = s.time
     WHERE {EARLY_SQL}
       AND ({DIFFERS})
     GROUP BY s.symbol
"""


def recent_rows(copy_dir: Path, symbol: str) -> list[tuple]:
    """(symbol, time, open, high, low, close) for the copy's bars since ``SINCE``."""
    return [
        (row[0], row[1], *row[3:7])
        for row in copy_rows(copy_dir, symbol)
        if row[1] >= SINCE and all(price > 0 for price in row[3:7])
    ]


def compare(conn: psycopg.Connection, copy_dir: Path, plan_path: Path) -> None:
    symbols = sorted(path.name[: -len(SUFFIX)] for path in copy_dir.glob(f"*{SUFFIX}"))
    plan: dict[str, dict] = {}
    for start in range(0, len(symbols), BATCH_SYMBOLS):
        batch = symbols[start : start + BATCH_SYMBOLS]
        rows = [row for symbol in batch for row in recent_rows(copy_dir, symbol)]
        if not rows:
            continue
        columns = [[row[index] for row in rows] for index in range(6)]
        with conn.transaction(), conn.cursor() as cur:
            cur.execute(COMPARE_SQL, (*columns, batch, SINCE))
            for symbol, changed, first, last in cur:
                plan[symbol] = {
                    "rows": changed,
                    "first": first.isoformat(),
                    "last": last.isoformat(),
                }
    plan_path.write_text(json.dumps({"symbols": plan}))
    total = sum(entry["rows"] for entry in plan.values())
    print(f"COMPARE_DONE {len(plan)} symbols, {total} bars with a revised price")


def apply(
    conn: psycopg.Connection, copy_dir: Path, plan_path: Path, undo: Path
) -> None:
    plan = json.loads(plan_path.read_text())["symbols"]
    where = (
        "d.symbol = %s AND d.time BETWEEN %s AND %s "
        "AND s.symbol = d.symbol AND s.time = d.time "
        f"AND {EARLY_SQL} AND ({DIFFERS})"
    )
    updated = 0
    with gzip.open(undo, "wt", newline="") as handle:
        writer = csv.writer(handle)
        old = [f"old_{name}" for name in FIELDS]
        writer.writerow(("symbol", "time", *old, *(f"new_{name}" for name in FIELDS)))
        for number, (symbol, entry) in enumerate(sorted(plan.items()), start=1):
            first = datetime.fromisoformat(entry["first"])
            last = datetime.fromisoformat(entry["last"])
            rows = [r for r in recent_rows(copy_dir, symbol) if first <= r[1] <= last]
            with conn.transaction(), conn.cursor() as cur:
                cur.execute(
                    "SET LOCAL "
                    "timescaledb.max_tuples_decompressed_per_dml_transaction = 0"
                )
                cur.execute(STAGE_DDL)
                with cur.copy(
                    "COPY _fix_price_stage (symbol, time, open, high, low, close) "
                    "FROM STDIN"
                ) as copy:
                    for row in rows:
                        copy.write_row(row)
                cur.execute(
                    "SELECT d.symbol, d.time, d.open, d.high, d.low, d.close, "
                    "s.open, s.high, s.low, s.close "
                    f"FROM daily_ohlcv d, _fix_price_stage s WHERE {where}",
                    (symbol, first, last),
                )
                writer.writerows(cur.fetchall())
                cur.execute(
                    "UPDATE daily_ohlcv d SET open = s.open, high = s.high, "
                    "low = s.low, close = s.close "
                    f"FROM _fix_price_stage s WHERE {where}",
                    (symbol, first, last),
                )
                updated += cur.rowcount
            if number % 1000 == 0 or number == len(plan):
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
