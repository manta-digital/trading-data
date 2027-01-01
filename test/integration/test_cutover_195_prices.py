"""The cutover to Polygon's stock bars on a throwaway database (slice 195 D2, D4)."""

from __future__ import annotations

import gzip
from collections.abc import Callable, Iterable, Iterator, Mapping
from contextlib import contextmanager
from datetime import UTC, date, datetime, time
from decimal import Decimal
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import httpx
import pandas as pd
import psycopg
import pytest
from alpaca_minutes_support import add_instrument, emptied_database
from cutover_195_support import (
    HOLD,
    PREVIOUS,
    PREVIOUS_TAG,
    RELEASE,
    TAG,
    Host,
    Killed,
    common,
    patch_host,
)
from polygon_support import FRIDAY, THURSDAY, client_for, saved, serve
from script_loader import load_script

from manta_trading.api.polygon import PolygonClient, read_market_day
from manta_trading.constants import POLYGON_LOCK_KEY

cut: Any = load_script("cutover_195_prices")
bars: Any = load_script("cutover_195_price_bars")

NOW = datetime(2026, 12, 19, 12, tzinfo=UTC)
STOCKS = ("AACG", "ABAT", "ABOS", "AAPL")
"""Three trade below $1. In cents, one price of the first two is off on Thursday,
none on Friday; ``ABOS`` is off on both days."""

type Row = tuple[str, date, Decimal, Decimal, Decimal, Decimal, int]


def cents(price: Decimal) -> Decimal:
    return price.quantize(Decimal("0.01"))


class Alpaca:
    """Has Polygon's prices of the sessions it is given."""

    def __init__(self, days: Mapping[date, str]) -> None:
        self.days = {day: read_market_day(text) for day, text in days.items()}
        self.asked: list[tuple[str, ...]] = []

    async def fetch(
        self, symbols: Iterable[str], first: date, last: date
    ) -> dict[str, pd.DataFrame]:
        self.asked.append(tuple(symbols))
        frames = {}
        for symbol in symbols:
            rows = {
                day: [float(x) for x in (b.open, b.high, b.low, b.close, b.volume)]
                for day, by_symbol in self.days.items()
                if first <= day <= last and (b := by_symbol.get(symbol))
            }
            frames[symbol] = pd.DataFrame.from_dict(
                rows, "index", columns=["open", "high", "low", "close", "volume"]
            )
        return frames


@pytest.fixture
def conn(session_migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    """Two sessions as EODHD stored them, and state rows of its time."""
    for one in emptied_database(session_migrated_db):
        for symbol in STOCKS:
            add_instrument(one, symbol)
            one.execute(
                "INSERT INTO acquisition_state (symbol, granularity, provider)"
                " VALUES (%s, 'daily', 'eodhd')",
                (symbol,),
            )
        for day in (THURSDAY, FRIDAY):
            store_rounded(one, day, saved(f"stocks_{day}"))
        yield one


def store_rounded(conn: psycopg.Connection[Any], day: date, text: str) -> None:
    for symbol, bar in read_market_day(text).items():
        if symbol in STOCKS:
            conn.execute(
                "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume)"
                " VALUES (%s, %s, %s, %s, %s, %s, 77)",
                (
                    datetime.combine(day, time(), UTC),
                    symbol,
                    *map(cents, (bar.open, bar.high, bar.low, bar.close)),
                ),
            )


@pytest.fixture
def host(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    session_migrated_db: str,
    conn: psycopg.Connection[Any],
) -> Host:
    """The Thursday is a saved answer; the Friday comes from Polygon."""
    host = patch_host(tmp_path, monkeypatch)
    snapshot = tmp_path / "snapshot"
    snapshot.mkdir()
    with gzip.open(snapshot / f"{THURSDAY}.json.gz", "wt") as file:
        file.write(saved(f"stocks_{THURSDAY}"))
    alpaca = Alpaca({day: saved(f"stocks_{day}") for day in (THURSDAY, FRIDAY)})
    settings = MagicMock(timescale_db_url=session_migrated_db, polygon_api_key="k")
    polygon = client_for(serve({str(FRIDAY): saved(f"stocks_{FRIDAY}")}), now=NOW)

    @contextmanager
    def session(_url: str, _key: str) -> Iterator[PolygonClient]:
        host.event("session begins")
        yield polygon
        host.event("session ends")

    def caggs(command: str, *_args: str, **_: object) -> tuple[int, str]:
        host.event(command)
        return 0, ""

    for module, name, stand_in in (
        (bars, "SNAPSHOT", snapshot),
        (bars, "FIRST_DAY", THURSDAY),
        (common, "maintenance_url", lambda: session_migrated_db),
        (common, "read_history_weeks", lambda _conn: []),
        (common, "_mt", caggs),
        (cut, "migrate", lambda _track, name: host.event(f"migrate {name}")),
        (cut, "polygon_session", session),
        (cut, "Settings", lambda: settings),
        (cut, "_alpaca", lambda: alpaca),
        (cut, "_utc_now", lambda: NOW),
    ):
        monkeypatch.setattr(module, name, stand_in)
    return host


def stored(conn: psycopg.Connection[Any]) -> list[Row]:
    return conn.execute(
        "SELECT symbol, (time AT TIME ZONE 'UTC')::date, open, high, low, close, volume"
        " FROM daily_ohlcv ORDER BY symbol, time"
    ).fetchall()


def providers(conn: psycopg.Connection[Any]) -> set[str]:
    rows = conn.execute("SELECT provider FROM acquisition_state").fetchall()
    return {row[0] for row in rows}


def backups(host: Host) -> list[str]:
    return sorted(path.name for path in host.backups.glob("*"))


def test_the_rounded_prices_become_polygon_s(
    conn: psycopg.Connection[Any], host: Host
) -> None:
    before = {row[:2]: row for row in stored(conn)}
    assert cut.main([TAG]) == 0, host.report("prices")
    after = {row[:2]: row for row in stored(conn)}
    assert after["ABOS", FRIDAY] == (
        "ABOS",
        FRIDAY,
        *map(Decimal, ("0.1988", "0.2051", "0.1901", "0.2051")),
        77,
    )
    # 0.55528 is stored with four decimals.
    assert after["AACG", THURSDAY][3] == Decimal("0.5553")
    for key in (("AAPL", THURSDAY), ("AACG", FRIDAY), ("ABAT", FRIDAY)):
        assert after[key] == before[key]
    assert providers(conn) == {"polygon"}
    assert "2026: 4 bars" in host.report("prices")


def test_the_steps_run_in_order(host: Host) -> None:
    assert cut.main([TAG]) == 0
    assert host.events == [
        "check",
        "session begins",
        *HOLD,
        f"install {TAG}",
        "migrate 081_daily_sources",
        "rebuild-coverage",
        "session ends",
        "restart serve",
        "serve answers",
        *RELEASE,
    ]
    assert len(backups(host)) == 1


def test_a_repeat_changes_nothing(conn: psycopg.Connection[Any], host: Host) -> None:
    cut.main([TAG])
    after, saved_first = stored(conn), backups(host)
    assert cut.main([TAG]) == 0
    assert stored(conn) == after
    assert backups(host) == saved_first
    assert "0 bars repaired" in host.report("prices")


def test_a_bar_that_is_not_saved_is_not_changed(
    conn: psycopg.Connection[Any], host: Host
) -> None:
    conn.execute("DELETE FROM daily_ohlcv WHERE symbol = 'ABOS'")
    cut.main([TAG])
    conn.execute("DELETE FROM daily_ohlcv WHERE symbol <> 'ABOS'")
    store_rounded(conn, FRIDAY, saved(f"stocks_{FRIDAY}"))
    before = stored(conn)
    assert cut.main([TAG]) == 0
    assert stored(conn) == before
    assert "are not in that file and stay" in host.report("prices")


def test_compressed_bars_are_repaired(
    conn: psycopg.Connection[Any], host: Host
) -> None:
    conn.execute(
        "SELECT compress_chunk(chunk, if_not_compressed => true)"
        " FROM show_chunks('daily_ohlcv') AS chunk"
    )
    assert cut.main([TAG]) == 0
    assert ("ABOS", FRIDAY, Decimal("0.1988")) in {row[:3] for row in stored(conn)}


# --- a kill -------------------------------------------------------------------


def run_killed_after(
    host: Host, monkeypatch: pytest.MonkeyPatch, steps: str, title: str, *args: str
) -> None:
    """Run the script and kill it when the step ``title`` is done."""

    def then_die(action: Callable[..., None]) -> Callable[..., None]:
        def act(run: Any, step: Any) -> None:
            action(run, step)
            raise Killed

        return act

    whole = getattr(cut, steps)
    with monkeypatch.context() as patch:
        patch.setattr(
            cut,
            steps,
            [(name, then_die(one) if name == title else one) for name, one in whole],
        )
        with pytest.raises(Killed):
            cut.main(list(args))
    # A killed process writes no report and starts no timer.
    max(host.notes.glob("*-cutover.md")).unlink()
    host.kill()


@pytest.mark.parametrize("title", [title for title, _ in cut.STEPS])
def test_a_rerun_after_a_kill_completes_the_work(
    conn: psycopg.Connection[Any],
    host: Host,
    monkeypatch: pytest.MonkeyPatch,
    title: str,
) -> None:
    before = stored(conn)
    run_killed_after(host, monkeypatch, "STEPS", title, TAG)
    assert cut.main([TAG]) == 0
    assert {row[0] for row in stored(conn) if row not in before} == {
        "AACG",
        "ABAT",
        "ABOS",
    }
    assert providers(conn) == {"polygon"}
    assert len(backups(host)) == 1
    assert host.active == {event.removeprefix("start ") for event in RELEASE}
    # The first values are in the backup, so an undo brings them back.
    assert cut.main(["--undo", PREVIOUS_TAG]) == 0
    assert stored(conn) == before


# --- undo ---------------------------------------------------------------------


@pytest.mark.parametrize("title", [None, *(title for title, _ in cut.UNDO_STEPS)])
def test_an_undo_restores_prices_and_state_rows(
    conn: psycopg.Connection[Any],
    host: Host,
    monkeypatch: pytest.MonkeyPatch,
    title: str | None,
) -> None:
    before = stored(conn)
    cut.main([TAG])
    undo = ("--undo", PREVIOUS_TAG)
    if title is not None:
        run_killed_after(host, monkeypatch, "UNDO_STEPS", title, *undo)
    assert cut.main(list(undo)) == 0
    assert stored(conn) == before
    assert providers(conn) == {"eodhd"}
    assert host.installed == PREVIOUS
    assert ": UNDONE." in host.report("prices")

    host.events.clear()
    assert cut.main(list(undo)) == 0  # nothing is left to undo
    assert host.events == []


def test_an_undo_before_any_price_was_saved_gives_the_release_back(
    conn: psycopg.Connection[Any], host: Host, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Alpaca was down: the release and the migration are in, no price is."""
    before = stored(conn)
    run_killed_after(host, monkeypatch, "STEPS", "install", TAG)
    assert providers(conn) == {"polygon"} and not backups(host)
    assert cut.main(["--undo", PREVIOUS_TAG]) == 0
    assert stored(conn) == before
    assert providers(conn) == {"eodhd"}
    assert host.installed == PREVIOUS


def test_a_cutover_after_an_undo_saves_anew(
    conn: psycopg.Connection[Any], host: Host
) -> None:
    before = stored(conn)
    cut.main([TAG])
    cut.main(["--undo", PREVIOUS_TAG])
    assert cut.main([TAG]) == 0
    assert providers(conn) == {"polygon"}
    assert len(backups(host)) == 2
    assert stored(conn) != before


# --- refusals and the dry run -------------------------------------------------


def test_it_refuses_while_minute_history_is_loading(
    conn: psycopg.Connection[Any], host: Host, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = stored(conn)
    monkeypatch.setattr(common, "read_history_weeks", lambda _conn: ["a week"])
    assert cut.main([TAG]) == 1
    assert "1 weeks of minute history are still to load" in host.report("prices")
    assert host.events == ["check"]
    assert (stored(conn), backups(host)) == (before, [])
    assert providers(conn) == {"eodhd"}


def test_a_dry_run_counts_and_writes_nothing(
    conn: psycopg.Connection[Any],
    host: Host,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    before = stored(conn)
    monkeypatch.setattr(common, "read_history_weeks", lambda _conn: ["a week"])
    assert cut.main(["--dry-run"]) == 0
    assert "2026: 4 bars\nin all 4 bars to repair" in capsys.readouterr().out
    assert host.events == ["session begins", "session ends"]
    assert (stored(conn), backups(host), list(host.notes.iterdir())) == (before, [], [])
    assert providers(conn) == {"eodhd"}


def test_a_dry_run_does_not_run_beside_another_caller(
    session_migrated_db: str,
    host: Host,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    from manta_trading.data.polygon_session import polygon_session

    monkeypatch.setattr(cut, "polygon_session", polygon_session)
    with psycopg.connect(session_migrated_db, application_name="mt data") as held:
        held.execute("SELECT pg_advisory_lock(%s)", (POLYGON_LOCK_KEY,))
        assert cut.main(["--dry-run"]) == 1
    assert "another process is calling Polygon: mt data" in capsys.readouterr().out


# --- which bars ---------------------------------------------------------------


def test_bars_before_the_first_saved_answer_are_not_looked_at(
    conn: psycopg.Connection[Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    text = saved(f"stocks_{FRIDAY}")
    days = [date(2021, 12, day) for day in (21, 22)]
    conn.execute("DELETE FROM daily_ohlcv")
    for day in days:
        store_rounded(conn, day, text)
        with gzip.open(tmp_path / f"{day}.json.gz", "wt") as file:
            file.write(text)
    monkeypatch.setattr(bars, "SNAPSHOT", tmp_path)
    alpaca = Alpaca(dict.fromkeys(days, text))

    def refuse(request: httpx.Request) -> httpx.Response:
        raise AssertionError(f"Polygon was asked for {request.url.path}")

    found = bars.find_repairs(
        conn,
        client_for(refuse, now=NOW),
        alpaca,
        now=datetime(2021, 12, 23, tzinfo=UTC),
    )
    assert {one.day for one in found} == {days[1]}
    assert alpaca.asked == [("ABOS",)]


def test_the_rollups_follow_old_bars(conn: psycopg.Connection[Any], host: Host) -> None:
    conn.execute(
        "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume)"
        " VALUES ('2025-06-11', 'AAPL', 5, 6, 4, 5, 10)"
    )
    step = common.Step("rollups")
    common.refresh_rollups(step)
    assert len([note for note in step.seen if note.endswith("refreshed")]) == 3
    rows = conn.execute(
        "SELECT high FROM daily_weekly_ohlcv WHERE symbol = 'AAPL'"
        " AND time_bucket BETWEEN '2025-06-01' AND '2025-06-30'"
    ).fetchall()
    assert rows == [(6,)]
    conn.execute("DELETE FROM daily_ohlcv")
    common.refresh_rollups(step)
