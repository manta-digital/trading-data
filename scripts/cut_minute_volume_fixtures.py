"""Cut the minute-volume fixtures of slice 178 (design D8) and slice 180.

By default three kinds of file, all written to ``test/fixtures/minute_volume/``
and described in the README there:

- ``market_<session>.csv``: every liquid stock and ETF of one session, from a
  database that still holds that session's minute bars. 2026-12-04 is
  constructed: EODHD's final daily volume stands in for the minute sum.
- ``bars_<symbol>_<session>.csv``: one symbol's stored bars over the session's
  span.
- ``alpaca_<symbol>_<session>_page<n>.json``: Alpaca's response bodies, as sent.

The span, the liquidity test and the ratio inputs are computed here with this
script's own SQL, so the fixtures do not depend on the code they test. Rows are
ordered, so a rerun over the same sources writes byte-identical files.

Manual, developer-run. The database is read-only. Alpaca's credentials come from
``MT_ALPACA_API_KEY`` and ``MT_ALPACA_API_SECRET``. Usage::

    uv run python scripts/cut_minute_volume_fixtures.py --db-url "$RESTORE" \
        --eodhd-dir /data/eodhd-final-pull/eod

With ``--many-symbols`` it cuts only the answers of Alpaca's many-symbol endpoint
into ``test/fixtures/alpaca_trades/``, and needs no database::

    uv run python scripts/cut_minute_volume_fixtures.py --many-symbols
"""

from __future__ import annotations

import argparse
import csv
import gzip
import itertools
import json
from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import httpx
import psycopg

from manta_trading.config import Settings
from manta_trading.data.adjustment.k_factor import Split, compute_k_factor
from manta_trading.data.universe.eodhd_classification import EodhdType

FIXTURES = Path(__file__).resolve().parents[1] / "test" / "fixtures"
OUT = FIXTURES / "minute_volume"
MANY_OUT = FIXTURES / "alpaca_trades"

ET = ZoneInfo("America/New_York")
CALENDAR = "NYSE"
LIQUID_MIN_SHARES = 1_000_000
#: From this session the daily bar counts from the previous extended close (D1).
OVERNIGHT_FIRST_SESSION = date(2026, 12, 7)

#: Sessions whose stored minutes are wrong, each in its own way.
FAULTY_SESSIONS = (date(2020, 6, 1), date(2026, 12, 1), date(2026, 12, 8))
#: The constructed session: first-stored against final daily volume.
REVISIONS_SESSION = date(2026, 12, 4)

BARS_SYMBOLS = ("JPM", "IWM")
BARS_SESSIONS = (date(2026, 12, 1), date(2026, 11, 27), date(2026, 12, 8))

ALPACA_URL = "https://data.alpaca.markets/v2/stocks/{symbol}/trades"
ALPACA_SYMBOL = "TC"
ALPACA_SESSION = date(2026, 12, 8)
ALPACA_PAGE_LIMIT = 100
ALPACA_TIMEOUT_SECONDS = 30.0

MANY_URL = "https://data.alpaca.markets/v2/stocks/trades"
#: SIF's trades fill more than one page; UUU has none in the span.
MANY_SYMBOLS = ("SIF", "TC", "UG", "UUU")
MANY_START = datetime(2026, 12, 8, 15, 0, tzinfo=UTC)
MANY_END = datetime(2026, 12, 8, 16, 5, tzinfo=UTC)
#: Whole minutes that the batch does not hold, by file name.
MANY_MINUTES = {
    "official_close_only": ("ACU", datetime(2026, 12, 8, 23, 30, tzinfo=UTC)),
    "canceled_trade": ("MKL", datetime(2026, 12, 8, 20, 42, tzinfo=UTC)),
}
MISSING_AUCTION = (
    "IDT",
    datetime(2026, 12, 17, 20, 59, tzinfo=UTC),
    datetime(2026, 12, 17, 21, 10, 1, tzinfo=UTC),
)
"""A close whose auction Alpaca has only as the exchange's report (issue #88)."""
#: No ticker has digits, so Alpaca refuses the batch and names this one.
MALFORMED_SYMBOLS = ("AAPL", "BAD123X", "MSFT")
RATE_LIMIT_PREFIX = "x-ratelimit-"

MARKET_COLUMNS = ("symbol", "minute_volume", "daily_volume", "splits")
BARS_COLUMNS = ("time", "open", "volume")

_BOUNDS = """
SELECT session_date, extended_close_utc
FROM trading_sessions
WHERE calendar_id = %s AND session_date <= %s
ORDER BY session_date DESC
LIMIT 2
"""
_DAILY = """
SELECT d.symbol, d.volume
FROM daily_ohlcv d
WHERE d.time = %s
  AND EXISTS (
      SELECT 1 FROM instruments i
      WHERE i.symbol = d.symbol AND i.eodhd_type <> %s
  )
ORDER BY d.symbol
"""
_MINUTE_SUMS = """
SELECT symbol, sum(volume)::bigint
FROM minute_ohlcv
WHERE time >= %s AND time < %s
GROUP BY symbol
"""
_SPLITS = """
SELECT symbol, ex_date, ratio_to, ratio_from
FROM splits
WHERE ex_date > %s
ORDER BY symbol, ex_date
"""
_BARS = """
SELECT time, open, volume
FROM minute_ohlcv
WHERE symbol = %s AND time >= %s AND time < %s
ORDER BY time
"""

Conn = psycopg.Connection[Any]


@dataclass(frozen=True)
class Credentials:
    key: str
    secret: str


def _span(conn: Conn, session: date) -> tuple[datetime, datetime]:
    """The session's span by D1, as ``[start, end)``."""
    if session < OVERNIGHT_FIRST_SESSION:
        start = datetime.combine(session, time(0), tzinfo=ET)
        end = datetime.combine(session + timedelta(days=1), time(0), tzinfo=ET)
        return start.astimezone(UTC), end.astimezone(UTC)
    rows = conn.execute(_BOUNDS, (CALENDAR, session)).fetchall()
    if len(rows) != 2 or rows[0][0] != session or None in (rows[0][1], rows[1][1]):
        raise RuntimeError(f"{session}: no usable {CALENDAR} session bounds")
    return rows[1][1], rows[0][1]


def _daily_volumes(conn: Conn, session: date) -> dict[str, int]:
    midnight = datetime.combine(session, time(0), tzinfo=UTC)
    rows = conn.execute(_DAILY, (midnight, EodhdType.INDEX)).fetchall()
    if not rows:
        raise RuntimeError(f"{session}: no daily bars")
    return {symbol: volume for symbol, volume in rows}


def _minute_sums(conn: Conn, session: date) -> dict[str, int]:
    rows = conn.execute(_MINUTE_SUMS, _span(conn, session)).fetchall()
    if not rows:
        raise RuntimeError(f"{session}: no minute bars")
    return {symbol: volume for symbol, volume in rows}


def _splits_after(conn: Conn, session: date) -> dict[str, list[Split]]:
    found: dict[str, list[Split]] = defaultdict(list)
    for symbol, ex_date, ratio_to, ratio_from in conn.execute(_SPLITS, (session,)):
        found[symbol].append(Split(symbol, ex_date, ratio_to, ratio_from))
    return found


def _split_cell(splits: Iterable[Split]) -> str:
    return ";".join(
        f"{s.ex_date.isoformat()}:{s.ratio_to}/{s.ratio_from}" for s in splits
    )


def _write_csv(
    name: str, columns: Sequence[str], rows: Sequence[Sequence[object]]
) -> None:
    if not rows:
        raise RuntimeError(f"{name}: no rows")
    with (OUT / name).open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)
    print(f"{name}: {len(rows)} rows")


def _cut_faulty_market(conn: Conn, session: date) -> None:
    sums = _minute_sums(conn, session)
    splits = _splits_after(conn, session)
    rows: list[tuple[object, ...]] = []
    for symbol, volume in _daily_volumes(conn, session).items():
        own = splits.get(symbol, [])
        as_traded = Decimal(volume) * compute_k_factor(symbol, session, own, [], {})
        if as_traded >= LIQUID_MIN_SHARES:
            rows.append((symbol, sums.get(symbol, ""), volume, _split_cell(own)))
    _write_csv(f"market_{session}.csv", MARKET_COLUMNS, rows)


def _final_volume(eodhd_dir: Path, symbol: str, session: date) -> int | None:
    """EODHD's final volume for the date; ``None`` when its file has no such date.

    A missing or unreadable file raises: every symbol of this fixture has one.
    """
    with gzip.open(eodhd_dir / f"{symbol}.json.gz", "rt") as handle:
        bars = json.load(handle)
    wanted = session.isoformat()
    return next((bar["volume"] for bar in bars if bar["date"] == wanted), None)


def _cut_revisions_market(conn: Conn, session: date, eodhd_dir: Path) -> None:
    """First-stored volume as daily, final volume as the minute sum.

    Both are daily volumes on the same share basis, so neither is converted and
    ``splits`` stays empty.
    """
    sums = _minute_sums(conn, session)
    rows: list[tuple[object, ...]] = []
    for symbol, volume in _daily_volumes(conn, session).items():
        if volume < LIQUID_MIN_SHARES:
            continue
        final = _final_volume(eodhd_dir, symbol, session)
        shown = "" if symbol not in sums or final is None else final
        rows.append((symbol, shown, volume, ""))
    _write_csv(f"market_{session}.csv", MARKET_COLUMNS, rows)


def _cut_bars(conn: Conn, symbol: str, session: date) -> None:
    start, end = _span(conn, session)
    rows = [
        (when.astimezone(UTC).isoformat(), first, volume)
        for when, first, volume in conn.execute(_BARS, (symbol, start, end))
    ]
    _write_csv(f"bars_{symbol}_{session}.csv", BARS_COLUMNS, rows)


def _fetch_alpaca_pages(
    credentials: Credentials, start: datetime, end: datetime
) -> list[bytes]:
    headers = {
        "APCA-API-KEY-ID": credentials.key,
        "APCA-API-SECRET-KEY": credentials.secret,
    }
    params: dict[str, str | int] = {
        "start": start.astimezone(UTC).isoformat(),
        "end": end.astimezone(UTC).isoformat(),
        "feed": "sip",
        "limit": ALPACA_PAGE_LIMIT,
    }
    url = ALPACA_URL.format(symbol=ALPACA_SYMBOL)
    pages: list[bytes] = []
    with httpx.Client(headers=headers, timeout=ALPACA_TIMEOUT_SECONDS) as client:
        while True:
            response = client.get(url, params=params)
            response.raise_for_status()
            body = response.json()
            if not body["trades"]:
                raise RuntimeError(f"{ALPACA_SYMBOL}: page {len(pages) + 1} is empty")
            pages.append(response.content)
            token = body["next_page_token"]
            if token is None:
                return pages
            params["page_token"] = token


def _cut_alpaca(conn: Conn, credentials: Credentials) -> None:
    pages = _fetch_alpaca_pages(credentials, *_span(conn, ALPACA_SESSION))
    stem = f"alpaca_{ALPACA_SYMBOL}_{ALPACA_SESSION}_page"
    # Fewer pages than last time must not leave an old one behind.
    for old in OUT.glob(f"{stem}*.json"):
        old.unlink()
    for number, content in enumerate(pages, start=1):
        (OUT / f"{stem}{number}.json").write_bytes(content)
    print(f"{stem}N.json: {len(pages)} pages")


def _get_many(
    client: httpx.Client,
    symbols: Sequence[str],
    start: datetime,
    end: datetime,
    *,
    limit: int,
    page_token: str | None = None,
) -> httpx.Response:
    params: dict[str, str | int] = {
        "symbols": ",".join(symbols),
        "start": start.isoformat(),
        "end": end.isoformat(),
        "feed": "sip",
        "limit": limit,
    }
    if page_token is not None:
        params["page_token"] = page_token
    return client.get(MANY_URL, params=params)


def _write_many(name: str, content: bytes) -> None:
    (MANY_OUT / name).write_bytes(content)
    print(f"{name}: {len(content)} bytes")


def _cut_many_symbols(credentials: Credentials) -> None:
    """Answers of the many-symbol endpoint, as sent (slice 180)."""
    MANY_OUT.mkdir(parents=True, exist_ok=True)
    for old in MANY_OUT.glob("*.json"):
        old.unlink()
    headers = {
        "APCA-API-KEY-ID": credentials.key,
        "APCA-API-SECRET-KEY": credentials.secret,
    }
    with httpx.Client(headers=headers, timeout=ALPACA_TIMEOUT_SECONDS) as client:
        token: str | None = None
        for number in itertools.count(1):
            page = _get_many(
                client,
                MANY_SYMBOLS,
                MANY_START,
                MANY_END,
                limit=ALPACA_PAGE_LIMIT,
                page_token=token,
            )
            page.raise_for_status()
            _write_many(f"batch_page{number}.json", page.content)
            token = page.json()["next_page_token"]
            if token is None:
                break
        limits = {
            name: value
            for name, value in page.headers.items()
            if name.startswith(RATE_LIMIT_PREFIX)
        }
        _write_many("rate_limit_headers.json", json.dumps(limits, indent=2).encode())
        for name, (symbol, minute) in MANY_MINUTES.items():
            last = minute + timedelta(minutes=1) - timedelta(microseconds=1)
            answer = _get_many(client, [symbol], minute, last, limit=10_000)
            answer.raise_for_status()
            _write_many(f"minute_{name}.json", answer.content)
        symbol, first, last = MISSING_AUCTION
        answer = _get_many(client, [symbol], first, last, limit=10_000)
        answer.raise_for_status()
        _write_many("missing_closing_auction.json", answer.content)
        refused = _get_many(client, MALFORMED_SYMBOLS, MANY_START, MANY_END, limit=1)
        if refused.status_code != httpx.codes.BAD_REQUEST:
            raise RuntimeError(f"expected HTTP 400, got {refused.status_code}")
        _write_many("malformed_ticker.json", refused.content)


def _checked_credentials() -> Credentials:
    """Alpaca's credentials, or exit naming what is missing."""
    settings = Settings()
    if not settings.alpaca_api_key or not settings.alpaca_api_secret:
        raise SystemExit("MT_ALPACA_API_KEY and MT_ALPACA_API_SECRET must be set")
    return Credentials(settings.alpaca_api_key, settings.alpaca_api_secret)


def _checked_inputs(eodhd_dir: Path) -> Credentials:
    """Everything the full run needs, or exit naming what is missing."""
    if not eodhd_dir.is_dir():
        raise SystemExit(f"--eodhd-dir {eodhd_dir} is not a directory")
    return _checked_credentials()


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("--db-url", help="database to read, read-only")
    parser.add_argument(
        "--eodhd-dir",
        type=Path,
        help="directory of EODHD daily bars, one <symbol>.json.gz each",
    )
    parser.add_argument(
        "--many-symbols",
        action="store_true",
        help="cut only the many-symbol answers; needs no database",
    )
    args = parser.parse_args()
    if args.many_symbols:
        _cut_many_symbols(_checked_credentials())
        return
    if args.db_url is None or args.eodhd_dir is None:
        parser.error("--db-url and --eodhd-dir are required without --many-symbols")
    credentials = _checked_inputs(args.eodhd_dir)
    with psycopg.connect(args.db_url) as conn:
        conn.read_only = True
        conn.execute("SET TIME ZONE 'UTC'")
        OUT.mkdir(parents=True, exist_ok=True)
        for session in FAULTY_SESSIONS:
            _cut_faulty_market(conn, session)
        _cut_revisions_market(conn, REVISIONS_SESSION, args.eodhd_dir)
        for symbol in BARS_SYMBOLS:
            for session in BARS_SESSIONS:
                _cut_bars(conn, symbol, session)
        _cut_alpaca(conn, credentials)


if __name__ == "__main__":
    main()
