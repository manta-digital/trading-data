"""The cutover to the indexes' own sources (slice 195 D5, D6)."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from datetime import date
from functools import partial
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import httpx
import psycopg
import pytest
from alpaca_minutes_support import emptied_database
from cutover_195_support import (
    HOLD,
    PREVIOUS,
    PREVIOUS_TAG,
    RELEASE,
    TAG,
    Host,
    common,
    patch_host,
    run_killed_after,
)
from index_step_support import (
    FRIDAY_BEFORE,
    FakeIndexes,
    Web,
    add_kept_indexes,
    pages,
)
from index_step_support import KEPT as SOME_KEPT
from index_support import NO_PAUSE, add_index, closes, web
from market_day_support import NIGHT, WEEK
from script_loader import load_script

from manta_trading.constants import POLYGON_LOCK_KEY
from manta_trading.data.acquisition.daemon import index_pass
from manta_trading.data.acquisition.index_bars.index_step import run_index_step
from manta_trading.data.acquisition.index_bars.sources import (
    IndexSource,
    IndexSources,
)
from manta_trading.data.polygon_session import polygon_session
from manta_trading.market.schema.index_sources_sql import (
    BREADTH_SYMBOLS,
    INDEX_SOURCES_SQL,
)
from manta_trading.providers.types import ProviderType

cut: Any = load_script("cutover_195_indexes")

UNDO = ("--undo", PREVIOUS_TAG)
A_YEAR_AGO = date(2025, 12, 12)
KEPT = IndexSources(
    dict(SOME_KEPT)
    | {
        symbol: IndexSource(symbol, ProviderType.CALCULATED, symbol.split(".")[0])
        for symbol in BREADTH_SYMBOLS
    }
)

type Conn = psycopg.Connection[Any]


@pytest.fixture
def conn(session_migrated_db: str) -> Iterator[Conn]:
    """Before the cutover: every index is EODHD's, no breadth series exists. ``MOVE``
    and ``EMPTY`` have no source; ``GONE`` ended a year ago."""
    for one in emptied_database(session_migrated_db):
        add_kept_indexes(one)
        for table in ("acquisition_state", "instruments"):
            one.execute(f"DELETE FROM {table} WHERE symbol LIKE '%.CALC'")
        add_index(one, "MOVE.INDX", "eodhd", {A_YEAR_AGO: 79, FRIDAY_BEFORE: 80})
        add_index(one, "EMPTY.INDX", "eodhd")
        add_index(one, "GONE.INDX", "eodhd", {A_YEAR_AGO: 5})
        one.execute(
            "UPDATE instruments SET delisted_at_eodhd = true, delisted_date = %s"
            " WHERE symbol = 'GONE.INDX'",
            (A_YEAR_AGO,),
        )
        one.execute(
            "UPDATE acquisition_state SET provider = 'eodhd' WHERE symbol LIKE '%INDX'"
        )
        one.execute(
            "INSERT INTO acquisition_state (symbol, granularity, provider)"
            " VALUES ('UPP', 'daily', 'polygon')"
        )
        yield one


@pytest.fixture
def host(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    session_migrated_db: str,
    conn: Conn,
) -> Host:
    host = patch_host(tmp_path, monkeypatch)
    (host.notes / cut.READERS).write_text(note("VIX.INDX", "NDX.INDX"))
    write_report(host, "prices", "PASS")
    settings = MagicMock(timescale_db_url=session_migrated_db, polygon_api_key="k")

    @contextmanager
    def session(url: str, key: str) -> Iterator[FakeIndexes]:
        """The real lock, and a stand-in for Polygon."""
        with polygon_session(url, key):
            yield FakeIndexes()

    def migrate(_track: str, name: str) -> None:
        host.event(f"migrate {name}")
        conn.execute(INDEX_SOURCES_SQL)

    def caggs(command: str, *_args: str, **_: object) -> tuple[int, str]:
        host.event(command)
        return 0, ""

    for module, name, stand_in in (
        (common, "maintenance_url", lambda: session_migrated_db),
        (common, "read_history_weeks", lambda _conn: []),
        (common, "_mt", caggs),
        (common, "polygon_session", session),
        (common, "Settings", lambda: settings),
        (cut, "migrate", migrate),
        (cut, "index_sources", lambda: KEPT),
        (cut, "_utc_now", lambda: NIGHT),
    ):
        monkeypatch.setattr(module, name, stand_in)
    serve(monkeypatch, pages())
    return host


def serve(monkeypatch: pytest.MonkeyPatch, web_pages: Web) -> None:
    """What Cboe and the Treasury answer."""
    step = partial(
        run_index_step,
        sources=KEPT,
        transport=httpx.MockTransport(web(web_pages)),
        policy=NO_PAUSE,
    )
    monkeypatch.setattr(index_pass, "run_index_step", step)


def note(*needed: str) -> str:
    symbols = "".join(f"{symbol}\n" for symbol in needed)
    return (
        f"---\nstatus: complete\n---\n\n# Readers\n\n## needed\n\n```\n{symbols}```\n"
    )


def write_report(host: Host, name: str, verdict: str) -> None:
    path = host.notes / f"20260101T000000Z-195-{name}-cutover.md"
    path.write_text(f"Release {TAG} (abc): {verdict}.\n")


def flags(conn: Conn) -> dict[str, tuple[bool, date | None]]:
    rows = conn.execute(
        "SELECT symbol, delisted_at_eodhd, delisted_date FROM instruments"
    ).fetchall()
    return {symbol: (ended, day) for symbol, ended, day in rows}


def providers(conn: Conn) -> dict[str, str]:
    return dict(
        conn.execute(
            "SELECT symbol, provider FROM acquisition_state WHERE granularity = 'daily'"
        ).fetchall()
    )


def state(conn: Conn) -> tuple[object, ...]:
    """All that the cutover changes."""
    bars = conn.execute(
        "SELECT symbol, time, open, high, low, close FROM daily_ohlcv ORDER BY 1, 2"
    ).fetchall()
    return flags(conn), providers(conn), bars


def files(host: Host) -> dict[str, str]:
    paths = [*host.backups.glob("*"), *host.notes.glob("*")]
    return {path.name: path.read_text() for path in sorted(paths)}


def assert_cut_over(conn: Conn) -> None:
    found = flags(conn)
    stocks = {"UPP", "DWN"}
    active = {symbol for symbol, (ended, _) in found.items() if not ended}
    assert active - stocks == set(KEPT)
    assert all(found[symbol][1] is None for symbol in active)
    assert {symbol: found[symbol] for symbol in found.keys() - active} == {
        "MOVE.INDX": (True, FRIDAY_BEFORE),
        "EMPTY.INDX": (True, None),
        "GONE.INDX": (True, A_YEAR_AGO),
    }
    named = providers(conn)
    assert {symbol: named[symbol] for symbol in KEPT} == {
        symbol: str(source.provider) for symbol, source in KEPT.items()
    }
    assert named["MOVE.INDX"] == "eodhd"
    assert named["UPP"] == "polygon"
    assert set(closes(conn, "NDX.INDX")) == {FRIDAY_BEFORE, *WEEK}
    assert closes(conn, "ADVN.CALC") == dict.fromkeys(WEEK, 1)


def test_each_index_has_its_source_or_ends(conn: Conn, host: Host) -> None:
    assert cut.main([TAG]) == 0, host.report("indexes")
    assert_cut_over(conn)
    report = host.report("indexes")
    assert "2 indexes ended" in report
    assert "TRIN" not in next(host.backups.glob("*.csv")).read_text()
    # No stock is listed at Nasdaq here, so TRINQ has no value.
    assert "TRINQ.CALC (no bar)" in report
    assert common.require_passed(common.Name.INDEXES).startswith(
        "the cutover 'indexes' passed"
    )


def test_the_steps_run_in_order(host: Host) -> None:
    assert cut.main([TAG]) == 0
    assert host.events == [
        "check",
        *HOLD,
        f"install {TAG}",
        "migrate 082_index_sources",
        "rebuild-coverage",
        "restart serve",
        "serve answers",
        *RELEASE,
    ]


def test_the_step_runs_while_the_script_holds_polygon_s_lock(
    session_migrated_db: str, host: Host, monkeypatch: pytest.MonkeyPatch
) -> None:
    held: list[bool] = []
    whole = index_pass.run_index_step

    def look(*args: Any, **kwargs: Any) -> None:
        with psycopg.connect(session_migrated_db) as other:
            row = other.execute(
                "SELECT pg_try_advisory_lock(%s)", (POLYGON_LOCK_KEY,)
            ).fetchone()
        held.append(row == (False,))
        whole(*args, **kwargs)

    monkeypatch.setattr(index_pass, "run_index_step", look)
    assert cut.main([TAG]) == 0
    assert held == [True]


@pytest.mark.parametrize("title", [title for title, _ in cut.STEPS])
def test_a_rerun_after_a_kill_completes_the_work(
    conn: Conn, host: Host, monkeypatch: pytest.MonkeyPatch, title: str
) -> None:
    before = flags(conn), providers(conn)
    run_killed_after(cut, host, monkeypatch, "STEPS", title, TAG)
    assert cut.main([TAG]) == 0
    assert_cut_over(conn)
    assert len(list(host.backups.glob("*"))) == 1
    assert host.active == {event.removeprefix("start ") for event in RELEASE}

    assert cut.main(list(UNDO)) == 0
    assert_undone(conn, *before)


def test_a_source_that_does_not_answer_fails_the_cutover(
    conn: Conn, host: Host, monkeypatch: pytest.MonkeyPatch
) -> None:
    serve(monkeypatch, pages(VIX=httpx.Response(503), DJX=httpx.Response(503)))
    assert cut.main([TAG]) == 1
    assert host.events[-3:] == RELEASE
    assert ": FAIL." in host.report("indexes")
    with pytest.raises(common.StepFailed, match="says FAIL"):
        common.require_passed("indexes")

    serve(monkeypatch, pages())
    assert cut.main([TAG]) == 0
    assert_cut_over(conn)


# --- undo ---------------------------------------------------------------------


def assert_undone(
    conn: Conn,
    old_flags: Mapping[str, tuple[bool, date | None]],
    old_providers: Mapping[str, str],
) -> None:
    now, named = flags(conn), providers(conn)
    assert {symbol: now[symbol] for symbol in old_flags} == old_flags
    assert {symbol: named[symbol] for symbol in old_providers} == old_providers
    # The previous release selects neither: they have flag and date.
    for symbol in now.keys() - old_flags.keys():
        assert symbol in BREADTH_SYMBOLS
        ended, day = now[symbol]
        assert ended
        assert day in {WEEK[-1], NIGHT.date()}, symbol


@pytest.mark.parametrize("title", [None, *(title for title, _ in cut.UNDO_STEPS)])
def test_an_undo_restores_flags_dates_and_state_rows(
    conn: Conn, host: Host, monkeypatch: pytest.MonkeyPatch, title: str | None
) -> None:
    before = flags(conn), providers(conn)
    cut.main([TAG])
    if title is not None:
        run_killed_after(cut, host, monkeypatch, "UNDO_STEPS", title, *UNDO)
    assert cut.main(list(UNDO)) == 0, host.report("indexes")
    assert_undone(conn, *before)
    marked = "SELECT count(*) FROM instruments WHERE close_only_from IS NOT NULL"
    assert conn.execute(marked).fetchone() == (0,)
    assert host.installed == PREVIOUS
    assert ": UNDONE." in host.report("indexes")

    host.events.clear()
    after = state(conn)
    assert cut.main(list(UNDO)) == 0  # nothing is left to undo
    assert (host.events, state(conn)) == ([], after)


def test_an_undone_series_without_a_bar_ends_on_that_day(
    conn: Conn, host: Host
) -> None:
    cut.main([TAG])
    assert not closes(conn, "TRINQ.CALC")
    cut.main(list(UNDO))
    assert flags(conn)["TRINQ.CALC"] == (True, NIGHT.date())


def test_a_cutover_after_an_undo_ends_as_one_cutover(conn: Conn, host: Host) -> None:
    cut.main([TAG])
    once = state(conn)
    cut.main(list(UNDO))
    assert cut.main([TAG]) == 0
    assert state(conn) == once
    first, second = sorted(host.backups.glob("*.csv"))
    assert first.read_text() == second.read_text()


# --- refusals and the dry run -------------------------------------------------


def minutes_loading(monkeypatch: pytest.MonkeyPatch, _host: Host) -> None:
    monkeypatch.setattr(common, "read_history_weeks", lambda _conn: ["a week"])


def prices_failed(_monkeypatch: pytest.MonkeyPatch, host: Host) -> None:
    write_report(host, "prices", "FAIL")


def no_note(_monkeypatch: pytest.MonkeyPatch, host: Host) -> None:
    (host.notes / cut.READERS).unlink()


def no_list(_monkeypatch: pytest.MonkeyPatch, host: Host) -> None:
    (host.notes / cut.READERS).write_text("# Readers\n\n## needed\n\nVIX.INDX\n")


def needs_another(_monkeypatch: pytest.MonkeyPatch, host: Host) -> None:
    (host.notes / cut.READERS).write_text(note("VIX.INDX", "MOVE.INDX"))


@pytest.mark.parametrize(
    ("prepare", "message"),
    [
        (minutes_loading, "1 weeks of minute history are still to load"),
        (prices_failed, "the cutover 'prices' of 20260101T000000Z says FAIL"),
        (no_note, "195-index-readers.md is missing"),
        (no_list, "no code block under a heading 'needed'"),
        (needs_another, "needed, but without a source: MOVE.INDX"),
    ],
)
def test_it_refuses_before_it_touches_anything(
    conn: Conn,
    host: Host,
    monkeypatch: pytest.MonkeyPatch,
    prepare: Callable[[pytest.MonkeyPatch, Host], None],
    message: str,
) -> None:
    prepare(monkeypatch, host)
    before = state(conn)
    assert cut.main([TAG]) == 1
    assert message in host.report("indexes")
    assert host.events == ["check"]
    assert state(conn) == before
    assert not host.backups.exists()


def test_it_refuses_beside_another_caller_of_polygon(
    conn: Conn, session_migrated_db: str, host: Host
) -> None:
    before = state(conn)
    with psycopg.connect(session_migrated_db) as other:
        other.execute("SELECT pg_advisory_lock(%s)", (POLYGON_LOCK_KEY,))
        assert cut.main([TAG]) == 1
    assert "another process is calling Polygon" in host.report("indexes")
    assert state(conn) == before


def test_a_list_may_be_empty(host: Host) -> None:
    (host.notes / cut.READERS).write_text(note())
    assert cut.needed_indexes() == []


def test_the_note_in_the_repository_is_readable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from manta_trading.data.acquisition.index_bars.sources import index_sources

    notes = Path(__file__).parents[2] / "project-documents/user/notes"
    monkeypatch.setattr(common, "NOTES_DIR", notes)
    needed = cut.needed_indexes()
    assert "VIX.INDX" in needed
    assert not set(needed) - set(index_sources())


def test_a_dry_run_counts_and_writes_nothing(
    conn: Conn, host: Host, capsys: pytest.CaptureFixture[str]
) -> None:
    before = state(conn), files(host), set(host.active)
    assert cut.main(["--dry-run"]) == 0
    assert f"{len(KEPT)} indexes stay, 2 end" in capsys.readouterr().out
    assert (state(conn), files(host), host.active) == before
    assert host.events == []
