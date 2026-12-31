"""The step of the daily pass that stores every kept index (slice 195 D5, D6).

Each source is read and stored on its own: one that fails is named at the end, and
the others go on. What there is to do is derived from what is stored, so a killed run
goes on where it stopped.
"""

from __future__ import annotations

import asyncio
from collections import defaultdict
from collections.abc import Callable, Collection, Mapping, Sequence
from datetime import date, datetime
from functools import partial
from typing import TYPE_CHECKING, Any, Final

import httpx

from manta_trading.api.http_retry import RetryPolicy
from manta_trading.api.polygon import DailyBar, IndexDays
from manta_trading.constants import (
    BREADTH_FIRST_SESSION,
    DAILY_OWED_SESSIONS_PER_PASS,
)
from manta_trading.data.acquisition.daemon.session_work import (
    SessionToRead,
    completed_sessions,
)
from manta_trading.data.acquisition.index_bars.answers import (
    THREE_TRIES,
    AnswerState,
    IndexAnswer,
    IndexSourceError,
)
from manta_trading.data.acquisition.index_bars.breadth import (
    BREADTH_CODES,
    breadth_days_to_do,
    read_breadth,
)
from manta_trading.data.acquisition.index_bars.cboe import (
    read_cboe_files,
    read_cboe_index,
)
from manta_trading.data.acquisition.index_bars.dollar_index import dollar_index
from manta_trading.data.acquisition.index_bars.polygon_indexes import (
    PolygonDays,
    read_days,
    read_polygon_indexes,
)
from manta_trading.data.acquisition.index_bars.sources import (
    IndexSource,
    IndexSources,
    index_sources,
)
from manta_trading.data.acquisition.index_bars.store import IndexCalendar, store_index
from manta_trading.data.acquisition.index_bars.treasury import read_treasury_yields
from manta_trading.logging import get_logger
from manta_trading.providers.types import ProviderType

if TYPE_CHECKING:
    import psycopg
    from psycopg_pool import ConnectionPool

_logger = get_logger(__name__)

CUTOVER_SCRIPT: Final = "scripts/cutover_195_indexes.py"


class IndexesNotCutOverError(RuntimeError):
    """Kept indexes still belong to EODHD."""


class IndexStepError(RuntimeError):
    """Something could not be read or stored; the rest is."""


def run_index_step(
    pool: ConnectionPool,
    polygon: IndexDays,
    *,
    now: datetime,
    sources: IndexSources | None = None,
    should_continue: Callable[[], bool] = lambda: True,
    transport: httpx.AsyncBaseTransport | None = None,
    policy: RetryPolicy = THREE_TRIES,
) -> None:
    """Store every index of ``sources``, by default those of ``sources.yaml``.

    Raises:
        IndexesNotCutOverError: Before anything is read.
        IndexStepError: At the end, if a source or an index failed. It names them.
    """
    kept = index_sources() if sources is None else sources
    with pool.connection() as conn:
        _require_cut_over(conn, kept)
        sessions = completed_sessions(conn, now, BREADTH_FIRST_SESSION)
        last_bars = _last_bars(conn, list(kept))
    if not sessions:
        return
    step = _IndexStep(pool, kept, sessions, last_bars, should_continue)
    download = {"transport": transport, "policy": policy}
    step.run("Polygon", lambda: step.polygon_indexes(polygon))
    step.run("the dollar index", lambda: step.dollar(polygon))
    step.run("Cboe", lambda: step.cboe(**download))
    step.run("the Treasury", lambda: step.treasury(**download))
    step.run("breadth", step.breadth)
    _logger.info(
        "indexes: %d stored, %d without the newest session", step.stored, step.late
    )
    if step.failures:
        raise IndexStepError("; ".join(step.failures))


class _IndexStep:
    """One run over all sources."""

    def __init__(
        self,
        pool: ConnectionPool,
        kept: IndexSources,
        sessions: Sequence[SessionToRead],
        last_bars: Mapping[str, date | None],
        should_continue: Callable[[], bool],
    ) -> None:
        self._pool = pool
        self._kept = kept
        self._sessions = sessions
        self._calendar = IndexCalendar([session.day for session in sessions])
        self._last_bars = last_bars
        self._should_continue = should_continue
        self.failures: list[str] = []
        self.stored = 0
        self.late = 0

    def run(self, name: str, part: Callable[[], None]) -> None:
        """Do one source's part; the next one is done also if it fails."""
        if not self._should_continue():
            return
        try:
            part()
        except Exception as exc:
            _logger.exception("indexes from %s could not be stored", name)
            self.failures.append(f"{name}: {exc}")

    def polygon_indexes(self, polygon: IndexDays) -> None:
        sources = self._kept.of(ProviderType.POLYGON)
        days = self._read_polygon(
            sources, partial(read_polygon_indexes, polygon, sources)
        )
        for one in sources:
            bars = {
                day: found[one.symbol]
                for day, found in days.answers.items()
                if one.symbol in found
            }
            answer = IndexAnswer(bars, close_only=False)
            self._store(one, answer, unanswered=days.unanswered)
        _raise_first(days)

    def dollar(self, polygon: IndexDays) -> None:
        sources = [
            one
            for one in self._kept.of(ProviderType.CALCULATED)
            if one.code not in BREADTH_CODES
        ]
        if not sources:
            return
        days = self._read_polygon(sources, polygon.read_currencies)
        values = {day: dollar_index(rates) for day, rates in days.answers.items()}
        bars: dict[date, DailyBar] = {}
        for day, value in values.items():
            if value is None:
                _logger.warning("no dollar index on %s: a currency is missing", day)
            else:
                bars[day] = value
        for one in sources:
            answer = IndexAnswer(bars, close_only=True)
            self._store(one, answer, unanswered=days.unanswered)
        _raise_first(days)

    def cboe(self, **download: Any) -> None:
        by_code: defaultdict[str, list[IndexSource]] = defaultdict(list)
        for one in self._kept.of(ProviderType.CBOE):
            by_code[one.code].append(one)
        files = asyncio.run(read_cboe_files(list(by_code), **download))
        for code, file in files.items():
            for one in by_code[code]:
                try:
                    if isinstance(file, IndexSourceError):
                        raise file
                    answer = read_cboe_index(file, one)
                except IndexSourceError as exc:
                    self._fail(one, exc)
                else:
                    self._store_checked(one, answer)

    def treasury(self, **download: Any) -> None:
        sources = self._kept.of(ProviderType.TREASURY)
        days = [session.day for session in self._wanted(sources)]
        answers = asyncio.run(read_treasury_yields(sources, days, **download))
        for one in sources:
            self._store_checked(one, answers[one.symbol])

    def breadth(self) -> None:
        sources = [
            one
            for one in self._kept.of(ProviderType.CALCULATED)
            if one.code in BREADTH_CODES
        ]
        with self._pool.connection() as conn:
            missing = breadth_days_to_do(conn, [one.symbol for one in sources])
            days = {*missing, *self._calendar.reread}
            answers = read_breadth(conn, sources, days)
        counted = {day for answer in answers.values() for day in answer.bars}
        for one in sources:
            self._store(
                one,
                answers[one.symbol],
                also=counted,
                unanswered=set(self._calendar.sessions) - counted,
            )

    def _read_polygon(
        self,
        sources: Sequence[IndexSource],
        read: Callable[[date, datetime], Any],
    ) -> PolygonDays:
        held = [day for one in sources if (day := self._last_bars[one.symbol])]
        return asyncio.run(
            read_days(
                read,
                self._wanted(sources),
                max(held, default=None),
                self._should_continue,
            )
        )

    def _wanted(self, sources: Sequence[IndexSource]) -> list[SessionToRead]:
        """The sessions one of ``sources`` lacks at its end, and the ones read again.

        An index that lacks more than ``DAILY_OWED_SESSIONS_PER_PASS`` of what the
        others have is taken as gone from the source, or each pass would ask for all
        of them once more. The health row names it.
        """
        held = [day for one in sources if (day := self._last_bars[one.symbol])]
        wanted = set(self._calendar.reread)
        if held:
            newest = max(held)
            days = [day for day in self._calendar.sessions if day <= newest]
            oldest = days[-DAILY_OWED_SESSIONS_PER_PASS - 1 :][:1]
            alive = [day for day in held if not oldest or day >= oldest[0]]
            wanted.update(self._calendar.after(min(alive)))
        return [session for session in self._sessions if session.day in wanted]

    def _store_checked(self, source: IndexSource, answer: IndexAnswer) -> None:
        """Store one index of a whole file, unless the file ends too early."""
        last = self._last_bars[source.symbol]
        if answer.state(self._calendar.sessions, last) is AnswerState.BROKEN:
            ends = max(answer.bars, default="nowhere")
            error = f"{source.code} ends on {ends}, but we hold a bar of {last}"
            self._fail(source, IndexSourceError(error))
        else:
            self._store(source, answer)

    def _fail(self, source: IndexSource, error: IndexSourceError) -> None:
        """Only this index goes without; the step fails at its end."""
        _logger.error("%s: %s", source.symbol, error)
        self.failures.append(f"{source.symbol}: {error}")

    def _store(
        self,
        source: IndexSource,
        answer: IndexAnswer,
        *,
        also: Collection[date] = (),
        unanswered: Collection[date] = (),
    ) -> None:
        """Store one index; the others go on if it fails."""
        if not self._should_continue():
            return
        try:
            with self._pool.connection() as conn:
                store_index(
                    conn,
                    source,
                    answer,
                    self._calendar,
                    also=also,
                    unanswered=unanswered,
                )
        except Exception as exc:
            _logger.exception("%s could not be stored", source.symbol)
            self.failures.append(f"{source.symbol}: {exc}")
            return
        self.stored += 1
        self.late += self._calendar.newest not in answer.bars


def _raise_first(days: PolygonDays) -> None:
    """What was read is stored by now."""
    if days.errors:
        raise days.errors[0]


def _require_cut_over(conn: psycopg.Connection[Any], kept: IndexSources) -> None:
    rows = conn.execute(
        "SELECT symbol FROM acquisition_state"
        " WHERE granularity = 'daily' AND provider = %s AND symbol = ANY(%s)"
        " ORDER BY symbol",
        (str(ProviderType.EODHD), list(kept)),
    ).fetchall()
    if rows:
        raise IndexesNotCutOverError(
            f"{len(rows)} kept indexes still belong to EODHD, {rows[0][0]} among them:"
            f" run {CUTOVER_SCRIPT}"
        )


def _last_bars(
    conn: psycopg.Connection[Any], symbols: Sequence[str]
) -> dict[str, date | None]:
    """The day of each index's newest bar."""
    rows = conn.execute(
        """
        SELECT kept.symbol, (bar.time AT TIME ZONE 'UTC')::date
        FROM unnest(%s::text[]) AS kept(symbol)
        LEFT JOIN LATERAL (SELECT time FROM daily_ohlcv
                           WHERE symbol = kept.symbol
                           ORDER BY time DESC LIMIT 1) AS bar ON true
        """,
        (list(symbols),),
    ).fetchall()
    return dict(rows)


__all__ = [
    "CUTOVER_SCRIPT",
    "IndexStepError",
    "IndexesNotCutOverError",
    "run_index_step",
]
