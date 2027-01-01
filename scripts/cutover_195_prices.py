#!/usr/bin/env python
"""Switch daily stock bars to Polygon and repair the prices EODHD rounded (195 D2, D4).

    uv run python scripts/cutover_195_prices.py --dry-run
    uv run python scripts/cutover_195_prices.py TAG
    uv run python scripts/cutover_195_prices.py --undo PREVIOUS_TAG

Run as the operator from the dev checkout root with the release checked out. After a
failure or a kill the same command completes the work. ``--dry-run`` prints how many
bars it would repair by year; it writes nothing and needs no installed release, but it
asks Polygon, so it cannot run beside a daily pass.

Steps
  1. check    the release is on origin, the minute history is loaded, nobody else
              calls Polygon
  2. hold     the acquisition timers stopped and running passes waited out
  3. install  the release, then migration 081: the state rows of stocks say ``polygon``
  4. find     the bars with a rounded price, from Polygon's saved answers and Alpaca
  5. save     their old prices in ``/data/backup/195-prices-{stamp}.csv``
  6. repair   the prices, one transaction per session
  7. rollups  the weekly to quarterly bars and the coverage
  8. release  mt-serve restarted and the timers started, also after an error

``--undo`` puts the old prices back, gives the state rows to ``eodhd`` and installs the
previous release. Volume stays as it is in both.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Final

import psycopg

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import cutover_195_common as common  # noqa: E402
from cutover_195_price_bars import (  # noqa: E402
    PriceRow,
    Repair,
    TradedBars,
    count_by_year,
    find_repairs,
    set_prices,
)
from cutover_195_price_rule import Prices  # noqa: E402
from cutover_common import migrate, say  # noqa: E402

from manta_trading.api.polygon import MarketDays  # noqa: E402
from manta_trading.config import Settings  # noqa: E402
from manta_trading.data.adjustment.traded_bars import (  # noqa: E402
    TradedBarsClient,
    TradedBarsError,
)
from manta_trading.data.polygon_session import (  # noqa: E402
    PolygonLockHeldError,
    polygon_session,
)
from manta_trading.market.schema.daily_sources_sql import (  # noqa: E402
    NAME_STOCK_ROWS_SQL,
    has_stock_sql,
)
from manta_trading.providers.types import ProviderType  # noqa: E402

MIGRATION: Final = ("minute", "081_daily_sources")
LABEL: Final = "prices"
HEADER: Final = ("symbol", "day", *Prices._fields)


@dataclass
class PricesRun(common.Run):
    polygon: MarketDays | None = None
    repairs: list[Repair] = field(default_factory=list)


# --- the sources ---------------------------------------------------------------


def _read_saved() -> list[PriceRow] | None:
    path = common.backup_in_force(common.Name.PRICES, LABEL, ".csv")
    if path is None:
        return None
    return [
        (symbol, date.fromisoformat(day), Prices(*map(Decimal, prices)))
        for symbol, day, *prices in common.read_rows(path, HEADER)
    ]


def _utc_now() -> datetime:
    return datetime.now(UTC)


def _connect() -> psycopg.Connection[Any]:
    return psycopg.connect(common.maintenance_url(), autocommit=True)


def _alpaca() -> TradedBars:
    settings = Settings()
    key, secret = settings.alpaca_api_key, settings.alpaca_api_secret
    if not key or not secret:
        raise common.StepFailed("MT_ALPACA_API_KEY and MT_ALPACA_API_SECRET are needed")
    return TradedBarsClient(key, secret)


def _polygon_key() -> str:
    key = Settings().polygon_api_key
    if not key:
        raise common.StepFailed("MT_POLYGON_API_KEY is not set")
    return key


def _database_url() -> str:
    url = Settings().timescale_db_url
    if not url:
        raise common.StepFailed("MT_TIMESCALE_DB_URL is not set")
    return str(url)


# --- the steps ----------------------------------------------------------------


def step_check(run: PricesRun, step: common.Step) -> None:
    common.check_target(run, step)
    with _connect() as conn:
        step.note(common.require_loaded_minutes(conn))
    _alpaca()
    session = polygon_session(common.maintenance_url(), _polygon_key())
    run.polygon = run.open.enter_context(session)
    step.note("nobody else calls Polygon")


def step_install(run: PricesRun, step: common.Step) -> None:
    common.install_release(run, step)
    migrate(*MIGRATION)
    with _connect() as conn:
        # After an undo the migration counts as applied, and the rows say eodhd.
        renamed = conn.execute(NAME_STOCK_ROWS_SQL).rowcount
    step.note(f"{MIGRATION[1]} applied; {renamed:,} more state rows to polygon")


def step_find(run: PricesRun, step: common.Step) -> None:
    if run.polygon is None:
        raise common.StepFailed("the Polygon session is not open")
    with _connect() as conn:
        run.repairs = find_repairs(conn, run.polygon, _alpaca(), now=_utc_now())
    for line in count_by_year(run.repairs):
        step.note(line)


def step_save(run: PricesRun, step: common.Step) -> None:
    rows = [(one.symbol, one.day, *one.old) for one in run.repairs]
    path = common.save_rows(run, LABEL, HEADER, rows)
    saved = {(symbol, day) for symbol, day, _ in _read_saved() or []}
    step.note(f"{path} holds {len(saved):,} bars")
    if path.name == f"195-{LABEL}-{run.stamp}.csv" and len(saved) != len(rows):
        raise common.StepFailed(f"{path} should hold {len(rows):,} bars")
    # What is not saved is not changed: an undo could not bring it back.
    known = [one for one in run.repairs if (one.symbol, one.day) in saved]
    if len(known) != len(run.repairs):
        late = len(run.repairs) - len(known)
        step.note(f"{late:,} bars are not in that file and stay as they are")
    run.repairs = known


def step_repair(run: PricesRun, step: common.Step) -> None:
    with _connect() as conn:
        rows = [(one.symbol, one.day, one.new) for one in run.repairs]
        changed = set_prices(conn, rows)
    step.note(f"{changed:,} bars repaired")
    if changed != len(rows):
        raise common.StepFailed(f"{len(rows):,} bars should have been repaired")


def step_rollups(run: PricesRun, step: common.Step) -> None:
    common.refresh_rollups(step)


def step_restore(run: PricesRun, step: common.Step) -> None:
    rows = _read_saved()
    if rows is None:
        raise common.StepFailed("the backup is gone")
    with _connect() as conn:
        changed = set_prices(conn, rows)
    step.note(f"{changed:,} of {len(rows):,} bars have their old prices")


def step_give_back(run: PricesRun, step: common.Step) -> None:
    with _connect() as conn:
        given = conn.execute(
            "UPDATE acquisition_state AS state"
            f" SET provider = '{ProviderType.EODHD}', updated_at = now()"
            " WHERE state.granularity = 'daily'"
            f" AND state.provider = '{ProviderType.POLYGON}'"
            f" AND {has_stock_sql('state.symbol')}"
        ).rowcount
    step.note(f"{given:,} state rows to eodhd")


STEPS: Final[list[tuple[str, common.Action[PricesRun]]]] = [
    ("check", step_check),
    ("hold", common.hold),
    ("install", step_install),
    ("find", step_find),
    ("save", step_save),
    ("repair", step_repair),
    ("rollups", step_rollups),
]
UNDO_STEPS: Final[list[tuple[str, common.Action[PricesRun]]]] = [
    ("check", lambda run, step: common.check_target(run, step)),
    ("hold", common.hold),
    ("restore", step_restore),
    ("give back", step_give_back),
    ("rollups", step_rollups),
    ("install", common.install_release),
]


def dry_run() -> int:
    """Print what would be repaired. Reads the database and writes nothing."""
    url = _database_url()
    try:
        with (
            polygon_session(url, _polygon_key()) as polygon,
            psycopg.connect(
                url,
                autocommit=True,
                options="-c default_transaction_read_only=on",
            ) as conn,
        ):
            repairs = find_repairs(conn, polygon, _alpaca(), now=_utc_now())
    except (PolygonLockHeldError, TradedBarsError, common.StepFailed) as exc:
        say(f"FAIL: {exc}")
        return 1
    for line in count_by_year(repairs):
        print(line)
    return 0


def undo(ref: str) -> int:
    steps = UNDO_STEPS
    if common.backup_in_force(common.Name.PRICES, LABEL, ".csv") is None:
        with _connect() as conn:
            switched = conn.execute(
                "SELECT EXISTS (SELECT 1 FROM acquisition_state AS state"
                " WHERE state.granularity = 'daily'"
                f" AND state.provider = '{ProviderType.POLYGON}'"
                f" AND {has_stock_sql('state.symbol')})"
            ).fetchone()
        if not (switched and switched[0]):
            say("there is nothing to undo")
            return 0
        say("no price was repaired; the release and the state rows go back")
        steps = [one for one in UNDO_STEPS if one[1] is not step_restore]
    run = PricesRun(common.Name.PRICES, ref)
    return common.cut_over(run, steps, done=common.Verdict.UNDONE)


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
    return common.cut_over(PricesRun(common.Name.PRICES, args.tag), STEPS)


if __name__ == "__main__":
    sys.exit(main())
