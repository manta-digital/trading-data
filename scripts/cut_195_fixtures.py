"""Cut real answers of the daily data sources as test fixtures (slice 195).

One subcommand for each source's files. Every file is the body of an answer as the
source sent it, shortened by leaving whole records out; no value is written anew.
No key and no request header is stored. What each file is for is in the README
beside it.

Manual, developer-run. Usage::

    uv run python scripts/cut_195_fixtures.py polygon-sessions
    uv run python scripts/cut_195_fixtures.py polygon-answers   # asks Polygon twice
    uv run python scripts/cut_195_fixtures.py indexes           # asks Polygon 4 times
    uv run python scripts/cut_195_fixtures.py cboe
    uv run python scripts/cut_195_fixtures.py treasury
"""

from __future__ import annotations

import argparse
import gzip
import re
import time
from collections.abc import Callable, Collection
from pathlib import Path
from typing import Final

import httpx

from manta_trading.config import Settings

FIXTURES: Final = Path(__file__).resolve().parents[1] / "test" / "fixtures"
POLYGON: Final = FIXTURES / "polygon"
SNAPSHOT: Final = Path("/data/polygon-daily-snapshot")

SESSIONS: Final = ("2026-12-17", "2026-12-18")
"""Two consecutive sessions, a Thursday and a Friday."""

TICKERS: Final = frozenset(
    # Stocks, and two funds that trade in every session.
    "A AAA AAPL MSFT NVDA GOOGL AMZN META TSLA JPM KO GE F T C SPY QQQ "
    # The eleven sector funds.
    "XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY "
    # Share classes and preferred shares, which we spell differently.
    "BRK.A BRK.B ABRpD ACRpC "
    # Below a dollar.
    "AACG ABAT ABOS ACXP "
    # In only one of the two sessions.
    "AHG ALUB BACC BCTXZ".split()
)

INDEX_CODES: Final = frozenset(
    f"I:{code}"
    for code in "COMP NDX NDXT NDXE NBI SOX XAU OSX HGX BKX UTY TRAN QNET QMI "
    "SDEX TDEX VOLI XNDX NCI NQEM NQROBO".split()
)
"""The Nasdaq composite, which we call ``IXIC``, well-known indexes under our own
code, and the three whose closes differ from EODHD's."""

CURRENCY_PAIRS: Final = frozenset(
    # The six rates of the dollar index, and two of them the other way round.
    "C:EURUSD C:USDJPY C:GBPUSD C:USDCAD C:USDSEK C:USDCHF C:USDEUR C:USDGBP".split()
)

AGGREGATES: Final = "https://api.polygon.io/v2/aggs/grouped/locale/"
GROUPED: Final = AGGREGATES + "us/market/stocks/"
EMPTY_DAY: Final = "2026-12-25"
"""A holiday: Polygon answers 200 without results."""
REFUSED_DAY: Final = "2021-06-01"
"""Older than Polygon serves this key: it answers 403. The key reaches further back
than the two years of the free plan (2024-06-03 was served on 2026-12-31)."""

CBOE: Final = FIXTURES / "cboe"
CBOE_FILE: Final = (
    "https://cdn.cboe.com/api/global/us_indices/daily_prices/{code}_History.csv"
)
CBOE_CODES: Final = ("VIX", "SPX", "DJX", "TNX")
CBOE_LINES: Final = 30

TREASURY: Final = FIXTURES / "treasury"
TREASURY_FILE: Final = (
    "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
    "daily-treasury-rates.csv/{year}/all?type=daily_treasury_yield_curve"
)
TREASURY_DAYS: Final = (
    # Around Columbus Day (10-12) and Veterans Day (11-11), when only stocks trade.
    ("2026-10-01", "2026-11-13", 2026),
    ("2025-12-24", "2025-12-31", 2025),
    ("2026-01-02", "2026-01-02", 2026),
)

_RECORD: Final = re.compile(r"\{[^{}]*\}")
_POLYGON_PAUSE: Final = 12.5


def keep_records(body: str, field: str, wanted: Collection[str]) -> str:
    """``body`` without the flat records whose ``field`` is not in ``wanted``."""
    name = re.compile(rf'"{field}"\s*:\s*"([^"]*)"')
    records = list(_RECORD.finditer(body, body.index("[")))
    kept = [
        record.group()
        for record in records
        if (found := name.search(record.group())) and found[1] in wanted
    ]
    return body[: records[0].start()] + ",\n".join(kept) + body[records[-1].end() :]


def write(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body.rstrip("\n") + "\n", encoding="utf-8")
    print(f"{path.relative_to(FIXTURES)}: {len(body)} characters")


def polygon_get(url: str, params: dict[str, str]) -> httpx.Response:
    key = Settings().polygon_api_key
    if not key:
        raise SystemExit("MT_POLYGON_API_KEY is not set")
    headers = {"Authorization": f"Bearer {key}"}
    answer = httpx.get(url, params=params, headers=headers, timeout=60)
    time.sleep(_POLYGON_PAUSE)
    return answer


def cut_polygon_sessions() -> None:
    for session in SESSIONS:
        with gzip.open(SNAPSHOT / f"{session}.json.gz", "rt", encoding="utf-8") as file:
            body = file.read()
        write(POLYGON / f"stocks_{session}.json", keep_records(body, "T", TICKERS))


def cut_polygon_answers() -> None:
    for name, day, status in (
        ("stocks_no_session", EMPTY_DAY, httpx.codes.OK),
        ("stocks_refused", REFUSED_DAY, httpx.codes.FORBIDDEN),
    ):
        answer = polygon_get(GROUPED + day, {"adjusted": "false"})
        if answer.status_code != status:
            raise SystemExit(f"{day}: expected {status}, got {answer.status_code}")
        write(POLYGON / f"{name}.json", answer.text)


def cut_indexes() -> None:
    for session in SESSIONS:
        for name, market, wanted in (
            ("indexes", "us/market/indices/", INDEX_CODES),
            ("currencies", "global/market/fx/", CURRENCY_PAIRS),
        ):
            answer = polygon_get(AGGREGATES + market + session, {"adjusted": "false"})
            answer.raise_for_status()
            body = keep_records(answer.text, "T", wanted)
            write(POLYGON / f"{name}_{session}.json", body)


def _download(url: str) -> str:
    answer = httpx.get(url, follow_redirects=True, timeout=60)
    answer.raise_for_status()
    return answer.text


def cut_cboe() -> None:
    for code in CBOE_CODES:
        header, *lines = _download(CBOE_FILE.format(code=code)).splitlines()
        kept = "\n".join([header, *lines[-CBOE_LINES:]])
        write(CBOE / f"{code}_History.csv", kept)


def cut_treasury() -> None:
    lines: dict[int, list[str]] = {}
    for first, last, year in TREASURY_DAYS:
        header, *days = _download(TREASURY_FILE.format(year=year)).splitlines()
        kept = lines.setdefault(year, [header])
        kept += [line for line in days if first <= _iso(line) <= last]
    for year, one in lines.items():
        write(TREASURY / f"yields_{year}.csv", "\n".join(one))


def _iso(line: str) -> str:
    """``12/31/2025,3.74,…`` as ``2025-12-31``."""
    month, day, year = line.split(",")[0].split("/")
    return f"{year}-{month}-{day}"


CUTS: Final[dict[str, Callable[[], None]]] = {
    "polygon-sessions": cut_polygon_sessions,
    "polygon-answers": cut_polygon_answers,
    "indexes": cut_indexes,
    "cboe": cut_cboe,
    "treasury": cut_treasury,
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("what", choices=sorted(CUTS))
    CUTS[parser.parse_args().what]()


if __name__ == "__main__":
    main()
