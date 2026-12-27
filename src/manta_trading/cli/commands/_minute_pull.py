"""``mt data pull 1m``: rebuild symbols from Alpaca (slice 180 D11).

A pull of daily bars fetches what is missing. This one replaces every session asked
for, whether it has gaps or not.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from typing import Protocol

import httpx
import typer

from manta_trading.cli.output import print_error, print_result
from manta_trading.config import Settings
from manta_trading.data.acquisition.alpaca_minutes.loader import connect_loader
from manta_trading.data.acquisition.alpaca_minutes.rebuild import (
    RebuildRefusedError,
    SymbolRebuild,
    read_rebuild_windows,
    run_minute_refetch,
)
from manta_trading.data.acquisition.outcomes import ProviderResponseError
from manta_trading.data.historical_minute.alpaca_trades import (
    AlpacaTradesError,
    build_trades_client,
)


class PullReport(Protocol):
    """What the pull loop reads of one symbol's report."""

    @property
    def success_count(self) -> int: ...
    @property
    def partial_count(self) -> int: ...
    @property
    def empty_count(self) -> int: ...


@dataclass(frozen=True, slots=True)
class MinutePullReport:
    """One symbol's sessions; a session is empty if its stored bars were kept."""

    success_count: int
    empty_count: int
    partial_count: int = 0


def build_minute_refetch(settings: Settings) -> Callable[..., MinutePullReport]:
    """The ``refetch`` that the pull loop calls for each symbol.

    Raises :class:`AlpacaTradesError` if a key is missing.
    """
    client = build_trades_client(settings.alpaca_api_key, settings.alpaca_api_secret)
    url = str(settings.timescale_db_url)

    def refetch(
        symbol: str, *, from_date: date | None, to_date: date | None
    ) -> MinutePullReport:
        with connect_loader(url) as conn:
            try:
                report = run_minute_refetch(
                    conn,
                    client,
                    symbol,
                    first=from_date,
                    last=to_date,
                    now=datetime.now(UTC),
                )
            except (AlpacaTradesError, httpx.HTTPError) as exc:
                # The loop counts these, and stops after too many in a row.
                raise ProviderResponseError(f"{type(exc).__name__}: {exc}") from exc
        rebuilt = report.count(SymbolRebuild.REBUILT)
        return MinutePullReport(rebuilt, len(report.sessions) - rebuilt)

    return refetch


def preview_minute_pull(
    settings: Settings,
    symbols: list[str],
    *,
    first: date | None,
    last: date | None,
    json_output: bool,
) -> None:
    """Say which sessions the pull would rebuild; refuse as the pull does."""
    try:
        with connect_loader(str(settings.timescale_db_url)) as conn:
            windows = read_rebuild_windows(conn, first, last, datetime.now(UTC))
    except RebuildRefusedError as exc:
        print_error(str(exc), json_mode=json_output)
        raise typer.Exit(1) from None
    if json_output:
        counts = {"sessions": len(windows), "symbols": len(symbols)}
        print_result({"dry_run": True, **counts}, json_mode=True)
        return
    print_result(
        f"[dry-run] Would rebuild {len(windows)} session(s),"
        f" {windows[0].session} to {windows[-1].session},"
        f" for {len(symbols)} symbol(s) from Alpaca.",
        json_mode=False,
    )


__all__ = [
    "MinutePullReport",
    "PullReport",
    "build_minute_refetch",
    "preview_minute_pull",
]
