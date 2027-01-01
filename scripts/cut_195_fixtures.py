"""Cut real answers of the daily data sources as test fixtures (slice 195).

One subcommand for each source's files. Every file is the body of an answer as the
source sent it, shortened by leaving whole records out; no value is written anew.
No key and no request header is stored. What each file is for is in the README
beside it.

Manual, developer-run. Usage::

    uv run python scripts/cut_195_fixtures.py polygon-sessions
    uv run python scripts/cut_195_fixtures.py polygon-answers   # asks Polygon twice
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

GROUPED: Final = "https://api.polygon.io/v2/aggs/grouped/locale/us/market/stocks/"
EMPTY_DAY: Final = "2026-12-25"
"""A holiday: Polygon answers 200 without results."""
REFUSED_DAY: Final = "2021-06-01"
"""Older than Polygon serves this key: it answers 403. The key reaches further back
than the two years of the free plan (2024-06-03 was served on 2026-12-31)."""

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


CUTS: Final[dict[str, Callable[[], None]]] = {
    "polygon-sessions": cut_polygon_sessions,
    "polygon-answers": cut_polygon_answers,
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("what", choices=sorted(CUTS))
    CUTS[parser.parse_args().what]()


if __name__ == "__main__":
    main()
