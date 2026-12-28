"""The minute pass as ``mt data daemon run`` wires it (slice 180 D10)."""

from __future__ import annotations

import asyncio
from datetime import datetime

from manta_trading.config import Settings
from manta_trading.data.acquisition.alpaca_minutes.ledger import SessionLoad
from manta_trading.data.acquisition.alpaca_minutes.loader import connect_loader
from manta_trading.data.acquisition.alpaca_minutes.pull import choose_workers
from manta_trading.data.acquisition.daemon.minute_pass import MinutePass
from manta_trading.data.acquisition.daemon.pass_run_recorder import PassRunRecorder
from manta_trading.data.acquisition.daemon.stop_request import StopRequest
from manta_trading.data.historical_minute.alpaca_trades import AlpacaTradesClient
from manta_trading.logging import get_logger

_logger = get_logger(__name__)


def build_minute_pass(
    settings: Settings,
    client: AlpacaTradesClient,
    recorder: PassRunRecorder | None,
    *,
    verbose: bool,
) -> MinutePass:
    """The pass for these settings; opens nothing."""
    url = str(settings.timescale_db_url)

    def workers(stop: StopRequest) -> int:
        allowed = asyncio.run(client.read_request_limit(stop.should_continue))
        count = choose_workers(allowed)
        _logger.info("Alpaca allows %d requests a minute: %d at a time", allowed, count)
        return count

    return MinutePass(
        connect=lambda: connect_loader(url),
        client=client,
        recorder=recorder,
        on_load=_print_load if verbose else None,
        workers=workers,
    )


def _print_load(load: SessionLoad) -> None:
    now = datetime.now().strftime("%Y%m%d-%H:%M:%S")
    print(
        f"{load.session}  {load.status:<9} {now}  {load.symbols:,} symbols,"
        f" {load.symbols_kept:,} of them unchanged, {load.bars:,} bars"
    )


__all__ = ["build_minute_pass"]
