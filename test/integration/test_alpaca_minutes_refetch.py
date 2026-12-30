"""Rebuilding one symbol's published sessions, as the application role (180 D11)."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any

import psycopg
import pytest
from alpaca_minutes_support import (
    FakeTradesClient,
    add_daily_bar,
    add_instrument,
    add_minute_bar,
    compress_minutes,
    emptied_database,
    fixture_trades,
    staged_bar_counts,
    staged_results,
)
from typer.testing import CliRunner, Result

from manta_trading.cli.app import app
from manta_trading.cli.commands import _minute_pull
from manta_trading.data.acquisition.alpaca_minutes import rebuild
from manta_trading.data.acquisition.alpaca_minutes.rebuild import (
    RebuildRefusedError,
    SymbolRebuild,
    run_minute_refetch,
)
from manta_trading.data.historical_minute.alpaca_trades import AlpacaPullStoppedError
from manta_trading.data.quality.minute_volume import (
    SessionWindow,
    read_session_windows,
)
from manta_trading.market.schema.minute_rollup_refresh_sql import REFRESH_PROCEDURE

NOW = datetime(2026, 12, 10, 1, 25, tzinfo=UTC)
FRIDAY, MONDAY, TUESDAY, WEDNESDAY = (date(2026, 12, day) for day in (4, 7, 8, 9))
PUBLISHED = datetime(2026, 12, 9, 2, tzinfo=UTC)

ASKED, OTHER = "AAA", "BBB"
STORED, TRADED = 100, 700
"""The volume of a bar before a rebuild and after it."""


@pytest.fixture
def admin(provisioned_roles: tuple[str, str]) -> Iterator[psycopg.Connection[Any]]:
    yield from emptied_database(provisioned_roles[0])


def window_of(conn: psycopg.Connection[Any], session: date) -> SessionWindow:
    [window] = read_session_windows(conn, session, session)
    return window


def publish(
    conn: psycopg.Connection[Any], session: date, status: str = "loaded"
) -> SessionWindow:
    """A stored bar of each symbol and the session's ledger row, refreshed."""
    window = window_of(conn, session)
    for symbol in (ASKED, OTHER):
        for when in (window.open, window.close):
            add_minute_bar(conn, symbol, when, volume=STORED, provider="alpaca")
    conn.execute(
        "INSERT INTO minute_session_loads VALUES"
        " (%s, %s, 'alpaca', %s, %s, 2, 0, 4, 0.5, 0.25, %s, now())",
        (session, status, window.start, window.end, PUBLISHED),
    )
    return window


def make_client(
    conn: psycopg.Connection[Any], *sessions: date, price: int = 10
) -> FakeTradesClient:
    """One trade of each symbol at each session's open."""
    template = replace(fixture_trades()["UG"][0], exchange="N")
    trades = [
        replace(
            template,
            time=window_of(conn, session).open,
            price=Decimal(price),
            size=TRADED,
        )
        for session in sessions
    ]
    return FakeTradesClient({ASKED: trades, OTHER: trades})


def bars(conn: psycopg.Connection[Any], symbol: str) -> list[tuple[datetime, int]]:
    return conn.execute(
        "SELECT time, volume FROM minute_ohlcv WHERE symbol = %s ORDER BY time",
        (symbol,),
    ).fetchall()


def ledger(conn: psycopg.Connection[Any]) -> dict[date, tuple[Any, ...]]:
    """What each row says of its load, and whether its rollups have to be refreshed."""
    return {
        row[0]: tuple(row[1:])
        for row in conn.execute(
            "SELECT session_date, status, symbols, symbols_kept, bars,"
            " out_of_band_before, out_of_band_after, published_at > %s,"
            " rollups_refreshed_at IS NULL FROM minute_session_loads",
            (PUBLISHED,),
        )
    }


def test_a_loaded_session(
    admin: psycopg.Connection[Any], app_conn: psycopg.Connection[Any]
) -> None:
    for symbol in (ASKED, OTHER):
        add_instrument(admin, symbol)
    monday, tuesday = (publish(admin, session) for session in (MONDAY, TUESDAY))
    # The first minute of the next session's window is not this session's.
    add_minute_bar(admin, ASKED, tuesday.end, volume=STORED, provider="alpaca")
    admin.execute(
        "INSERT INTO data_gaps VALUES (%s, 'minute', %s, %s, 'UNKNOWN', NULL, 0)",
        (ASKED, monday.open, tuesday.close),
    )
    compress_minutes(admin)
    others = bars(admin, OTHER)
    client = make_client(admin, MONDAY, TUESDAY)

    report = run_minute_refetch(
        app_conn, client, ASKED, first=TUESDAY, last=TUESDAY, now=NOW
    )

    assert report.sessions == {TUESDAY: SymbolRebuild.REBUILT}
    assert (report.requests, client.asked) == (1, [(ASKED,)])
    assert bars(admin, ASKED) == [
        (monday.open, STORED),
        (monday.close, STORED),
        (tuesday.open, TRADED),
        (tuesday.end, STORED),
    ]
    assert bars(admin, OTHER) == others
    assert staged_results(admin, TUESDAY) == {}
    assert staged_bar_counts(admin, TUESDAY) == {}
    figures = ("loaded", 2, 0, 4, 0.5, 0.25)
    assert ledger(admin) == {
        MONDAY: (*figures, False, False),
        TUESDAY: (*figures, True, True),
    }
    gaps = admin.execute("SELECT gap_start, gap_end FROM data_gaps").fetchall()
    assert gaps == [(monday.open, monday.close)]


def test_the_rollups_match_after_the_job(migrated_db: str) -> None:
    with psycopg.connect(migrated_db, autocommit=True) as conn:
        for symbol in (ASKED, OTHER):
            add_instrument(conn, symbol)
        publish(conn, TUESDAY)
        conn.execute("UPDATE minute_session_loads SET rollups_refreshed_at = NULL")

        def refresh() -> dict[str, int]:
            row = conn.execute(
                "SELECT job_id FROM timescaledb_information.jobs WHERE proc_name = %s",
                (REFRESH_PROCEDURE,),
            ).fetchone()
            assert row is not None
            conn.execute(f"CALL run_job({int(row[0])})")  # type: ignore[call-overload]
            return dict(
                conn.execute(
                    "SELECT symbol, sum(volume)::int FROM minute_hourly_ohlcv"
                    " GROUP BY symbol"
                ).fetchall()
            )

        assert refresh() == {ASKED: 2 * STORED, OTHER: 2 * STORED}
        client = make_client(conn, TUESDAY)
        run_minute_refetch(conn, client, ASKED, first=TUESDAY, now=NOW - timedelta(1))
        assert refresh() == {ASKED: TRADED, OTHER: 2 * STORED}


@pytest.mark.parametrize(
    ("first", "last", "message"),
    [
        (date(2023, 6, 16), date(2023, 6, 16), "2023-06-16: .*2023-06-20"),
        (FRIDAY, FRIDAY, "2026-12-04: kept the bars it had"),
        (WEDNESDAY, None, "2026-12-09: not loaded from Alpaca yet"),
        (FRIDAY, WEDNESDAY, "2026-12-04: kept .*; 2026-12-09: not loaded"),
        (None, FRIDAY, r"2023-06-20, 2023-06-21, .* and \d+ more: not loaded"),
        (date(2026, 12, 5), date(2026, 12, 6), "no session between these dates"),
    ],
)
def test_what_is_refused(
    admin: psycopg.Connection[Any],
    app_conn: psycopg.Connection[Any],
    first: date | None,
    last: date | None,
    message: str,
) -> None:
    add_instrument(admin, ASKED)
    publish(admin, FRIDAY, "kept")
    for session in (MONDAY, TUESDAY):
        publish(admin, session)
    client = make_client(admin, FRIDAY, MONDAY, TUESDAY, WEDNESDAY)
    before = bars(admin, ASKED), ledger(admin)

    with pytest.raises(RebuildRefusedError, match=message):
        run_minute_refetch(app_conn, client, ASKED, first=first, last=last, now=NOW)

    assert client.requests == 0
    assert (bars(admin, ASKED), ledger(admin)) == before


def test_a_symbol_without_minute_bars(
    admin: psycopg.Connection[Any], app_conn: psycopg.Connection[Any]
) -> None:
    publish(admin, TUESDAY)
    client = make_client(admin, TUESDAY)
    with pytest.raises(RebuildRefusedError, match="AAA is not a symbol"):
        run_minute_refetch(app_conn, client, ASKED, now=NOW)
    assert client.requests == 0


def test_without_dates(
    admin: psycopg.Connection[Any], app_conn: psycopg.Connection[Any]
) -> None:
    add_instrument(admin, ASKED)
    client = make_client(admin, FRIDAY, MONDAY, TUESDAY, WEDNESDAY)
    publish(admin, FRIDAY, "kept")
    with pytest.raises(RebuildRefusedError, match="no session has been loaded"):
        run_minute_refetch(app_conn, client, ASKED, now=NOW)
    assert client.requests == 0

    for session in (MONDAY, TUESDAY):
        publish(admin, session)
    report = run_minute_refetch(app_conn, client, ASKED, now=NOW)

    assert list(report.sessions) == [TUESDAY, MONDAY]
    assert report.count(SymbolRebuild.REBUILT) == report.requests == 2


class Killed(BaseException):
    """The process ends."""


@pytest.mark.parametrize("ends", ["fetch", "publish"])
def test_a_process_that_ends(
    admin: psycopg.Connection[Any],
    app_conn: psycopg.Connection[Any],
    monkeypatch: pytest.MonkeyPatch,
    ends: str,
) -> None:
    """The newest session is done, the next one is as before."""
    add_instrument(admin, ASKED)
    windows = [publish(admin, session) for session in (MONDAY, TUESDAY)]
    client = make_client(admin, MONDAY, TUESDAY)
    before = bars(admin, ASKED)[:2]

    def end_at_the_second(real: Callable[..., Any]) -> Callable[..., Any]:
        calls: list[object] = []

        def step(*args: Any, **kwargs: Any) -> Any:
            calls.append(args)
            if len(calls) == 2:
                raise Killed
            return real(*args, **kwargs)

        return step

    name = {"fetch": "publish_symbol", "publish": "delete_bars"}[ends]
    monkeypatch.setattr(rebuild, name, end_at_the_second(getattr(rebuild, name)))
    with pytest.raises(Killed):
        run_minute_refetch(app_conn, client, ASKED, now=NOW)

    assert client.requests == 2
    assert bars(admin, ASKED) == [*before, (windows[1].open, TRADED)]
    assert staged_results(admin, MONDAY) == staged_bar_counts(admin, MONDAY) == {}


def test_a_stop_request(
    admin: psycopg.Connection[Any], app_conn: psycopg.Connection[Any]
) -> None:
    add_instrument(admin, ASKED)
    publish(admin, TUESDAY)
    before = bars(admin, ASKED)
    with pytest.raises(AlpacaPullStoppedError):
        run_minute_refetch(
            app_conn,
            make_client(admin, TUESDAY),
            ASKED,
            now=NOW,
            should_continue=lambda: False,
        )
    assert bars(admin, ASKED) == before


@pytest.mark.parametrize(
    ("price", "daily", "result"),
    [
        (10, True, SymbolRebuild.REBUILT),
        (14, True, SymbolRebuild.OTHER_COMPANY),
        (10, False, SymbolRebuild.OTHER_COMPANY),
    ],
)
def test_a_session_of_the_history(
    admin: psycopg.Connection[Any],
    app_conn: psycopg.Connection[Any],
    price: int,
    daily: bool,
    result: SymbolRebuild,
) -> None:
    add_instrument(admin, ASKED)
    window = publish(admin, FRIDAY, "replaced")
    if daily:
        add_daily_bar(admin, ASKED, FRIDAY)
    before = bars(admin, ASKED), ledger(admin)

    report = run_minute_refetch(
        app_conn, make_client(admin, FRIDAY, price=price), ASKED, now=NOW
    )

    assert report.sessions == {FRIDAY: result}
    if result is SymbolRebuild.REBUILT:
        assert bars(admin, ASKED) == [(window.open, TRADED)]
        assert ledger(admin)[FRIDAY][-2:] == (True, True)
    else:
        assert (bars(admin, ASKED), ledger(admin)) == before
    assert staged_results(admin, FRIDAY) == {}


def test_no_trades(
    admin: psycopg.Connection[Any], app_conn: psycopg.Connection[Any]
) -> None:
    """A ticker that is no longer listed keeps its past."""
    add_instrument(admin, ASKED, delisted=WEDNESDAY)
    publish(admin, TUESDAY)
    before = bars(admin, ASKED), ledger(admin)
    client = FakeTradesClient({}, refused=frozenset({ASKED}))

    report = run_minute_refetch(app_conn, client, ASKED, now=NOW)

    assert report.sessions == {TUESDAY: SymbolRebuild.NO_BARS}
    assert (bars(admin, ASKED), ledger(admin)) == before


def test_the_pull_command(
    admin: psycopg.Connection[Any],
    provisioned_roles: tuple[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for symbol in (ASKED, OTHER):
        add_instrument(admin, symbol)
    window = publish(admin, TUESDAY)
    client = make_client(admin, TUESDAY)
    monkeypatch.setenv("MT_TIMESCALE_DB_URL", provisioned_roles[0])
    monkeypatch.setattr(_minute_pull, "build_trades_client", lambda *_: client)

    def pull(day: date, *more: str) -> Result:
        dates = ["--start", str(day), "--end", str(day)]
        command = ["data", "pull", "1m", "--symbol", ASKED, *dates, *more]
        return CliRunner().invoke(app, command)

    preview = pull(TUESDAY, "--dry-run")
    assert "rebuild 1 session(s), 2026-12-08 to 2026-12-08" in preview.output
    for refused in (pull(FRIDAY), pull(FRIDAY, "--dry-run")):
        assert refused.exit_code == 1
        assert "2026-12-04: not loaded from Alpaca yet" in refused.output
    assert client.requests == 0

    done = pull(TUESDAY, "--json")
    assert done.exit_code == 0, done.output
    assert '"success": 1' in done.output
    assert bars(admin, ASKED) == [(window.open, TRADED)]
