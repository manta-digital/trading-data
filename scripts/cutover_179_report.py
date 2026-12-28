"""The reports of the minute restore's cutover (slice 179).

:func:`judge_sessions` applies the rule of ``mt data minute-volume`` to every
session the restored history and the calendar share. The other functions are pure
and return text.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Any, Protocol

import psycopg
from minute_restore import LAST_SESSION

from manta_trading.cli.commands.health_minute_volume import verdict_line
from manta_trading.constants import MINUTE_VOLUME_RATIO_MAX
from manta_trading.data.quality.minute_volume import (
    SessionVerdict,
    SessionWindowError,
    VolumeStatus,
    judge_session_volume,
    read_session_windows,
    read_symbol_volumes,
)

#: The calendar's first session; earlier bars have no session to be judged in.
FIRST_JUDGED = date(2020, 1, 2)


class ReportFailed(RuntimeError):
    """A session could not be read, so the report would have a hole."""


@dataclass(frozen=True)
class JudgedSession:
    session: date
    verdict: SessionVerdict

    @property
    def passed(self) -> bool:
        return self.verdict.status is VolumeStatus.IN_BAND


def judge_sessions(
    conn: psycopg.Connection[Any],
    *,
    today: date,
    first: date = FIRST_JUDGED,
    last: date = LAST_SESSION,
) -> list[JudgedSession]:
    """Every session dated ``first`` through ``last``, oldest first."""
    try:
        windows = read_session_windows(conn, first, last)
    except SessionWindowError as exc:
        raise ReportFailed(str(exc)) from exc
    if not windows:
        raise ReportFailed(f"the calendar holds no session from {first} to {last}")
    judged: list[JudgedSession] = []
    for window in windows:
        try:
            volumes = read_symbol_volumes(conn, window, today=today)
        except psycopg.Error as exc:
            raise ReportFailed(f"session {window.session}: {exc}") from exc
        judged.append(JudgedSession(window.session, judge_session_volume(volumes)))
    return judged


def _range(values: Sequence[Decimal], form: str) -> str:
    """Lowest to highest; a year without a judged session has neither."""
    if not values:
        return "none"
    return f"{min(values):{form}} to {max(values):{form}}"


def _year_row(year: int, sessions: Sequence[JudgedSession]) -> str:
    passed = sum(s.passed for s in sessions)
    # Only sessions with enough symbols: a ratio of three symbols says nothing.
    judged = [
        s.verdict
        for s in sessions
        if s.verdict.status in (VolumeStatus.IN_BAND, VolumeStatus.OUT_OF_BAND)
    ]
    medians = [v.median_ratio for v in judged if v.median_ratio is not None]
    shares = [v.out_of_band_share for v in judged]
    return (
        f"| {year} | {len(sessions)} | {passed} | {len(sessions) - passed} "
        f"| {_range(medians, '.2f')} | {_range(shares, '.1%')} |"
    )


def volume_summary(judged: Sequence[JudgedSession]) -> str:
    """The sessions by year, as Markdown; also the body of the issue comment."""
    years: defaultdict[int, list[JudgedSession]] = defaultdict(list)
    for session in judged:
        years[session.session.year].append(session)
    passed = sum(s.passed for s in judged)
    lines = [
        "Minute volume against daily volume after the restore of the minute history "
        f"(slice 179), sessions {judged[0].session} to {judged[-1].session}, judged "
        "by the rule of `mt data minute-volume`: "
        f"{passed:,} of {len(judged):,} sessions pass.",
        "",
        "The median ratio is minute volume over daily volume for the session's "
        "middle liquid symbol; 1 is right. Out of band is the share of liquid "
        f"symbols off by more than {MINUTE_VOLUME_RATIO_MAX - 1:.0%}.",
        "",
        "| Year | Sessions | Pass | Fail | Median ratio | Out of band |",
        "| --- | --- | --- | --- | --- | --- |",
        *(_year_row(year, sessions) for year, sessions in sorted(years.items())),
    ]
    return "\n".join(lines) + "\n"


def _front_matter(day: date) -> list[str]:
    return [
        "---",
        "docType: notes",
        "project: trading-data",
        f"dateCreated: {day:%Y%m%d}",
        f"dateUpdated: {day:%Y%m%d}",
        "status: complete",
        "---",
        "",
    ]


def volume_note(judged: Sequence[JudgedSession], day: date) -> str:
    """The summary, then one line per session."""
    lines = [
        *_front_matter(day),
        "# Minute volume of the restored sessions (slice 179)",
        "",
        volume_summary(judged),
        "## Sessions",
        "",
        "```",
        *(verdict_line(s.session, s.verdict) for s in judged),
        "```",
    ]
    return "\n".join(lines) + "\n"


class ReportedStep(Protocol):
    title: str
    outcome: str
    seen: list[str]


def cutover_note(
    ref: str,
    commit: str,
    ok: bool,
    steps: Iterable[ReportedStep],
    day: date,
    title: str = "Slice 179 cutover: the minute history restore",
) -> str:
    """Each step's outcome and what it noted: map counts, rows, measured times."""
    lines = [
        *_front_matter(day),
        f"# {title}",
        "",
        f"Release {ref} ({commit[:12] or 'not resolved'}): {'PASS' if ok else 'FAIL'}.",
        "",
        "## Steps",
        "",
    ]
    for step in steps:
        lines.append(f"- **{step.title}**: {step.outcome}")
        lines += [f"  - {text}" for text in step.seen]
    return "\n".join(lines) + "\n"
