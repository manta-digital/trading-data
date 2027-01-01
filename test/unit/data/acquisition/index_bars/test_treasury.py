"""The Treasury's yields: which files are read and what a missing value means."""

from __future__ import annotations

import asyncio
from collections.abc import Mapping
from datetime import date
from decimal import Decimal

import httpx
import pytest
from index_support import NO_PAUSE, web, yields_file

from manta_trading.data.acquisition.index_bars.answers import (
    IndexAnswer,
    IndexSourceError,
)
from manta_trading.data.acquisition.index_bars.sources import index_sources
from manta_trading.data.acquisition.index_bars.treasury import read_treasury_yields
from manta_trading.providers.types import ProviderType

SOURCES = index_sources().of(ProviderType.TREASURY)
FILES: dict[str, str | httpx.Response | Exception] = {
    "csv/2025/": yields_file(2025),
    "csv/2026/": yields_file(2026),
}
FIRST_DAYS = [date(2025, 12, 30), date(2025, 12, 31), date(2026, 1, 2)]


def _read(
    answers: Mapping[str, str | httpx.Response | Exception],
    *sessions: date,
    asked: list[str] | None = None,
) -> dict[str, IndexAnswer]:
    transport = httpx.MockTransport(web(answers, asked))
    return asyncio.run(
        read_treasury_yields(SOURCES, sessions, policy=NO_PAUSE, transport=transport)
    )


def _closes(answer: IndexAnswer, *days: date) -> list[Decimal]:
    return [answer.bars[day].close for day in days]


def test_nine_yields_are_read_from_the_years_file() -> None:
    asked: list[str] = []
    yields = _read(FILES, date(2026, 11, 13), asked=asked)
    assert len(yields) == 9
    assert len(asked) == 1
    ten_years = yields["US10Y.INDX"]
    assert ten_years.close_only
    bar = ten_years.bars[date(2026, 11, 13)]
    assert bar.open == bar.high == bar.low == bar.close == Decimal("5.15")
    assert bar.volume == 0
    assert _closes(yields["US3M.INDX"], date(2026, 11, 13)) == [Decimal("4.32")]
    assert _closes(yields["US30Y.INDX"], date(2026, 11, 13)) == [Decimal("5.47")]


def test_the_first_session_of_a_year_also_reads_the_year_before() -> None:
    asked: list[str] = []
    yields = _read(FILES, *FIRST_DAYS, asked=asked)
    assert len(asked) == 2
    assert set(FIRST_DAYS) <= set(yields["US10Y.INDX"].bars)
    assert _closes(yields["US10Y.INDX"], *FIRST_DAYS[:2]) == [
        Decimal("4.14"),
        Decimal("4.18"),
    ]


def test_a_new_year_may_have_no_file_yet() -> None:
    answers = {**FILES, "csv/2026/": httpx.Response(404)}
    yields = _read(answers, *FIRST_DAYS)
    assert max(yields["US10Y.INDX"].bars) == date(2025, 12, 31)
    with pytest.raises(IndexSourceError, match="404"):
        _read(answers, date(2026, 1, 2))


def test_a_bond_holiday_gives_no_value_and_no_error() -> None:
    veterans_day = date(2026, 11, 11)
    yields = _read(FILES, date(2026, 11, 10), veterans_day, date(2026, 11, 12))
    for answer in yields.values():
        assert veterans_day not in answer.bars
        assert date(2026, 11, 12) in answer.bars


def test_an_empty_field_gives_no_value() -> None:
    changed = yields_file(2026).replace("5.15,5.52,5.47", ",5.52,5.47", 1)
    yields = _read({"csv/": changed}, date(2026, 11, 13))
    assert date(2026, 11, 13) not in yields["US10Y.INDX"].bars
    assert date(2026, 11, 13) in yields["US30Y.INDX"].bars


def test_a_missing_column_is_an_error() -> None:
    changed = yields_file(2026).replace('"10 Yr"', '"Ten Years"')
    with pytest.raises(IndexSourceError, match="no column 10 Yr"):
        _read({"csv/": changed}, date(2026, 11, 13))


@pytest.mark.parametrize("refusal", [httpx.Response(503), httpx.ReadTimeout("late")])
def test_three_refusals_are_an_error(refusal: httpx.Response | Exception) -> None:
    asked: list[str] = []
    with pytest.raises(IndexSourceError, match="treasury"):
        _read({"csv/": refusal}, date(2026, 11, 13), asked=asked)
    assert len(asked) == 3


def test_a_page_instead_of_the_file_is_an_error() -> None:
    with pytest.raises(IndexSourceError, match="no date column"):
        _read({"csv/": "<!doctype html><html></html>"}, date(2026, 11, 13))
