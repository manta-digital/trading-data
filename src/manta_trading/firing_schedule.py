"""When each recurring pass fires — the one place that turns cadence into
instants.

:class:`FiringSchedule` holds a pass's times of day, :func:`next_firing_at`
searches it, and :func:`schedule_for` is the single place each kind's cadence is
assembled. The overview, the health checks and the minute loader all read it. The
times themselves live in ``constants.py`` beside the assertion that they match the
shipped timer units.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime, time, timedelta

from manta_trading.constants import (
    ACCOUNTING_PASS_FIRING_TIMES_UTC,
    DAILY_PASS_FIRING_TIMES_UTC,
    HEALTH_FIRING_MINUTE,
    KALSHI_PASS_FIRING_MINUTE,
    MINUTE_PASS_FIRING_TIMES_UTC,
)
from manta_trading.data.acquisition.pass_runs import PassKind


@dataclass(frozen=True)
class FiringSchedule:
    """When one pass fires: its times of day, the same every day.

    ``is_manual`` marks a pass that has no timer at all (slice 234 TD1). It is
    set only by :meth:`manual`, so an empty schedule built by mistake stays an
    error in :func:`next_firing_at` rather than reading as "manual". Callers
    check it before asking for a next firing.
    """

    times_utc: tuple[time, ...]
    is_manual: bool = field(default=False, kw_only=True)

    def __post_init__(self) -> None:
        if self.is_manual and self.times_utc:
            raise ValueError("a manual schedule has no firing times")

    @classmethod
    def manual(cls) -> FiringSchedule:
        """No timer: the pass runs only when an operator starts it."""
        return cls((), is_manual=True)

    @classmethod
    def hourly(cls, minute: int) -> FiringSchedule:
        """Every hour at ``minute`` past — the Kalshi and health cadence."""
        return cls(tuple(time(hour, minute) for hour in range(24)))

    def describe(self) -> str:
        """One line for the overview's cadence column."""
        if self.is_manual:
            return "manual (no timer)"
        if self._is_hourly():
            return f"hourly :{self.times_utc[0].minute:02d}"
        return ", ".join(f"{t:%H:%M}" for t in sorted(self.times_utc))

    def _is_hourly(self) -> bool:
        """True when this fires every hour at one fixed minute past."""
        if len(self.times_utc) != 24:
            return False
        minutes = {t.minute for t in self.times_utc}
        hours = {t.hour for t in self.times_utc}
        return len(minutes) == 1 and hours == set(range(24))


def next_firing_at(after: datetime, schedule: FiringSchedule) -> datetime:
    """The first firing at or after ``after`` (an aware UTC instant).

    Raises when the schedule never fires — an empty time list or a manual
    schedule. Callers check ``is_manual`` first.
    """
    if after.tzinfo is None:
        raise ValueError("next_firing_at needs an aware datetime")
    for day in (after.date(), after.date() + timedelta(days=1)):
        for firing in sorted(schedule.times_utc):
            candidate = datetime.combine(day, firing, tzinfo=UTC)
            if candidate >= after:
                return candidate
    raise RuntimeError("the schedule's time list is empty")


def schedule_for(kind: PassKind) -> FiringSchedule:
    """The cadence of one pass kind, assembled in exactly one place."""
    if kind is PassKind.MINUTE:
        return FiringSchedule(MINUTE_PASS_FIRING_TIMES_UTC)
    if kind in (PassKind.DAILY, PassKind.SYMBOLS):
        # The symbol-list update is the first step of the daily pass (slice 176).
        return FiringSchedule(DAILY_PASS_FIRING_TIMES_UTC)
    if kind is PassKind.KALSHI:
        return FiringSchedule.hourly(KALSHI_PASS_FIRING_MINUTE)
    if kind is PassKind.HEALTH:
        return FiringSchedule.hourly(HEALTH_FIRING_MINUTE)
    if kind is PassKind.ACCOUNTING:
        return FiringSchedule(ACCOUNTING_PASS_FIRING_TIMES_UTC)
    if kind is PassKind.TICK:
        return FiringSchedule.manual()
    # Not reachable while the branches above are exhaustive; a new PassKind
    # member lands here loudly rather than acquiring a silent default.
    raise AssertionError(f"no firing schedule defined for pass kind {kind!r}")
