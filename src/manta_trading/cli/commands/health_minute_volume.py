"""The ``minute volume vs daily`` row of ``mt data health`` (slice 178, D4).

Judges the session ``minute session mass`` judges, by the rule in
``data/quality/minute_volume.py``. A session with no minute bars at all is
informational: whether bars are there is ``minute session mass``'s question, so
the row starts judging on its own once the pass collects again.

:func:`verdict_line` is what ``mt data minute-volume`` prints for a session.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

import psycopg

from manta_trading.cli.commands.health import CheckSeverity, HealthCheck
from manta_trading.cli.commands.minute_session_mass import (
    NO_JUDGED_SESSION,
    TradingSessionBounds,
)
from manta_trading.constants import (
    HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT,
    MINUTE_VOLUME_MAX_OUT_OF_BAND,
    MINUTE_VOLUME_MIN_SYMBOLS,
    MINUTE_VOLUME_RATIO_MAX,
    OFF_TAPE_DAY_TZ,
)
from manta_trading.data.quality.minute_volume import (
    SessionVerdict,
    SessionWindowError,
    VolumeStatus,
    judge_session_volume,
    read_session_windows,
    read_symbol_volumes,
)

MINUTE_VOLUME_CHECK = "minute volume vs daily"

_PARKED = (
    "equity minutes are parked, or the pass did not collect (see minute session mass)"
)


def describe_verdict(session: date, verdict: SessionVerdict) -> str:
    """A verdict as one line of text, starting with the session's date."""
    match verdict.status:
        case VolumeStatus.NO_DAILY_BARS:
            return f"{session}: no daily bars to compare with"
        case VolumeStatus.NO_MINUTE_BARS:
            return f"{session}: no minute bars to compare"
        case VolumeStatus.TOO_FEW_SYMBOLS:
            return (
                f"{session}: too few symbols to judge: {verdict.with_bars:,} liquid "
                f"symbols with minute bars (needs {MINUTE_VOLUME_MIN_SYMBOLS:,}); "
                f"{verdict.without_bars:,} more without bars"
            )
        case VolumeStatus.OUT_OF_BAND | VolumeStatus.IN_BAND:
            return (
                f"{session}: {verdict.out_of_band_share:.1%} of "
                f"{verdict.with_bars:,} liquid symbols off daily volume by more "
                f"than {MINUTE_VOLUME_RATIO_MAX - 1:.0%} "
                f"(limit {MINUTE_VOLUME_MAX_OUT_OF_BAND:.0%}); "
                f"{verdict.above:,} above, {verdict.below:,} below; "
                f"median {verdict.median_ratio:.2f}; "
                f"{verdict.without_bars:,} more without bars"
            )


def verdict_line(session: date, verdict: SessionVerdict) -> str:
    """:func:`describe_verdict` after a label that says whether it passed."""
    label = "OK  " if verdict.status is VolumeStatus.IN_BAND else "FAIL"
    return f"{label} {describe_verdict(session, verdict)}"


def check_minute_volume(session: date, verdict: SessionVerdict) -> HealthCheck:
    """The row for one judged session."""
    detail = describe_verdict(session, verdict)
    if verdict.status is VolumeStatus.NO_MINUTE_BARS:
        return HealthCheck(
            MINUTE_VOLUME_CHECK,
            False,
            f"{detail}: {_PARKED}",
            CheckSeverity.INFORMATIONAL,
        )
    return HealthCheck(
        MINUTE_VOLUME_CHECK, verdict.status is VolumeStatus.IN_BAND, detail
    )


def _judge(conn: psycopg.Connection[Any], session: date, today: date) -> SessionVerdict:
    windows = read_session_windows(conn, session, session)
    if not windows:
        raise SessionWindowError(f"session {session}: no trading_sessions row")
    return judge_session_volume(read_symbol_volumes(conn, windows[0], today=today))


def gather_minute_volume(
    conn: psycopg.Connection[Any],
    session: TradingSessionBounds | None,
    *,
    now: datetime,
) -> HealthCheck:
    """Judge the session on ``gather``'s connection; ``None`` fails explicitly.

    The ``try`` wraps the savepoint, as in ``health_coverage``: a timeout has
    already rolled it back when the ``except`` runs, so later checks still run.
    """
    if session is None:
        return HealthCheck(MINUTE_VOLUME_CHECK, False, NO_JUDGED_SESSION)
    day = session.session_open_utc.astimezone(OFF_TAPE_DAY_TZ).date()
    try:
        with conn.transaction():
            conn.execute(
                "SET LOCAL statement_timeout = "
                f"'{HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT}'"
            )
            verdict = _judge(conn, day, now.date())
    except psycopg.errors.QueryCanceled:
        # A timeout is a failing row, never a pass; the rest of gather runs.
        return HealthCheck(
            MINUTE_VOLUME_CHECK,
            False,
            f"{day}: the check exceeded its "
            f"{HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT} statement timeout",
        )
    except SessionWindowError as exc:
        # One bad calendar row fails this row, not the whole health run.
        return HealthCheck(MINUTE_VOLUME_CHECK, False, str(exc))
    return check_minute_volume(day, verdict)


__all__ = [
    "MINUTE_VOLUME_CHECK",
    "check_minute_volume",
    "describe_verdict",
    "gather_minute_volume",
    "verdict_line",
]
