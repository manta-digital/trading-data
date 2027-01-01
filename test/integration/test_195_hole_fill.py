"""Filling reported holes on a throwaway database (slice 195 D12)."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Sequence
from datetime import UTC, date
from decimal import Decimal
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pandas as pd
import psycopg
import pytest
from alpaca_minutes_support import emptied_database
from cutover_195_support import HOLD, RELEASE, Host, Killed, common, patch_host
from holes_195_support import LAST, FakeAlpaca, add_stock, company, sessions
from market_day_support import add_gap, stored_days
from script_loader import load_script

from manta_trading.data.acquisition.daemon.session_work import mark_answered
from manta_trading.data.adjustment.k_factor import Split
from manta_trading.data.adjustment.split_store import store_splits

check: Any = load_script("check_195_daily_holes")
filling: Any = load_script("cutover_195_hole_fill")

type Report = Callable[[FakeAlpaca], Path]


@pytest.fixture
def conn(session_migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    for one in emptied_database(session_migrated_db):
        one.execute("DELETE FROM splits")
        mark_answered(one, [LAST])
        yield one
        one.execute("DELETE FROM splits")


@pytest.fixture
def host(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    session_migrated_db: str,
    conn: psycopg.Connection[Any],
) -> Host:
    host = patch_host(tmp_path, monkeypatch)
    pass_indexes(host, "PASS")
    settings = MagicMock(timescale_db_url=session_migrated_db)
    monkeypatch.setattr(common, "Settings", lambda: settings)
    monkeypatch.setattr(check, "ALPACA_SYMBOLS_PER_REQUEST", 1)

    def caggs(command: str, *_args: str, **_: object) -> tuple[int, str]:
        host.event(command)
        return 0, ""

    for name, stand_in in {
        "read_history_weeks": lambda _conn: [],
        "maintenance_url": lambda: session_migrated_db,
        "_mt": caggs,
    }.items():
        monkeypatch.setattr(common, name, stand_in)
    return host


def pass_indexes(host: Host, verdict: str) -> None:
    path = host.notes / "20261231T000000Z-195-indexes-cutover.md"
    path.write_text(f"Release v0.40.0 (abc): {verdict}.\n")


@pytest.fixture
def report(host: Host, monkeypatch: pytest.MonkeyPatch) -> Report:
    """Runs the report and gives its file."""

    def run(alpaca: FakeAlpaca) -> Path:
        monkeypatch.setattr(common, "alpaca_client", lambda: alpaca)
        assert check.main([]) == 0
        return Path(max(host.backups.glob("*.csv")))

    return run


def fill(path: Path) -> int:
    return int(check.main(["--fill", str(path)]))


def everything(conn: psycopg.Connection[Any]) -> list[Any]:
    """What a fill may change."""
    return [
        conn.execute(query).fetchall()
        for query in (
            "SELECT * FROM daily_ohlcv ORDER BY symbol, time",
            "SELECT symbol, gap_start, gap_end, fetch_status, attempt_count,"
            " last_attempt_ts FROM data_gaps ORDER BY symbol, gap_start",
            "SELECT symbol, first_data_date, delisted_date FROM instruments"
            " ORDER BY symbol",
        )
    ]


def statuses(
    conn: psycopg.Connection[Any], symbol: str, days: Sequence[date]
) -> dict[int, str]:
    """The status of each session in a gap row, by its number in ``days``."""
    rows = conn.execute(
        "SELECT (gap_start AT TIME ZONE 'UTC')::date,"
        " (gap_end AT TIME ZONE 'UTC')::date, fetch_status FROM data_gaps"
        " WHERE symbol = %s AND granularity = 'daily'",
        (symbol,),
    ).fetchall()
    return {
        number: status
        for number, day in enumerate(days)
        for first, last, status in rows
        if first <= day <= last
    }


def volume(conn: psycopg.Connection[Any], symbol: str, day: date) -> int:
    row = conn.execute(
        "SELECT volume FROM daily_ohlcv"
        " WHERE symbol = %s AND time = %s::timestamp AT TIME ZONE 'UTC'",
        (symbol, day),
    ).fetchone()
    assert row is not None
    return int(row[0])


def test_a_hole_is_filled_and_has_no_gap_row(
    conn: psycopg.Connection[Any], host: Host, report: Report
) -> None:
    days = sessions(conn)
    bars = company(days, 1)
    add_stock(conn, "AAA", bars, without=[days[0], days[30]])
    conn.execute("UPDATE instruments SET first_data_date = %s", (days[1],))
    add_gap(conn, "AAA", days[30], days[30], "RETRY_EXHAUSTED", 3)
    conn.execute(
        "SELECT compress_chunk(chunk, if_not_compressed => true)"
        " FROM show_chunks('daily_ohlcv') AS chunk"
    )
    before = everything(conn)[0]
    path = report(FakeAlpaca({"AAA": bars}))
    assert fill(path) == 0, host.report("holes")
    assert stored_days(conn, "AAA") == days
    after, gaps, instruments = everything(conn)
    assert set(before) < set(after)
    assert (gaps, instruments) == ([], [("AAA", days[0], None)])
    hole = bars.loc[days[30]]
    (new,) = (row for row in after if row[0].astimezone(UTC).date() == days[30])
    assert [float(value) for value in new[2:7]] == hole.tolist()
    assert host.events == [*HOLD, "rebuild-coverage", *RELEASE]
    assert "2 bars stored" in host.report("holes")
    assert common.require_passed(common.Name.HOLES)

    done = everything(conn)
    assert fill(path) == 0
    assert everything(conn) == done


@pytest.mark.parametrize("delisted", [False, True])
def test_the_other_days_of_a_gap_row(
    conn: psycopg.Connection[Any], host: Host, report: Report, delisted: bool
) -> None:
    """Alpaca has one day of five. Only what nobody had asked for gets a verdict."""
    days = sessions(conn)
    bars = company(days, 1)
    five = days[30:35]
    for symbol, status in (("ASKED", "RETRY_EXHAUSTED"), ("NEVER", "UNKNOWN")):
        add_stock(
            conn, symbol, bars, without=five, delisted=days[-1] if delisted else None
        )
        add_gap(conn, symbol, five[0], five[-1], status, 2)
    alpaca = bars.drop([day for day in five if day != days[32]])
    assert fill(report(FakeAlpaca({"ASKED": alpaca, "NEVER": alpaca}))) == 0
    others = (30, 31, 33, 34)
    assert statuses(conn, "ASKED", days) == dict.fromkeys(others, "RETRY_EXHAUSTED")
    assert statuses(conn, "NEVER", days) == dict.fromkeys(others, "PROVIDER_HOLE")
    for symbol in ("ASKED", "NEVER"):
        assert days[32] in stored_days(conn, symbol)


def test_only_compared_days_and_symbols_get_a_verdict(
    conn: psycopg.Connection[Any], host: Host, report: Report
) -> None:
    """Alpaca was not asked about ``X_old``, nor about a session after the last one
    that was read."""
    days = sessions(conn)
    around = [*days[-2:], date(2026, 12, 21), date(2026, 12, 22)]
    for symbol in ("AAA", "X_old"):
        add_stock(conn, symbol, company(days, 1).iloc[:-2])
        add_gap(conn, symbol, around[0], around[-1], "UNKNOWN", 0)
    assert fill(report(FakeAlpaca({}))) == 0
    unknown = dict.fromkeys(range(4), "UNKNOWN")
    assert statuses(conn, "X_old", around) == unknown
    assert statuses(conn, "AAA", around) == unknown | {
        0: "PROVIDER_HOLE",
        1: "PROVIDER_HOLE",
    }


def test_a_symbol_alpaca_was_refused_for_keeps_its_row(
    conn: psycopg.Connection[Any], host: Host, monkeypatch: pytest.MonkeyPatch
) -> None:
    days = sessions(conn)
    for symbol in ("AAA", "BBB"):
        add_stock(conn, symbol, company(days, 1), without=[days[30]])
        add_gap(conn, symbol, days[30], days[30], "UNKNOWN", 0)
    before = everything(conn)
    alpaca = FakeAlpaca({}, refused={"BBB"})
    monkeypatch.setattr(common, "alpaca_client", lambda: alpaca)
    assert check.main([]) == 1
    (folder,) = host.backups.iterdir()
    assert fill(folder) == 1
    assert "is not a finished report" in host.report("holes")
    assert everything(conn) == before


def test_the_volume_is_in_today_s_shares(
    conn: psycopg.Connection[Any], host: Host, report: Report
) -> None:
    days = sessions(conn)
    bars = company(days, 1)
    add_stock(conn, "AAA", bars, without=[days[30], days[50]])
    split = Split("AAA", days[40], Decimal(4), Decimal(1))
    store_splits(conn, "AAA", [(split, "eodhd")])
    assert fill(report(FakeAlpaca({"AAA": bars}))) == 0
    assert volume(conn, "AAA", days[30]) == 4 * bars["volume"][days[30]]
    assert volume(conn, "AAA", days[50]) == bars["volume"][days[50]]


def test_another_company_s_bar_is_not_stored(
    conn: psycopg.Connection[Any], host: Host, report: Report
) -> None:
    days = sessions(conn)
    add_stock(conn, "AAA", company(days, 1), without=[days[30]])
    add_gap(conn, "AAA", days[30], days[30], "UNKNOWN", 0)
    assert fill(report(FakeAlpaca({"AAA": company(days, 2)}))) == 0
    assert days[30] not in stored_days(conn, "AAA")
    assert statuses(conn, "AAA", days) == {30: "PROVIDER_HOLE"}
    assert "1 lines are another company's" in host.report("holes")


def test_a_stored_bar_is_never_changed(
    conn: psycopg.Connection[Any], host: Host, report: Report
) -> None:
    """A day pass stored the newest day, and a stock left, after the report."""
    days = sessions(conn)
    bars = company(days, 1)
    for symbol in ("AAA", "BBB"):
        add_stock(conn, symbol, bars, without=[days[-1]])
    path = report(FakeAlpaca({"AAA": bars, "BBB": bars}))
    add_late(conn, "AAA", days[-1])
    conn.execute("DELETE FROM instruments WHERE symbol = 'BBB'")
    before = everything(conn)
    assert fill(path) == 0
    assert everything(conn) == before
    assert "1 symbols are no longer stocks of ours" in host.report("holes")


def add_late(conn: psycopg.Connection[Any], symbol: str, day: date) -> None:
    conn.execute(
        "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume)"
        " VALUES (%s::timestamp AT TIME ZONE 'UTC', %s, 1, 1, 1, 1, 1)",
        (day, symbol),
    )


def test_a_kill_between_two_symbols(
    conn: psycopg.Connection[Any],
    host: Host,
    report: Report,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    days = sessions(conn)
    bars: dict[str, pd.DataFrame] = {}
    for seed, symbol in enumerate(("AAA", "BBB")):
        bars[symbol] = company(days, seed)
        add_stock(conn, symbol, bars[symbol], without=days[30:32])
        add_gap(conn, symbol, days[30], days[31], "UNKNOWN", 0)
    path = report(FakeAlpaca(bars))
    fill_symbol = filling.fill_symbol

    def die_at_b(conn: Any, symbol: str, *rest: Any) -> Any:
        if symbol == "BBB":
            raise Killed
        return fill_symbol(conn, symbol, *rest)

    with monkeypatch.context() as patch:
        patch.setattr(filling, "fill_symbol", die_at_b)
        with pytest.raises(Killed):
            fill(path)
    max(host.notes.glob("*holes-cutover.md")).unlink()
    host.kill()
    assert stored_days(conn, "AAA") == days
    assert len(stored_days(conn, "BBB")) == len(days) - 2
    assert fill(path) == 0
    assert stored_days(conn, "BBB") == days
    assert everything(conn)[1] == []
    assert host.active == {event.removeprefix("start ") for event in RELEASE}


# --- refusals -----------------------------------------------------------------


@pytest.mark.parametrize("reason", ["weeks", "indexes failed", "indexes missing"])
def test_it_refuses_and_writes_nothing(
    conn: psycopg.Connection[Any],
    host: Host,
    report: Report,
    monkeypatch: pytest.MonkeyPatch,
    reason: str,
) -> None:
    days = sessions(conn)
    bars = company(days, 1)
    add_stock(conn, "AAA", bars, without=[days[30]])
    add_gap(conn, "AAA", days[30], days[30], "UNKNOWN", 0)
    path, before = report(FakeAlpaca({"AAA": bars})), everything(conn)
    if reason == "weeks":
        monkeypatch.setattr(common, "read_history_weeks", lambda _conn: ["a week"])
    elif reason == "indexes failed":
        pass_indexes(host, "FAIL")
    else:
        next(host.notes.glob("*-indexes-cutover.md")).unlink()
    assert fill(path) == 1
    assert everything(conn) == before
    assert host.events == []
