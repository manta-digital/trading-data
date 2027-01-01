"""Cboe's index files: what they hold, how far they reach, how they are fetched."""

from __future__ import annotations

import asyncio
from datetime import date
from decimal import Decimal

import httpx
import pytest
from index_support import NO_PAUSE, cboe_file, web

from manta_trading.api.polygon import DailyBar
from manta_trading.data.acquisition.index_bars.answers import (
    AnswerState,
    IndexAnswer,
    IndexSourceError,
)
from manta_trading.data.acquisition.index_bars.cboe import (
    read_cboe_files,
    read_cboe_index,
)
from manta_trading.data.acquisition.index_bars.sources import (
    IndexSource,
    index_sources,
)
from manta_trading.providers.types import ProviderType

LAST = date(2026, 12, 30)
"""The last day of the saved files."""
SESSIONS = [date(2026, 12, day) for day in (24, 28, 29, 30, 31)]
VIX = index_sources()["VIX.INDX"]


def _read(symbol: str) -> IndexAnswer:
    source = index_sources()[symbol]
    return read_cboe_index(cboe_file(source.code), source)


def _fetch(
    answers: dict[str, str | httpx.Response | Exception],
    *codes: str,
    asked: list[str] | None = None,
) -> dict[str, str | IndexSourceError]:
    transport = httpx.MockTransport(web(answers, asked))
    return asyncio.run(read_cboe_files(codes, policy=NO_PAUSE, transport=transport))


def test_four_prices_are_read_without_volume() -> None:
    answer = _read("VIX.INDX")
    assert not answer.close_only
    assert len(answer.bars) == 30
    assert answer.bars[LAST] == DailyBar(
        open=Decimal("15.78"),
        high=Decimal("17.51"),
        low=Decimal("15.34"),
        close=Decimal("16.82"),
        volume=Decimal(0),
    )


@pytest.mark.parametrize(
    ("symbol", "close"),
    [
        ("GSPC.INDX", "7323.63"),
        ("DJX.INDX", "501.98"),
        ("DJI.INDX", "50198"),
        ("TNX.INDX", "50.66"),
        ("^TNX", "5.066"),
    ],
)
def test_a_file_with_only_a_close_gives_all_four_prices(
    symbol: str, close: str
) -> None:
    answer = _read(symbol)
    value = Decimal(close)
    assert answer.close_only
    assert answer.bars[date(2026, 11, 18)] == DailyBar(
        value, value, value, value, Decimal(0)
    )


@pytest.mark.parametrize(
    ("sessions", "stored_until", "state"),
    [
        (SESSIONS[:-1], LAST, AnswerState.CURRENT),
        (SESSIONS, LAST, AnswerState.BEHIND),
        # Our newest bar is EODHD's of the session after.
        (SESSIONS, SESSIONS[-1], AnswerState.BEHIND),
        ([*SESSIONS, date(2027, 1, 4)], LAST, AnswerState.BEHIND),
        ([*SESSIONS, date(2027, 1, 4)], date(2027, 1, 4), AnswerState.BROKEN),
        (SESSIONS, None, AnswerState.BEHIND),
    ],
)
def test_the_answer_says_how_far_it_reaches(
    sessions: list[date], stored_until: date | None, state: AnswerState
) -> None:
    assert _read("VIX.INDX").state(sessions, stored_until) is state


def test_columns_are_found_by_name() -> None:
    text = (
        "close, Low ,date,OPEN,high,volume\n16.82,15.34,12/30/2026,15.78,17.51,1234\n\n"
    )
    bars = read_cboe_index(text, VIX).bars
    assert bars == {LAST: _read("VIX.INDX").bars[LAST]}


def test_a_line_without_a_price_has_no_value() -> None:
    text = "DATE,OPEN,HIGH,LOW,CLOSE\r\n12/30/2026,15.78,17.51,15.34,\r\n"
    assert read_cboe_index(text, VIX).bars == {}


@pytest.mark.parametrize(
    "text",
    [
        "<!DOCTYPE html>\n<html><body>Sorry, date not found</body></html>",
        "",
        "DATE,OPEN,CLOSE\n12/30/2026,15.78,16.82\n",
        "DATE,SPX\n12/30/2026,6000\n",
        "DATE,OPEN,HIGH,LOW,CLOSE\n2026-12-30,15.78,17.51,15.34,16.82\n",
        "DATE,OPEN,HIGH,LOW,CLOSE\n12/30/2026,15.78,17.51,15.34,n/a\n",
        "DATE,OPEN,HIGH,LOW,CLOSE\n12/30/2026,15.78\n",
    ],
)
def test_a_file_that_is_not_what_we_expect_is_an_error(text: str) -> None:
    with pytest.raises(IndexSourceError):
        read_cboe_index(text, VIX)


def test_a_redirect_is_followed() -> None:
    there = "https://cdn-api.example/VIX.csv"
    asked: list[str] = []
    files = _fetch(
        {
            "cdn-api.example": cboe_file("VIX"),
            "VIX_History": httpx.Response(301, headers={"Location": there}),
        },
        "VIX",
        asked=asked,
    )
    assert files == {"VIX": cboe_file("VIX")}
    assert len(asked) == 2


def test_a_file_that_cannot_be_had_stops_only_itself() -> None:
    asked: list[str] = []
    files = _fetch(
        {
            "VIX_": cboe_file("VIX"),
            "SPX_": httpx.Response(403),
            "TNX_": httpx.ConnectError("refused"),
            "DJX_": httpx.Response(404),
        },
        *("SPX", "TNX", "DJX", "VIX"),
        asked=asked,
    )
    assert files["VIX"] == cboe_file("VIX")
    assert "403" in str(files["SPX"])
    assert "no answer" in str(files["TNX"])
    assert "404" in str(files["DJX"])
    tries = {code: sum(code in url for url in asked) for code in files}
    assert tries == {"SPX": 3, "TNX": 3, "DJX": 1, "VIX": 1}


def test_every_index_of_cboe_has_one_file_and_two_share_one() -> None:
    codes = [one.code for one in index_sources().of(ProviderType.CBOE)]
    assert len(codes) - len(set(codes)) == 2


def test_the_scale_of_every_price_is_applied() -> None:
    source = IndexSource("X.INDX", ProviderType.CBOE, "VIX", scale=Decimal(100))
    bar = read_cboe_index(cboe_file("VIX"), source).bars[LAST]
    assert (bar.open, bar.high, bar.low, bar.close) == (1578, 1751, 1534, 1682)
