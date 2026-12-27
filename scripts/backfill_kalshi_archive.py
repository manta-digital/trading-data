#!/usr/bin/env python3
"""Store the archived Kalshi markets, and their trades, that the first archive
walk missed (see ``manta_trading.data.kalshi.archive_backfill``).

    uv run python scripts/backfill_kalshi_archive.py --series KXA,KXB
    uv run python scripts/backfill_kalshi_archive.py \
        --created-before 2025-12-31 --cursor-file ~/kalshi-archive.cursor

Run it as the operator from the checkout of the release that production runs.
It writes to PRODUCTION, with the database, the Kalshi key and the collection
rule in ``/etc/manta-trading.env``. It holds ``mt-kalshi-pass.timer`` for as
long as it runs, since the pass and this share one lock, and releases it
whatever happens; the next pass catches up, and fetches the candles.

``--series`` walks the named series whole. ``--created-before`` walks the rest
of the archive from that day down; with ``--cursor-file`` a repeat continues
from the last page that was stored.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import logging
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit

from cutover_common import ENV_FILE, env_value, hold_timer, out, release_timer

from manta_trading.config import Settings
from manta_trading.data.kalshi.archive_backfill import ArchiveBackfill
from manta_trading.data.kalshi.client import KalshiClient
from manta_trading.data.kalshi.constants import KALSHI_MVE_FILTER
from manta_trading.data.kalshi.repository import CatalogRepository
from manta_trading.data.kalshi.run_context import open_kalshi_run
from manta_trading.data.kalshi.trade_repository import TradeRepository

DB_KEY = "MT_TIMESCALE_DB_URL"
KALSHI_PREFIX = "MT_KALSHI_"
#: How far below the asked day the first market may be created: the archive
#: has some markets on every day, so more means the cursor was not understood.
CURSOR_TOLERANCE = timedelta(days=2)


def _varint(value: int) -> bytes:
    encoded = bytearray()
    while value > 0x7F:
        encoded.append(value & 0x7F | 0x80)
        value >>= 7
    encoded.append(value)
    return bytes(encoded)


def cursor_before(day: datetime) -> str:
    """An archive cursor at ``day``. Kalshi's own is base64 of a protobuf
    message: 1 = the last market's creation as a Timestamp, 2 = its ticker.
    ``check_cursor`` proves it before anything is written."""
    timestamp = b"\x08" + _varint(int(day.timestamp()))
    ticker = b"A"
    message = b"\n" + _varint(len(timestamp)) + timestamp
    message += b"\x12" + _varint(len(ticker)) + ticker
    return base64.urlsafe_b64encode(message).decode().rstrip("=")


async def check_cursor(client: KalshiClient, cursor: str, day: datetime) -> None:
    page = await client.get_historical_markets(
        cursor=cursor, limit=1, mve_filter=KALSHI_MVE_FILTER
    )
    created = page.markets[0].created_time if page.markets else None
    if created is None or not day - CURSOR_TOLERANCE <= created <= day:
        raise SystemExit(
            f"the archive did not start at {day:%Y-%m-%d}: its first market was "
            f"created {created}; Kalshi's cursor format may have changed"
        )


def production_settings(text: str) -> Settings:
    """Settings from production's environment file alone: the checkout's
    ``.env`` is not read, and the operator's own Kalshi variables are dropped."""
    for key in [k for k in os.environ if k.startswith(KALSHI_PREFIX)]:
        del os.environ[key]
    os.environ[DB_KEY] = env_value(text, DB_KEY)
    for line in text.splitlines():
        key = line.strip().removeprefix("export ").partition("=")[0].strip()
        if key.startswith(KALSHI_PREFIX):
            os.environ[key] = env_value(text, key)
    return Settings(_env_file=None)


async def backfill(
    args: argparse.Namespace, settings: Settings, resume_at: str | None
) -> None:
    saved: Path | None = args.cursor_file
    async with open_kalshi_run(settings, None) as run:
        job = ArchiveBackfill(
            run.client,
            TradeRepository(
                run.conn,
                settings.collection_rule(),
                trades_excluded=settings.kalshi_trades_excluded_categories,
            ),
            CatalogRepository(run.conn),
            run_id=run.run_id,
        )
        if args.series:
            for series in args.series.split(","):
                await job.run(series=series.strip())
        else:
            cursor = resume_at or cursor_before(args.created_before)
            if resume_at is None:
                await check_cursor(run.client, cursor, args.created_before)
            await job.run(
                cursor=cursor, save_cursor=saved.write_text if saved else None
            )
        print(job.result)
        if job.result.skipped:
            raise SystemExit(f"{len(job.result.skipped)} markets skipped, named above")


def _day(text: str) -> datetime:
    return datetime.fromisoformat(text).replace(tzinfo=UTC)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("--series", help="series tickers, comma-separated")
    what.add_argument("--created-before", type=_day, metavar="YYYY-MM-DD")
    parser.add_argument("--cursor-file", type=Path)
    args = parser.parse_args()
    if args.series and args.cursor_file:
        parser.error("--cursor-file goes with --created-before")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    settings = production_settings(out(["cat", str(ENV_FILE)], sudo=True))
    target = urlsplit(str(settings.timescale_db_url))
    print(f"    database: {target.hostname}:{target.port}{target.path}")
    print(f"    {settings.collection_rule().describe()}")
    saved: Path | None = args.cursor_file
    resume_at = saved.read_text().strip() if saved and saved.exists() else None
    if resume_at is not None:
        print(f"    resuming from {saved}; --created-before is not used")
    held = hold_timer()
    try:
        asyncio.run(backfill(args, settings, resume_at))
    finally:
        release_timer(held)


if __name__ == "__main__":
    main()
