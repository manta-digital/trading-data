"""The report of missing daily bars on a throwaway database (slice 195 D12)."""

from __future__ import annotations

import csv
from collections.abc import Callable, Iterator
from datetime import date
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pandas as pd
import psycopg
import pytest
from alpaca_minutes_support import add_instrument, emptied_database
from cutover_195_support import Host, Killed, common, patch_host
from holes_195_support import LAST, FakeAlpaca, add_stock, company, sessions, store
from script_loader import load_script

from manta_trading.data.acquisition.daemon.session_work import mark_answered
from manta_trading.data.universe.eodhd_classification import EodhdType

check: Any = load_script("check_195_daily_holes")

type Run = Callable[..., int]


@pytest.fixture
def conn(session_migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    for one in emptied_database(session_migrated_db):
        mark_answered(one, [LAST])
        yield one


@pytest.fixture
def host(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    session_migrated_db: str,
    conn: psycopg.Connection[Any],
) -> Host:
    host = patch_host(tmp_path, monkeypatch)
    settings = MagicMock(timescale_db_url=session_migrated_db)
    monkeypatch.setattr(common, "Settings", lambda: settings)
    monkeypatch.setattr(check, "ALPACA_SYMBOLS_PER_REQUEST", 2)
    monkeypatch.setattr(common, "read_history_weeks", lambda _conn: [])
    return host


@pytest.fixture
def report(host: Host, monkeypatch: pytest.MonkeyPatch) -> Run:
    def run(alpaca: FakeAlpaca) -> int:
        monkeypatch.setattr(common, "alpaca_client", lambda: alpaca)
        return int(check.main([]))

    return run


def result(host: Host) -> list[dict[str, str]]:
    (path,) = host.backups.glob("*.csv")
    with path.open(newline="") as file:
        return list(csv.DictReader(file))


def holes(host: Host) -> list[tuple[str, date, str]]:
    return [
        (line["symbol"], date.fromisoformat(line["day"]), line["same_company"])
        for line in result(host)
    ]


def test_a_hole_is_a_session_only_alpaca_has(
    conn: psycopg.Connection[Any], host: Host, report: Run
) -> None:
    days = sessions(conn)
    bars = company(days, 1)
    hole, neither = days[30], days[40]
    add_stock(conn, "AAA", bars, without=[hole, neither])
    assert report(FakeAlpaca({"AAA": bars.drop([neither])})) == 0
    (line,) = result(host)
    assert list(line) == list(check.HEADER)
    assert (line["symbol"], line["day"]) == ("AAA", str(hole))
    assert line["same_company"] == "yes"
    for name in ("open", "high", "low", "close", "volume"):
        assert float(line[name]) == bars.loc[hole, name]


def test_days_before_the_first_and_after_the_last_bar(
    conn: psycopg.Connection[Any], host: Host, report: Run
) -> None:
    """One side is enough there. After its last day a ticker may be another's."""
    days = sessions(conn)
    bars = company(days, 1)
    add_stock(conn, "AAA", bars.iloc[1:-1])
    add_stock(conn, "GONE", bars.iloc[:30], delisted=days[29])
    add_stock(conn, "UNDATED", bars.iloc[:30], delisted=days[29])
    conn.execute("UPDATE instruments SET delisted_date = NULL WHERE symbol = 'UNDATED'")
    assert report(FakeAlpaca(dict.fromkeys(("AAA", "GONE", "UNDATED"), bars))) == 0
    assert holes(host) == [("AAA", days[0], "yes"), ("AAA", days[-1], "yes")]


def test_the_days_of_a_tickers_former_holder_are_not_ours(
    conn: psycopg.Connection[Any], host: Host, report: Run
) -> None:
    """Nor the ones after it, before our first bar: who had the ticker then (#123)?"""
    days = sessions(conn)
    bars = company(days, 1)
    add_stock(conn, "AAA", bars.iloc[35:], without=[days[50]])
    add_stock(conn, "AAA_old", delisted=days[29])
    assert report(FakeAlpaca({"AAA": bars})) == 0
    assert holes(host) == [
        *(("AAA", day, "no") for day in days[30:35]),
        ("AAA", days[50], "yes"),
    ]


def test_the_years_before_our_calendar(
    conn: psycopg.Connection[Any], host: Host, report: Run
) -> None:
    """The calendar begins in 2020. In it, a day without a session is no hole."""
    days = list(pd.bdate_range("2016-01-04", periods=60).date)
    thanksgiving = date(2026, 11, 26)
    add_stock(conn, "AAA", company(days, 1), without=[days[30]])
    recent = company([*sessions(conn), thanksgiving], 2).sort_index()
    add_stock(conn, "BBB", recent, without=[thanksgiving])
    assert report(FakeAlpaca({"AAA": company(days, 1), "BBB": recent})) == 0
    assert holes(host) == [("AAA", days[30], "yes")]


def test_another_company_s_ticker(
    conn: psycopg.Connection[Any], host: Host, report: Run
) -> None:
    """``WAS`` was another company's before the hole, ``NOW`` is one's after it."""
    days = sessions(conn)
    theirs, traded = company(days, 1), company(days, 2)
    add_stock(conn, "WAS", theirs.iloc[:30])
    store(conn, "WAS", traded.iloc[31:].drop([days[50]]))
    add_stock(conn, "NOW", traded.iloc[:30], without=[days[10]])
    store(conn, "NOW", theirs.iloc[31:])
    add_stock(conn, "EMPTY")
    bars = {"WAS": traded, "NOW": traded, "EMPTY": traded.iloc[-1:]}
    assert report(FakeAlpaca(bars)) == 0
    assert holes(host) == [
        ("EMPTY", days[-1], "no"),
        ("NOW", days[10], "yes"),
        ("NOW", days[30], "no"),
        ("WAS", days[30], "no"),
        ("WAS", days[50], "yes"),
    ]


def test_what_alpaca_cannot_name_is_left_out_and_counted(
    conn: psycopg.Connection[Any],
    host: Host,
    report: Run,
    capsys: pytest.CaptureFixture[str],
) -> None:
    for symbol in ("X_old", "AN3PK", "BA-PA", "BA-P-A"):
        add_stock(conn, symbol, company(sessions(conn), 1))
    add_stock(conn, "LONGGONE", delisted=date(2015, 1, 2))
    add_instrument(conn, "GSPC.INDX", kind=EodhdType.INDEX)
    alpaca = FakeAlpaca({})
    assert report(alpaca) == 0
    # These two have one spelling, and an answer has room for one of them.
    assert alpaca.asked == [("BA-P-A",), ("BA-PA",)]
    assert result(host) == []
    said = capsys.readouterr().out
    assert "1 former holders of a ticker, 1 without a spelling at Alpaca" in said


# --- a refusal and a kill -----------------------------------------------------


@pytest.fixture
def three_batches(conn: psycopg.Connection[Any]) -> FakeAlpaca:
    days = sessions(conn)
    frames = {f"S{letter}": company(days, ord(letter)) for letter in "ABCDE"}
    for number, (symbol, bars) in enumerate(frames.items()):
        add_stock(conn, symbol, bars, without=days[20 + number : 22 + number])
    return FakeAlpaca(frames)


@pytest.fixture
def whole(host: Host, report: Run, three_batches: FakeAlpaca) -> bytes:
    """The file of one undisturbed run, which is then taken away."""
    assert report(three_batches) == 0
    (path,) = host.backups.glob("*.csv")
    content = path.read_bytes()
    assert content.count(b"\n") == 11
    path.rename(host.notes / path.name)
    for file in path.with_suffix("").iterdir():
        file.unlink()
    path.with_suffix("").rmdir()
    three_batches.asked.clear()
    return content


def test_a_refusal_stops_it_and_the_next_run_goes_on(
    host: Host,
    report: Run,
    three_batches: FakeAlpaca,
    whole: bytes,
    capsys: pytest.CaptureFixture[str],
) -> None:
    three_batches.refused = {"SC"}
    assert report(three_batches) == 1
    assert "Alpaca answered 403" in capsys.readouterr().out
    assert list(host.backups.glob("*.csv")) == []
    three_batches.refused = set()
    three_batches.asked.clear()
    assert report(three_batches) == 0
    assert three_batches.asked == [("SC", "SD"), ("SE",)]
    (path,) = host.backups.glob("*.csv")
    assert path.read_bytes() == whole


@pytest.mark.parametrize("lines_written", [None, 1])
def test_a_kill_leaves_the_same_file(
    conn: psycopg.Connection[Any],
    host: Host,
    report: Run,
    three_batches: FakeAlpaca,
    whole: bytes,
    monkeypatch: pytest.MonkeyPatch,
    lines_written: int | None,
) -> None:
    """Killed before the second batch, or while its file is being written."""
    find = check.find_holes

    def find_and_die(*args: Any) -> Iterator[Any]:
        for number, line in enumerate(find(*args)):
            if len(three_batches.asked) == 2 and number == (lines_written or 0):
                raise Killed
            yield line

    with monkeypatch.context() as patch:
        patch.setattr(check, "find_holes", find_and_die)
        with pytest.raises(Killed):
            report(three_batches)
    assert list(host.backups.glob("*.csv")) == []
    # A stock that is added in between belongs to the next report.
    add_instrument(conn, "SAA")
    assert report(three_batches) == 0
    (path,) = host.backups.glob("*.csv")
    assert path.read_bytes() == whole
    assert report(three_batches) == 0
    assert len(list(host.backups.glob("*.csv"))) == 2


def test_it_refuses_while_minute_history_is_loading(
    host: Host, report: Run, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(common, "read_history_weeks", lambda _conn: ["a week"])
    alpaca = FakeAlpaca({})
    assert report(alpaca) == 1
    assert (alpaca.asked, list(host.backups.glob("*"))) == ([], [])
