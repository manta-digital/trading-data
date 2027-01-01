"""The one writer of ``splits``, which keeps stored volume in today's shares.

Slice 195 D3. A daily bar's stored volume is the traded volume times ``to/from``
of every stored split after its day. So a change of a symbol's splits changes
its volumes with it, in one transaction: each day's volume is multiplied by its
new factor over its old one. Writing the same splits again changes no volume.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, time
from fractions import Fraction
from itertools import groupby
from typing import TYPE_CHECKING, Any, Final

from manta_trading.constants import (
    DAEMON_LOCK_TIMEOUT,
    OFF_TAPE_DAY_TZ,
    CycleGranularity,
)
from manta_trading.data.adjustment.k_factor import Split
from manta_trading.data.locking import advisory_lock

if TYPE_CHECKING:
    import psycopg

_DAILY: Final = str(CycleGranularity.DAILY)


@dataclass(frozen=True)
class SplitChanges:
    """What one call stored."""

    added: int = 0
    rewritten: int = 0
    """Splits stored before under their date, with the same ratio or another."""
    removed: int = 0


def new_york_today() -> date:
    """The date in New York, where a split's ex-date begins."""
    return datetime.now(OFF_TAPE_DAY_TZ).date()


def volume_factor(splits: Iterable[Split], day: date) -> Fraction:
    """What the volume traded on ``day`` is multiplied by for today's shares:
    the product of ``to/from`` of the splits after it."""
    factor = Fraction(1)
    for split in splits:
        if split.ratio_to <= 0 or split.ratio_from <= 0:
            raise ValueError(f"{split} has a ratio that is not positive")
        if split.ex_date > day:
            factor *= Fraction(split.ratio_to) / Fraction(split.ratio_from)
    return factor


def store_splits(
    conn: psycopg.Connection[Any],
    symbol: str,
    changed: Sequence[tuple[Split, str]],
    removed: Sequence[date] = (),
) -> SplitChanges:
    """Write ``changed``, each with its source, delete the splits of the dates
    ``removed``, and rescale the stored volumes.

    One transaction under the ``(symbol, daily)`` lock. Inside a transaction of
    the caller the lock is held until that one ends.

    Raises:
        ValueError: For a split of another symbol, one whose ex-date has not
            come, or one with a ratio that is not positive. Nothing is written.
    """
    today = new_york_today()
    for split, _source in changed:
        if split.symbol != symbol:
            raise ValueError(f"{split} is not a split of {symbol}")
        if split.ex_date > today:
            raise ValueError(f"{split} is announced; its ex-date has not come")
    with (
        conn.transaction(),
        advisory_lock(conn, symbol, _DAILY, timeout=DAEMON_LOCK_TIMEOUT),
    ):
        before = read_splits(conn, symbol)
        after = {day: split for day, split in before.items() if day not in removed}
        after |= {split.ex_date: split for split, _source in changed}
        _rescale(conn, symbol, list(before.values()), list(after.values()))
        conn.execute(
            "DELETE FROM splits WHERE symbol = %s AND ex_date = ANY(%s)",
            (symbol, list(removed)),
        )
        _upsert(conn, changed)
    dates = {split.ex_date for split, _source in changed}
    return SplitChanges(
        added=len(dates - before.keys()),
        rewritten=len(dates & before.keys()),
        removed=len(before.keys() - after.keys()),
    )


def read_splits(conn: psycopg.Connection[Any], symbol: str) -> dict[date, Split]:
    """The stored splits of ``symbol`` by ex-date."""
    rows = conn.execute(
        "SELECT ex_date, ratio_to, ratio_from FROM splits WHERE symbol = %s", (symbol,)
    ).fetchall()
    return {row[0]: Split(symbol, *row) for row in rows}


def _rescale(
    conn: psycopg.Connection[Any],
    symbol: str,
    before: Sequence[Split],
    after: Sequence[Split],
) -> None:
    """Multiply each volume by its new factor over its old one."""
    spans = _rescaled_spans(before, after)
    if not spans:
        return
    # Old bars are compressed; a symbol's whole history may need unpacking.
    conn.execute(
        "SET LOCAL timescaledb.max_tuples_decompressed_per_dml_transaction = 0"
    )
    for first, end, quotient in spans:
        conn.execute(
            "UPDATE daily_ohlcv"
            " SET volume = round(volume * %s::numeric / %s::numeric)"
            " WHERE symbol = %s AND time >= %s AND time < %s",
            (
                quotient.numerator,
                quotient.denominator,
                symbol,
                "-infinity" if first is None else _bar_time(first),
                _bar_time(end),
            ),
        )


def _rescaled_spans(
    before: Sequence[Split], after: Sequence[Split]
) -> list[tuple[date | None, date, Fraction]]:
    """The spans of days, end excluded, whose factor changes, with new over old.

    The factor is constant between two ex-dates, and nothing changes from the
    last one on. The first span has no start.
    """
    ex_dates = sorted({split.ex_date for split in (*before, *after)})
    spans: list[tuple[date | None, date, Fraction]] = []
    for first, end in zip([None, *ex_dates], ex_dates, strict=False):
        day = first or date.min
        quotient = volume_factor(after, day) / volume_factor(before, day)
        spans.append((first, end, quotient))
    merged: list[tuple[date | None, date, Fraction]] = []
    for quotient, group in groupby(spans, key=lambda span: span[2]):
        same = list(group)
        if quotient != 1:
            merged.append((same[0][0], same[-1][1], quotient))
    return merged


def _bar_time(day: date) -> datetime:
    """The timestamp a day's bar is stored under."""
    return datetime.combine(day, time(), UTC)


def _upsert(
    conn: psycopg.Connection[Any], changed: Sequence[tuple[Split, str]]
) -> None:
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO splits
                (symbol, ex_date, ratio_to, ratio_from, source, fetched_at)
            VALUES (%s, %s, %s, %s, %s, NOW())
            ON CONFLICT (symbol, ex_date) DO UPDATE SET
                ratio_to   = EXCLUDED.ratio_to,
                ratio_from = EXCLUDED.ratio_from,
                source     = EXCLUDED.source,
                fetched_at = NOW()
            """,
            [
                (one.symbol, one.ex_date, one.ratio_to, one.ratio_from, source)
                for one, source in changed
            ],
        )


__all__ = [
    "SplitChanges",
    "new_york_today",
    "read_splits",
    "store_splits",
    "volume_factor",
]
