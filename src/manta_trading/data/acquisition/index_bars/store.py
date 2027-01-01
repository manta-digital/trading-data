"""Stores what a source says about one index (slice 195 D5, Reading).

Older history is never written: a source with only closes would replace the open, high
and low that EODHD gave us. Written are the sessions after the index's last bar, the
last few again, because a source may correct them, and days the caller names.
"""

from __future__ import annotations

from collections.abc import Collection, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Any, Final

from manta_trading.constants import (
    DAEMON_LOCK_TIMEOUT,
    DAILY_REFRESH_TRAILING_SESSIONS,
    CycleGranularity,
)
from manta_trading.data.acquisition.daemon.daily_bars import (
    insert_daily_bars,
    last_stored_daily_bar,
    update_first_data_date,
)
from manta_trading.data.acquisition.index_bars.answers import (
    IndexAnswer,
    IndexSourceError,
)
from manta_trading.data.acquisition.index_bars.sources import IndexSource
from manta_trading.data.acquisition.state import LastAttemptOutcome
from manta_trading.data.gaps import update_data_gaps
from manta_trading.data.gaps.daily_gap_reconcile import release_sessions
from manta_trading.data.locking import advisory_lock
from manta_trading.data.quality.fetch_status import FetchStatus

if TYPE_CHECKING:
    import psycopg

_DAILY: Final = str(CycleGranularity.DAILY)

_OTHER_SCALE: Final = 2
"""By this factor no correction moves every close of a week."""


@dataclass(frozen=True)
class IndexCalendar:
    """The completed sessions an index may lack, oldest first and not empty."""

    sessions: Sequence[date]

    @property
    def newest(self) -> date:
        return self.sessions[-1]

    @property
    def reread(self) -> Sequence[date]:
        """The sessions a daily pass reads again."""
        return self.sessions[-DAILY_REFRESH_TRAILING_SESSIONS:]

    def after(self, day: date | None) -> list[date]:
        """The sessions after ``day``; all of them if there is none."""
        return [one for one in self.sessions if day is None or one > day]


def store_index(
    conn: psycopg.Connection[Any],
    source: IndexSource,
    answer: IndexAnswer,
    calendar: IndexCalendar,
    *,
    also: Collection[date] = (),
    unanswered: Collection[date] = (),
) -> LastAttemptOutcome:
    """Store the wanted days of ``answer``, their gap rows and the state row.

    One transaction under the index's lock. ``also`` are older days to write besides
    the wanted ones. A wanted session without a value is a ``PROVIDER_HOLE`` once a
    later one of this index is stored; until then it has no gap row and the index is
    late. About the sessions ``unanswered`` the source has said nothing, so they are
    no holes.

    Raises:
        LookupError: If the index has no instrument. Nothing is written.
        IndexSourceError: If the source changed its scale. Nothing is written.

    Returns success if the newest session has a bar.
    """
    symbol = source.symbol
    with (
        conn.transaction(),
        advisory_lock(conn, symbol, _DAILY, timeout=DAEMON_LOCK_TIMEOUT),
    ):
        if not _is_known(conn, symbol):
            raise LookupError(f"no instrument has the symbol {symbol}")
        wanted = {
            *calendar.after(last_stored_daily_bar(conn, symbol)),
            *calendar.reread,
            *also,
        }
        _require_our_scale(conn, source, answer, calendar.reread)
        _write_bars(conn, source, answer, wanted)
        last = last_stored_daily_bar(conn, symbol)
        release_sessions(conn, symbol, wanted)
        stored = set(_stored_closes(conn, symbol, wanted))
        # The source may have changed in sources.yaml; an index has one daily row.
        conn.execute(
            "UPDATE acquisition_state SET provider = %s"
            " WHERE symbol = %s AND granularity = %s",
            (str(source.provider), symbol, _DAILY),
        )
        for day in sorted(wanted - stored - set(unanswered)):
            if last is not None and day < last:
                _record(
                    conn,
                    source,
                    day,
                    LastAttemptOutcome.EMPTY,
                    FetchStatus.PROVIDER_HOLE,
                )
        outcome = (
            LastAttemptOutcome.SUCCESS
            if calendar.newest in stored
            else LastAttemptOutcome.EMPTY
        )
        # Last, because it is what the state row says. A late session gets no gap row.
        _record(conn, source, calendar.newest, outcome, None)
    return outcome


def _is_known(conn: psycopg.Connection[Any], symbol: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM instruments WHERE symbol = %s", (symbol,)
    ).fetchone()
    return row is not None


def _require_our_scale(
    conn: psycopg.Connection[Any],
    source: IndexSource,
    answer: IndexAnswer,
    days: Collection[date],
) -> None:
    """Refuse an answer whose every close on ``days`` is far from the stored one. One
    day alone can be a correction."""
    pairs = [
        (answer.bars[day].close, close)
        for day, close in _stored_closes(conn, source.symbol, days).items()
        if day in answer.bars and close and answer.bars[day].close
    ]
    if len(pairs) > 1 and all(
        max(new / old, old / new) > _OTHER_SCALE for new, old in pairs
    ):
        new, old = pairs[-1]
        raise IndexSourceError(
            f"{source.code} is {new}, but we hold {old}: did its scale change?"
        )


def _write_bars(
    conn: psycopg.Connection[Any],
    source: IndexSource,
    answer: IndexAnswer,
    wanted: Collection[date],
) -> None:
    symbol = source.symbol
    bars = [
        {
            "date": day.isoformat(),
            "open": bar.open,
            "high": bar.high,
            "low": bar.low,
            "close": bar.close,
            "volume": bar.volume,
        }
        for day, bar in answer.bars.items()
        if day in wanted
    ]
    if not bars:
        return
    # The first run of the breadth series writes two years, most of them compressed.
    conn.execute(
        "SET LOCAL timescaledb.max_tuples_decompressed_per_dml_transaction = 0"
    )
    days = insert_daily_bars(conn, symbol, bars, zero_is_a_value=source.can_be_zero)
    update_first_data_date(conn, symbol, bars)
    if answer.close_only and days:
        conn.execute(
            "UPDATE instruments SET close_only_from = %s"
            " WHERE symbol = %s AND close_only_from IS NULL",
            (min(days), symbol),
        )


def _stored_closes(
    conn: psycopg.Connection[Any], symbol: str, days: Collection[date]
) -> dict[date, Decimal]:
    """The closes of those of ``days`` with a bar."""
    rows = conn.execute(
        "SELECT (time AT TIME ZONE 'UTC')::date, close FROM daily_ohlcv"
        " WHERE symbol = %s AND time BETWEEN %s AND %s ORDER BY time",
        (symbol, _midnight(min(days)), _midnight(max(days))),
    ).fetchall()
    return {day: close for day, close in rows if day in days}


def _record(
    conn: psycopg.Connection[Any],
    source: IndexSource,
    day: date,
    outcome: LastAttemptOutcome,
    unfilled: FetchStatus | None,
) -> None:
    start = _midnight(day)
    update_data_gaps(
        conn,
        source.symbol,
        _DAILY,
        start,
        start + timedelta(days=1, microseconds=-1),
        unfilled,
        outcome=outcome,
        provider=str(source.provider),
        counts_attempt=False,
    )


def last_bars(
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


def _midnight(day: date) -> datetime:
    return datetime.combine(day, time(), UTC)


__all__ = ["IndexCalendar", "last_bars", "store_index"]
