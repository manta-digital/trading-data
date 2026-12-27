"""What the cutover to Alpaca's minutes reads from the database (slice 180): two
loaded sessions, one replaced, each check passing and failing."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from typing import Any

import psycopg
import pytest
from alpaca_minutes_support import add_daily_bar, add_instrument, add_minute_bar
from script_loader import load_script

from manta_trading.constants import (
    GRANULARITY_SOURCE,
    Granularity,
    OffTape,
)
from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    SessionLoad,
    SessionLoadStatus,
    write_session_load,
)
from manta_trading.data.quality import minute_volume
from manta_trading.data.quality.minute_volume import (
    SessionWindow,
    read_session_windows,
)

checks: Any = load_script("cutover_180_checks")
wait: Any = load_script("cutover_180_wait")

MONDAY, TUESDAY = date(2026, 12, 7), date(2026, 12, 8)
REPLACED, LEFT = date(2026, 12, 3), date(2026, 12, 4)
SYMBOLS = ("AAA", "BBB", "CCC")
MINUTE = timedelta(minutes=1)
BEFORE_COLLECTED = datetime(2026, 12, 9, 15, 34, tzinfo=UTC)
"""Tuesday's session is loaded, but its daily volume is not final yet."""
COLLECTED = datetime(2026, 12, 9, 15, 35, tzinfo=UTC)

Conn = psycopg.Connection[Any]


@pytest.fixture(autouse=True)
def few_symbols_suffice(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(minute_volume, "MINUTE_VOLUME_MIN_SYMBOLS", 3)


def _window(conn: Conn, session: date) -> SessionWindow:
    (window,) = read_session_windows(conn, session, session)
    return window


def _publish(conn: Conn, session: date, status: SessionLoadStatus) -> None:
    window = _window(conn, session)
    for symbol in SYMBOLS:
        add_daily_bar(conn, symbol, session, volume=1_000_000)
        for when, volume in ((window.open, 400_000), (window.close, 600_000)):
            add_minute_bar(conn, symbol, when, volume=volume, provider="alpaca")
        # A minute without a price that counts, and without volume.
        add_minute_bar(
            conn,
            symbol,
            window.open + MINUTE,
            volume=0,
            provider="alpaca",
            off_tape=int(OffTape.ALL),
        )
    load = SessionLoad(
        session, status, "alpaca", window.start, window.end, len(SYMBOLS), 0, 9
    )
    write_session_load(conn, load)


def _refresh(conn: Conn) -> None:
    conn.execute(
        "CALL refresh_continuous_aggregate(%s, '2026-12-02', '2026-12-10')",
        (GRANULARITY_SOURCE[Granularity.H1],),
    )


@pytest.fixture(scope="module")
def loaded_db(module_migrated_db: str) -> str:
    with psycopg.connect(module_migrated_db, autocommit=True) as conn:
        for symbol in SYMBOLS:
            add_instrument(conn, symbol)
        _publish(conn, MONDAY, SessionLoadStatus.LOADED)
        _publish(conn, TUESDAY, SessionLoadStatus.LOADED)
        _publish(conn, REPLACED, SessionLoadStatus.REPLACED)
        # What may stay: the last minute of 2026-12-04 of a symbol delisted since.
        start = _window(conn, MONDAY).start
        add_minute_bar(conn, "GONE", start, provider="eodhd")
        _refresh(conn)
    return module_migrated_db


@pytest.fixture
def conn(loaded_db: str) -> Iterator[Conn]:
    """Every change of a test is undone."""
    with psycopg.connect(loaded_db) as conn:
        conn.execute("SET TIME ZONE 'UTC'")
        yield conn
        conn.rollback()


# -- loads ---------------------------------------------------------------------


def test_loaded_sessions_pass(conn: Conn) -> None:
    detail = checks.check_loads(conn, COLLECTED)
    assert detail == "2 sessions loaded, 2026-12-07 to 2026-12-08"


def test_a_session_that_is_due_and_not_loaded_fails(conn: Conn) -> None:
    with pytest.raises(checks.CheckFailed, match="^2026-12-09 is not loaded$"):
        checks.check_loads(conn, COLLECTED + timedelta(days=1))


def test_without_a_loaded_session_it_fails(conn: Conn) -> None:
    conn.execute("DELETE FROM minute_session_loads")
    with pytest.raises(checks.CheckFailed, match="no session is loaded"):
        checks.check_loads(conn, datetime(2026, 12, 7, tzinfo=UTC))


def test_a_loaded_session_without_its_bars_fails(conn: Conn) -> None:
    window = _window(conn, TUESDAY)
    conn.execute(
        "DELETE FROM minute_ohlcv WHERE time >= %s AND time < %s",
        (window.start, window.end),
    )
    with pytest.raises(checks.CheckFailed, match="2026-12-08 has no bar from alpaca"):
        checks.check_loads(conn, COLLECTED)


@pytest.mark.parametrize(("minutes", "ok"), [(0, True), (1, False)])
def test_only_the_first_minute_may_hold_another_provider(
    conn: Conn, minutes: int, ok: bool
) -> None:
    when = _window(conn, TUESDAY).start + minutes * MINUTE
    add_minute_bar(conn, "OLD", when, provider="eodhd")
    if ok:
        checks.check_loads(conn, COLLECTED)
    else:
        with pytest.raises(checks.CheckFailed, match="bars of another provider"):
            checks.check_loads(conn, COLLECTED)


# -- gap rows ------------------------------------------------------------------


@pytest.mark.parametrize(
    ("symbol", "session", "ok"),
    [
        ("NONE", TUESDAY, True),  # no trades: the row stays
        ("GONE", MONDAY, True),  # only the other provider's last bar
        ("AAA", REPLACED, True),  # not a loaded session
        ("AAA", TUESDAY, False),
    ],
)
def test_a_gap_row_over_bars_fails(
    conn: Conn, symbol: str, session: date, ok: bool
) -> None:
    window = _window(conn, session)
    conn.execute(
        "INSERT INTO data_gaps VALUES (%s, 'minute', %s, %s, 'UNKNOWN', NULL, 0)",
        (symbol, window.open, window.close),
    )
    if ok:
        assert "2 loaded sessions" in checks.check_gap_rows(conn)
    else:
        with pytest.raises(checks.CheckFailed, match="2026-12-08: AAA$"):
            checks.check_gap_rows(conn)


# -- volume --------------------------------------------------------------------


def test_sessions_with_final_daily_volume_are_judged(conn: Conn) -> None:
    assert "2 sessions in band" in checks.check_volume(conn, COLLECTED)
    # Tuesday's volume is wrong, but not final either.
    conn.execute(
        "UPDATE daily_ohlcv SET volume = 9000000 WHERE time = '2026-12-08 00:00+00'"
    )
    assert "1 sessions in band" in checks.check_volume(conn, BEFORE_COLLECTED)
    with pytest.raises(checks.CheckFailed, match="1 of 2: FAIL 2026-12-08"):
        checks.check_volume(conn, COLLECTED)


def test_no_final_volume_at_all_fails(conn: Conn) -> None:
    with pytest.raises(checks.CheckFailed, match="no loaded session has its final"):
        checks.check_volume(conn, datetime(2026, 12, 8, 2, tzinfo=UTC))


def test_the_hourly_rollup_is_compared_with_the_minutes(conn: Conn) -> None:
    detail = checks.check_hourly_volume(conn)
    assert detail == "2026-12-08: 3 symbols have the volume of their minutes"
    window = _window(conn, TUESDAY)
    add_minute_bar(conn, "BBB", window.open + 2 * MINUTE, provider="alpaca")
    add_minute_bar(conn, "DDD", window.open, provider="alpaca")
    with pytest.raises(checks.CheckFailed, match="2 of 4 symbols differ: BBB, DDD"):
        checks.check_hourly_volume(conn)


# -- the wait ------------------------------------------------------------------


def _pass_run(conn: Conn, outcome: str, ended: datetime) -> None:
    conn.execute(
        "INSERT INTO pass_runs (run_id, pass, hostname, pid, started_at, ended_at,"
        " outcome, detail) VALUES (gen_random_uuid(), 'minute', 'h', 1, %s, %s, %s,"
        " 'why')",
        (ended - MINUTE, ended, outcome),
    )


def test_the_progress_is_read_until_nothing_is_left(conn: Conn) -> None:
    assert wait.first_history_week(conn) == [REPLACED, LEFT]
    progress = wait.read_progress(conn, COLLECTED + timedelta(days=1))
    assert (progress.due, progress.week, progress.unrefreshed) == (1, 1, 3)
    assert (progress.listed, progress.staged, progress.refreshed) == (3, 0, 0)

    conn.execute("UPDATE minute_session_loads SET rollups_refreshed_at = now()")
    conn.execute(
        "INSERT INTO minute_stage_symbols VALUES ('2026-12-04', 1, 'A', 'bars')"
    )
    progress = wait.read_progress(conn, COLLECTED)
    assert (progress.due, progress.week, progress.unrefreshed) == (0, 1, 0)
    assert progress.mark == (3, 1, 3)
    assert not progress.done

    _load_kept(conn, LEFT)
    # Older history that is not refreshed yet is not waited for.
    _load_kept(conn, date(2026, 12, 2), SessionLoadStatus.REPLACED)
    assert wait.read_progress(conn, COLLECTED).done


def _load_kept(
    conn: Conn, session: date, status: SessionLoadStatus = SessionLoadStatus.KEPT
) -> None:
    window = _window(conn, session)
    write_session_load(
        conn, SessionLoad(session, status, "alpaca", window.start, window.end, 3, 3, 0)
    )


def test_only_the_newest_pass_counts_as_failed(conn: Conn) -> None:
    assert wait.read_progress(conn, COLLECTED).failed_at is None
    _pass_run(conn, "FAILED", COLLECTED)
    progress = wait.read_progress(conn, COLLECTED)
    assert (progress.failed_at, progress.failure) == (COLLECTED, "why")
    _pass_run(conn, "COMPLETE", COLLECTED + timedelta(hours=1))
    assert wait.read_progress(conn, COLLECTED).failed_at is None
