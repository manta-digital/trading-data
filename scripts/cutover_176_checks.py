"""The slice 176 cutover's pure checks: parse a report, judge a result.

No host, database or HTTP call lives here, so each check runs on text or on
plain values and the unit test can drive every pass and fail.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

from manta_trading.data.acquisition.pass_runs import PassRunOutcome

TICKER = "ANT"
TWIN = "ANT_old"
TICKER_NAME = "Anthropic, PBC Class A Common Stock"  # EODHD name, as served
TWIN_NAME = "Anteon International Corp"
TWIN_FIRST_DAY = "2002-03-12"
TWIN_LAST_DAY = "2006-06-08"
TICKER_PRICING_DAY = "2026-11-18"
"""EODHD serves the IPO pricing day as a flat, zero-volume bar."""
TICKER_FIRST_TRADED_DAY = "2026-11-19"
EXPECTED_SEPARATED = 135
SEPARATED_TOLERANCE = 15
"""EODHD records new reuses and the count was measured on 2026-12-14."""
ROLLUP_GRANULARITIES = ("1w", "1mo", "1q")

_COUNTS = re.compile(
    r"^added=(?P<added>\d+) delisted=(?P<delisted>\d+) relisted=(?P<relisted>\d+) "
    r"moved=(?P<moved>\d+) refused=(?P<refused>\d+) pending=(?P<pending>\d+)\s*$",
    re.MULTILINE,
)
_SEPARATED = re.compile(r"Reused tickers separated:\s+(?P<n>[\d,]+)")
_MOVE_LINE = re.compile(r"^\s+(?P<ticker>\S+)\s+-> (?P<twin>\S+)\s", re.MULTILINE)
_FAILURE_OUTCOMES = "|".join(
    o.value
    for o in PassRunOutcome
    if o not in (PassRunOutcome.COMPLETE, PassRunOutcome.COMPLETE_QUOTA)
)
_FAILURE_LINE = re.compile(rf"^\s+(?:{_FAILURE_OUTCOMES}): (?P<why>.+)$", re.MULTILINE)


class CheckFailed(RuntimeError):
    """A check did not hold; the message is what the report says."""


@dataclass(frozen=True)
class UpdateReport:
    """What the cutover reads out of ``mt data instruments update``'s output."""

    counts_line: str
    counts: dict[str, int]
    separated: int
    moves: frozenset[tuple[str, str]]
    failure: str | None = None
    exit_code: int = 0
    dry_run: bool = False


def parse_update_report(output: str, exit_code: int, *, dry_run: bool) -> UpdateReport:
    """Parse the update's printed report; fails when the counts line is absent."""
    # The report ends in its counts line: keep the last match.
    counts_match = next(reversed(list(_COUNTS.finditer(output))), None)
    if counts_match is None:
        raise CheckFailed(f"no counts line in the update's output: {output[-400:]!r}")
    separated = _SEPARATED.search(output)
    failure = _FAILURE_LINE.search(output)
    return UpdateReport(
        counts_line=counts_match.group(0).strip(),
        counts={key: int(value) for key, value in counts_match.groupdict().items()},
        separated=int(separated["n"].replace(",", "")) if separated else 0,
        moves=frozenset((m["ticker"], m["twin"]) for m in _MOVE_LINE.finditer(output)),
        failure=failure["why"] if failure else None,
        exit_code=exit_code,
        dry_run=dry_run,
    )


def check_ran(report: UpdateReport) -> None:
    """Exit 2 is the run lock; a refusal or failure is named by its message."""
    if report.exit_code == 2:
        raise CheckFailed("another symbol-list update holds the run lock")
    if report.failure:
        raise CheckFailed(f"the update did not run: {report.failure}")
    if report.exit_code not in (0, 1):
        raise CheckFailed(f"the update exited {report.exit_code}")


_MAY_HAVE_WRITTEN = frozenset(
    o.value
    for o in (PassRunOutcome.COMPLETE, PassRunOutcome.INCOMPLETE, PassRunOutcome.FAILED)
)


def apply_may_have_written(outcomes: Iterable[str]) -> bool:
    """Whether an earlier apply, given its ``symbols`` run outcomes, may have
    written. ``FAILED`` counts: each move commits on its own, so a run that fails
    after moving has written. A guard refusal is ``FAILED`` too and wrote nothing;
    treating it as written only skips the separated-set checks, and step 6 still
    checks ANT and ANT_old on the live API."""
    return any(outcome in _MAY_HAVE_WRITTEN for outcome in outcomes)


def check_dry_run(report: UpdateReport, *, apply_started_before: bool) -> None:
    """Step 2: guard did not refuse, nothing pending; and, on a first run, the
    separated set looks right. A re-run after a partial apply has moved some
    tickers already, so only the guard and pending checks apply to it."""
    check_ran(report)
    if report.counts["pending"]:
        raise CheckFailed(f"{report.counts['pending']} ticker(s) are pending")
    if apply_started_before:
        return
    if (TICKER, TWIN) not in report.moves:
        raise CheckFailed(f"{TICKER} -> {TWIN} is not among the separated tickers")
    low = EXPECTED_SEPARATED - SEPARATED_TOLERANCE
    high = EXPECTED_SEPARATED + SEPARATED_TOLERANCE
    if not low <= report.separated <= high:
        raise CheckFailed(
            f"{report.separated} tickers separated; expected {EXPECTED_SEPARATED} "
            f"give or take {SEPARATED_TOLERANCE}"
        )


def check_apply(
    applied: UpdateReport, dry: UpdateReport, *, apply_started_before: bool
) -> None:
    """Step 3: the apply ran and made the changes the dry run announced."""
    check_ran(applied)
    if applied.counts["pending"]:
        raise CheckFailed(f"{applied.counts['pending']} ticker(s) are pending")
    if apply_started_before:
        return  # an earlier apply made some of the changes; the counts differ
    if applied.counts_line != dry.counts_line:
        raise CheckFailed(
            f"apply made {applied.counts_line!r}; the dry run said {dry.counts_line!r}"
        )


def check_second_run(report: UpdateReport) -> None:
    """Step 7: nothing left to move, insert or mark."""
    check_ran(report)
    busy = {k: v for k, v in report.counts.items() if k != "refused" and v}
    if busy:
        raise CheckFailed(f"a second update still changed things: {report.counts_line}")


def check_pending_empty(rows: list[str]) -> None:
    if rows:
        raise CheckFailed(
            f"rollup_refresh_pending still holds {len(rows)} bucket(s): "
            + ", ".join(rows[:5])
        )


def check_symbol(
    detail: dict[str, Any], *, name: str, active: bool, symbol: str
) -> None:
    if detail.get("name") != name or detail.get("active") is not active:
        raise CheckFailed(
            f"/symbols/{symbol} is {detail.get('name')!r} active="
            f"{detail.get('active')}; expected {name!r} active={active}"
        )


def check_twin_daily_range(bars: list[dict[str, Any]]) -> None:
    if not bars:
        raise CheckFailed(f"/bars/{TWIN} at 1d returned no bars")
    first, last = bars[0]["timestamp"][:10], bars[-1]["timestamp"][:10]
    if (first, last) != (TWIN_FIRST_DAY, TWIN_LAST_DAY):
        raise CheckFailed(
            f"/bars/{TWIN} at 1d runs {first}..{last}; "
            f"expected {TWIN_FIRST_DAY}..{TWIN_LAST_DAY}"
        )


def _bucket(day: date, granularity: str) -> tuple[int, ...]:
    if granularity == "1w":
        year, week, _ = day.isocalendar()
        return (year, week)
    if granularity == "1mo":
        return (day.year, day.month)
    return (day.year, (day.month - 1) // 3)


def group_daily(daily: list[dict[str, Any]], granularity: str) -> list[tuple[int, int]]:
    """(daily bar count, volume sum) per bucket, oldest first."""
    buckets: dict[tuple[int, ...], list[int]] = defaultdict(lambda: [0, 0])
    for bar in daily:
        day = datetime.fromisoformat(bar["timestamp"]).date()
        entry = buckets[_bucket(day, granularity)]
        entry[0] += 1
        entry[1] += int(bar["volume"])
    return [(n, volume) for _, (n, volume) in sorted(buckets.items())]


def check_rollup(
    daily: list[dict[str, Any]], rolled: list[dict[str, Any]], granularity: str
) -> None:
    """The rollup holds as many bars, with as much volume, as the daily bars
    grouped into the same buckets."""
    grouped = group_daily(daily, granularity)
    if len(rolled) != len(grouped):
        raise CheckFailed(
            f"{TWIN} at {granularity}: {len(rolled)} bars; the 1d bars make "
            f"{len(grouped)}"
        )
    want = [volume for _, volume in grouped]
    got = [int(bar["volume"]) for bar in rolled]
    if got != want:
        raise CheckFailed(
            f"{TWIN} at {granularity}: volumes differ from the grouped 1d bars "
            f"(sum {sum(got):,} against {sum(want):,})"
        )


def check_ticker_first_bar(bars: list[dict[str, Any]]) -> None:
    """No bar before the IPO pricing day, and the first traded day is the IPO's."""
    first = bars[0]["timestamp"][:10] if bars else "no bars"
    if not bars or first < TICKER_PRICING_DAY:
        raise CheckFailed(
            f"/bars/{TICKER} at 1d starts {first}; expected nothing before "
            f"{TICKER_PRICING_DAY}"
        )
    traded = next((b["timestamp"][:10] for b in bars if b["volume"] > 0), "none")
    if traded != TICKER_FIRST_TRADED_DAY:
        raise CheckFailed(
            f"/bars/{TICKER} at 1d first trades {traded}; expected "
            f"{TICKER_FIRST_TRADED_DAY}"
        )


def health_checks(health_json: str) -> list[dict[str, Any]]:
    """Every check in the output of ``mt data health --json``."""
    start = health_json.find("{")
    if start < 0:
        raise CheckFailed(f"no JSON in the health output: {health_json[-300:]!r}")
    payload, _ = json.JSONDecoder().raw_decode(health_json[start:])
    return list(payload["checks"])


def check_health(health_json: str, check_name: str) -> str:
    """The named health check passed; returns its detail."""
    for check in health_checks(health_json):
        if check["name"] == check_name:
            if not check["ok"]:
                raise CheckFailed(f"{check_name} is not OK: {check['detail']}")
            return str(check["detail"])
    raise CheckFailed(f"mt data health has no {check_name!r} check")
