"""The ``minute volume vs daily`` row of ``mt data health`` (slice 178)."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest
from minute_volume_support import load_market

from manta_trading.cli.commands import health_minute_volume as mod
from manta_trading.cli.commands.health import HealthCheck, render_lines, verdict_line
from manta_trading.cli.commands.health_minute_volume import (
    MINUTE_VOLUME_CHECK,
    check_minute_volume,
    gather_minute_volume,
)
from manta_trading.cli.commands.minute_session_mass import TradingSessionBounds
from manta_trading.data.adjustment.k_factor import compute_k_factor
from manta_trading.data.quality.minute_volume import (
    SessionVerdict,
    SessionWindowError,
    SymbolVolume,
    VolumeStatus,
    judge_session_volume,
)

DAY = date(2026, 12, 8)
NOW = datetime(2026, 12, 9, 17, tzinfo=UTC)
SESSION = TradingSessionBounds(
    session_open_utc=datetime(2026, 12, 8, 14, 30, tzinfo=UTC),
    session_close_utc=datetime(2026, 12, 8, 21, tzinfo=UTC),
)


def _verdict(status: VolumeStatus) -> SessionVerdict:
    return SessionVerdict(status, 1000, 200, 100, 7, Decimal("1.004"))


@pytest.mark.parametrize(
    ("verdict", "word", "detail", "last_line"),
    [
        (
            SessionVerdict(VolumeStatus.NO_DAILY_BARS),
            "FAIL",
            "2026-12-08: no daily bars to compare with",
            "UNHEALTHY: 1 of 2 checks failing",
        ),
        (
            SessionVerdict(VolumeStatus.NO_MINUTE_BARS),
            "INFO",
            "2026-12-08: no minute bars to compare: equity minutes are parked, or "
            "the pass did not collect (see minute session mass)",
            "healthy",
        ),
        (
            SessionVerdict(VolumeStatus.TOO_FEW_SYMBOLS, 499, 3, 1, 12, Decimal(1)),
            "FAIL",
            "2026-12-08: too few symbols to judge: 499 liquid symbols with minute "
            "bars (needs 500); 12 more without bars",
            "UNHEALTHY: 1 of 2 checks failing",
        ),
        (
            _verdict(VolumeStatus.OUT_OF_BAND),
            "FAIL",
            "2026-12-08: 30.0% of 1,000 liquid symbols off daily volume by more "
            "than 5% (limit 25%); 200 above, 100 below; median 1.00; 7 more "
            "without bars",
            "UNHEALTHY: 1 of 2 checks failing",
        ),
        (
            SessionVerdict(VolumeStatus.IN_BAND, 1000, 20, 10, 7, Decimal("1.004")),
            "OK",
            "2026-12-08: 3.0% of 1,000 liquid symbols off daily volume by more "
            "than 5% (limit 25%); 20 above, 10 below; median 1.00; 7 more "
            "without bars",
            "healthy",
        ),
    ],
)
def test_each_state(
    verdict: SessionVerdict, word: str, detail: str, last_line: str
) -> None:
    check = check_minute_volume(DAY, verdict)
    assert check.detail == detail
    (line,) = render_lines([check])
    assert line == f"{word:<4} {MINUTE_VOLUME_CHECK}  {detail}"
    assert verdict_line([check, HealthCheck("other", True, "")]) == last_line


@pytest.mark.parametrize(
    ("session", "line"),
    [
        (
            date(2026, 12, 4),
            "OK   minute volume vs daily  2026-12-04: 8.1% of 2,247 liquid symbols "
            "off daily volume by more than 5% (limit 25%); 152 above, 29 below; "
            "median 1.00; 36 more without bars",
        ),
        (
            date(2026, 12, 8),
            "FAIL minute volume vs daily  2026-12-08: 95.3% of 2,277 liquid symbols "
            "off daily volume by more than 5% (limit 25%); 49 above, 2,122 below; "
            "median 0.66; 41 more without bars",
        ),
    ],
)
def test_the_designs_example_lines(session: date, line: str) -> None:
    volumes = [
        SymbolVolume(
            r.symbol,
            r.minute_volume,
            r.daily_volume * compute_k_factor(r.symbol, session, r.splits, [], {}),
        )
        for r in load_market(session)
    ]
    check = check_minute_volume(session, judge_session_volume(volumes))
    assert render_lines([check]) == [line]


def test_no_judged_session_fails_without_a_read() -> None:
    conn = MagicMock()
    check = gather_minute_volume(conn, None, now=NOW)
    assert (check.ok, check.counted) == (False, True)
    assert check.detail == "no completed session to judge"
    conn.execute.assert_not_called()


def test_a_missing_calendar_bound_fails_the_row_only() -> None:
    error = SessionWindowError("session 2026-12-08: extended close is missing")
    with patch.object(mod, "read_session_windows", side_effect=error):
        check = gather_minute_volume(MagicMock(), SESSION, now=NOW)
    assert (check.ok, check.counted, check.detail) == (False, True, str(error))


def test_a_missing_calendar_row_fails_the_row_only() -> None:
    with patch.object(mod, "read_session_windows", return_value=[]):
        check = gather_minute_volume(MagicMock(), SESSION, now=NOW)
    assert not check.ok
    assert check.detail == "session 2026-12-08: no trading_sessions row"


def test_reads_the_sessions_et_date_with_splits_up_to_now() -> None:
    window = MagicMock()
    with (
        patch.object(mod, "read_session_windows", return_value=[window]) as windows,
        patch.object(mod, "read_symbol_volumes", return_value=[]) as volumes,
    ):
        check = gather_minute_volume(MagicMock(), SESSION, now=NOW)
    assert windows.call_args.args[1:] == (DAY, DAY)
    assert volumes.call_args.args[1] is window
    assert volumes.call_args.kwargs == {"today": date(2026, 12, 9)}
    assert check.detail == "2026-12-08: no daily bars to compare with"
