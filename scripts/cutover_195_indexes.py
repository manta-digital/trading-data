#!/usr/bin/env python
"""Give each index a source of its own and end those without one (195 D5, D6).

    uv run python scripts/cutover_195_indexes.py --dry-run
    uv run python scripts/cutover_195_indexes.py TAG
    uv run python scripts/cutover_195_indexes.py --undo PREVIOUS_TAG

Run as the operator from the dev checkout root with the release checked out. After a
failure or a kill the same command completes the work. ``--dry-run`` prints how many
indexes stay and end; it writes nothing.

Steps
  1. check    the release is on origin, the minute history is loaded, the prices'
              cutover passed, every index a reader needs has a source, nobody else
              calls Polygon
  2. hold     the acquisition timers stopped and running passes waited out
  3. save     flag and end date of every index in
              ``/data/backup/195-ended-indexes-{stamp}.csv``
  4. install  the release, then migration 082
  5. sources  the state rows of the kept indexes name their source, and the kept
              indexes are active
  6. end      every other index: the delisted flag, and its last bar as end date
  7. indexes  every kept index read from its source; breadth from 2025-01-02
  8. rollups  the weekly to quarterly bars and the coverage
  9. health   the row ``indexes`` of ``mt data health``, for the report
  10. release mt-serve restarted and the timers started, also after an error

``--undo`` brings flags, end dates and state rows back, clears ``close_only_from``, ends
the ``.CALC`` series and installs the previous release. Index bars stay as they are:
that release reads each index's whole history again in its next pass, but rewrites only
the last ``DAILY_BAR_REVISION_DAYS``. Sessions stored with only a close that are older
by then keep it.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import psycopg

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import cutover_195_common as common  # noqa: E402
from cutover_common import migrate, say  # noqa: E402

from manta_trading.api.polygon import IndexDays  # noqa: E402
from manta_trading.cli.commands.health_daily_sources import (  # noqa: E402
    gather_indexes,
)
from manta_trading.data.acquisition.daemon.index_pass import (  # noqa: E402
    make_index_step_fn,
)
from manta_trading.data.acquisition.index_bars.check import (  # noqa: E402
    ending_indexes,
)
from manta_trading.data.acquisition.index_bars.sources import (  # noqa: E402
    index_sources,
)
from manta_trading.data.universe.eodhd_classification import EodhdType  # noqa: E402
from manta_trading.market.schema.index_sources_sql import BREADTH_VENUE  # noqa: E402
from manta_trading.providers.types import ProviderType  # noqa: E402

MIGRATION: Final = ("minute", "082_index_sources")
LABEL: Final = "ended-indexes"
HEADER: Final = ("symbol", "delisted_at_eodhd", "delisted_date")

READERS: Final = "195-index-readers.md"
"""The note with the indexes that trading-engine and mt-ui read."""

_NEEDED = re.compile(
    r"^#+[ \t]*needed[ \t]*$\s*^```[^\n]*\n(?P<symbols>.*?)^```",
    re.MULTILINE | re.DOTALL | re.IGNORECASE,
)

_LAST_BAR: Final = """
    (SELECT (bar.time AT TIME ZONE 'UTC')::date FROM daily_ohlcv AS bar
     WHERE bar.symbol = instruments.symbol ORDER BY bar.time DESC LIMIT 1)
"""

_HAS_CLOSE_ONLY_FROM: Final = """
    SELECT 1 FROM information_schema.columns
    WHERE table_schema = 'public' AND table_name = 'instruments'
      AND column_name = 'close_only_from'
"""


@dataclass
class IndexesRun(common.Run):
    polygon: IndexDays | None = None


def _utc_now() -> datetime:
    return datetime.now(UTC)


def _csv() -> Path | None:
    return common.backup_in_force(common.Name.INDEXES, LABEL, ".csv")


def needed_indexes() -> list[str]:
    """The symbols of the code block under the note's heading ``needed``."""
    path = common.NOTES_DIR / READERS
    if not path.exists():
        raise common.StepFailed(f"{path} is missing: who reads which index?")
    found = _NEEDED.search(path.read_text(encoding="utf-8"))
    if found is None:
        raise common.StepFailed(f"{path} has no code block under a heading 'needed'")
    return found["symbols"].split()


# --- the steps ----------------------------------------------------------------


def step_check(run: IndexesRun, step: common.Step) -> None:
    common.check_target(run, step)
    with common.connect() as conn:
        step.note(common.require_loaded_minutes(conn))
    step.note(common.require_passed(common.Name.PRICES))
    needed = needed_indexes()
    if missing := [symbol for symbol in needed if symbol not in index_sources()]:
        raise common.StepFailed(f"needed, but without a source: {' '.join(missing)}")
    step.note(f"all {len(needed)} indexes the readers need have a source")
    run.polygon = common.open_polygon(run, step)


def step_save(run: IndexesRun, step: common.Step) -> None:
    with common.connect() as conn:
        rows = conn.execute(
            f"SELECT {', '.join(HEADER)} FROM instruments"
            " WHERE eodhd_type = %s AND venue <> %s ORDER BY symbol",
            (str(EodhdType.INDEX), BREADTH_VENUE),
        ).fetchall()
    path = common.save_rows(run, LABEL, HEADER, rows)
    saved = len(common.read_rows(path, HEADER))
    step.note(f"{path} holds {saved:,} indexes")
    if path.name == f"195-{LABEL}-{run.stamp}.csv" and saved != len(rows):
        raise common.StepFailed(f"{path} should hold {len(rows):,} indexes")


def step_install(run: IndexesRun, step: common.Step) -> None:
    common.install_release(run, step)
    migrate(*MIGRATION)
    step.note(f"{MIGRATION[1]} applied")


def step_sources(_run: IndexesRun, step: common.Step) -> None:
    by_source: dict[ProviderType, list[str]] = defaultdict(list)
    for symbol, source in index_sources().items():
        by_source[source.provider].append(symbol)
    with common.connect() as conn, conn.transaction():
        for provider, symbols in by_source.items():
            renamed = conn.execute(
                "UPDATE acquisition_state SET provider = %s, updated_at = now()"
                " WHERE granularity = 'daily' AND provider <> %s"
                " AND symbol = ANY(%s)",
                (str(provider), str(provider), symbols),
            ).rowcount
            step.note(f"{provider}: {len(symbols)} indexes, {renamed} rows renamed")
        begun = conn.execute(
            "UPDATE instruments SET delisted_at_eodhd = false, delisted_date = NULL"
            " WHERE eodhd_type = %s AND symbol = ANY(%s)"
            " AND (delisted_at_eodhd OR delisted_date IS NOT NULL)",
            (str(EodhdType.INDEX), list(index_sources())),
        ).rowcount
    step.note(f"{begun} of them were ended and are active again")


def step_end(_run: IndexesRun, step: common.Step) -> None:
    with common.connect() as conn:
        ended = conn.execute(
            "UPDATE instruments SET delisted_at_eodhd = true,"
            f" delisted_date = {_LAST_BAR}"
            " WHERE eodhd_type = %s AND symbol <> ALL(%s)"
            " AND (NOT delisted_at_eodhd OR delisted_date IS NULL)",
            (str(EodhdType.INDEX), list(index_sources())),
        ).rowcount
    step.note(f"{ended} indexes ended")


def step_indexes(run: IndexesRun, step: common.Step) -> None:
    if run.polygon is None:
        raise common.StepFailed("the Polygon session is not open")
    store = make_index_step_fn(common.maintenance_url())
    store(lambda: True, run.polygon, _utc_now())
    step.note("every index was read from its source")


def step_rollups(_run: IndexesRun, step: common.Step) -> None:
    common.refresh_rollups(step)


def step_health(_run: IndexesRun, step: common.Step) -> None:
    """For the reader of the report; a source may be a session late."""
    with common.connect() as conn:
        row = gather_indexes(conn, now=_utc_now(), kept=index_sources())
    step.note(f"{row.name}: {'OK' if row.ok else 'FAIL'}: {row.detail}")


def step_restore(_run: IndexesRun, step: common.Step) -> None:
    path = _csv()
    if path is None:
        raise common.StepFailed("the backup is gone")
    rows = common.read_rows(path, HEADER)
    with common.connect() as conn, conn.transaction():
        restored = conn.execute(
            "UPDATE instruments SET delisted_at_eodhd = old.ended,"
            " delisted_date = old.day"
            " FROM unnest(%s::text[], %s::bool[], %s::date[])"
            " AS old(symbol, ended, day)"
            " WHERE instruments.symbol = old.symbol AND eodhd_type = %s",
            (
                [symbol for symbol, _, _ in rows],
                [ended == str(True) for _, ended, _ in rows],
                [day or None for _, _, day in rows],
                str(EodhdType.INDEX),
            ),
        ).rowcount
        given = conn.execute(
            "UPDATE acquisition_state AS state SET provider = %s, updated_at = now()"
            " FROM instruments"
            " WHERE instruments.symbol = state.symbol AND eodhd_type = %s"
            " AND venue <> %s AND state.granularity = 'daily' AND state.provider <> %s",
            (
                str(ProviderType.EODHD),
                str(EodhdType.INDEX),
                BREADTH_VENUE,
                str(ProviderType.EODHD),
            ),
        ).rowcount
        # The cutover may have stopped before its migration.
        if conn.execute(_HAS_CLOSE_ONLY_FROM).fetchone():
            conn.execute(
                "UPDATE instruments SET close_only_from = NULL"
                " WHERE close_only_from IS NOT NULL"
            )
    step.note(f"{restored:,} indexes have their old flag and end date")
    step.note(f"{given:,} state rows to {ProviderType.EODHD}")


def step_end_breadth(_run: IndexesRun, step: common.Step) -> None:
    """With flag and date. The previous release would read a row that has only the flag
    from EODHD once more."""
    with common.connect() as conn:
        ended = conn.execute(
            "UPDATE instruments SET delisted_at_eodhd = true,"
            f" delisted_date = coalesce({_LAST_BAR}, %s)"
            " WHERE eodhd_type = %s AND venue = %s",
            (_utc_now().date(), str(EodhdType.INDEX), BREADTH_VENUE),
        ).rowcount
    step.note(f"{ended} calculated series ended")


STEPS: Final[list[tuple[str, common.Action[IndexesRun]]]] = [
    ("check", step_check),
    ("hold", common.hold),
    ("save", step_save),
    ("install", step_install),
    ("sources", step_sources),
    ("end", step_end),
    ("indexes", step_indexes),
    ("rollups", step_rollups),
    ("health", step_health),
]
UNDO_STEPS: Final[list[tuple[str, common.Action[IndexesRun]]]] = [
    ("check", lambda run, step: common.check_target(run, step)),
    ("hold", common.hold),
    ("restore", step_restore),
    ("end breadth", step_end_breadth),
    ("install", common.install_release),
]


def dry_run() -> int:
    """Print how many indexes stay and end. Reads the database and writes nothing."""
    kept = index_sources()
    with psycopg.connect(
        common.database_url(),
        autocommit=True,
        options="-c default_transaction_read_only=on",
    ) as conn:
        ending = ending_indexes(conn, kept)
    print(f"{len(kept)} indexes stay, {len(ending)} end")
    return 0


def undo(ref: str) -> int:
    if _csv() is None:
        say("there is nothing to undo")
        return 0
    run = IndexesRun(common.Name.INDEXES, ref)
    return common.cut_over(run, UNDO_STEPS, done=common.Verdict.UNDONE)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("tag", nargs="?", help="the release to install")
    what.add_argument("--dry-run", action="store_true")
    what.add_argument("--undo", metavar="PREVIOUS_TAG")
    args = parser.parse_args(argv)
    if args.dry_run:
        return dry_run()
    if args.undo:
        return undo(args.undo)
    return common.cut_over(IndexesRun(common.Name.INDEXES, args.tag), STEPS)


if __name__ == "__main__":
    sys.exit(main())
