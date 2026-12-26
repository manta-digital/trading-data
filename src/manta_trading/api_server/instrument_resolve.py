"""Find which markets hold an instrument id (slice 194, D1 and D2).

An id can name instruments in two markets: ``ES`` is a futures product and an
equity. The lookups return every match and :func:`pick` decides, so no market
silently wins. The tick database is asked only for an id that can be a futures
contract.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import psycopg
from fastapi import HTTPException

from manta_trading.api_server.admission import ambiguous_instrument, not_found
from manta_trading.api_server.instrument_profiles import ASSET_CLASS_MARKET
from manta_trading.api_server.models.instruments import MarketId
from manta_trading.data.kalshi.serve_catalog import MarketRow, fetch_market
from manta_trading.data.tick.get_plan import (
    ContractNotFound,
    ContractTarget,
    resolve_contract,
)
from manta_trading.data.tick.manifest_reads import Conn
from manta_trading.data.tick.universe import TICK_UNIVERSE, TickUniverseEntry
from manta_trading.market.instrument_facts import (
    InstrumentDataError,
    InstrumentFacts,
    instrument_facts,
)

__all__ = [
    "ContractMatch",
    "EquityMatch",
    "KalshiMatch",
    "Match",
    "ProductMatch",
    "can_be_contract",
    "contract_matches",
    "instrument_not_found",
    "pick",
    "primary_matches",
    "product_matches",
]


@dataclass(frozen=True)
class EquityMatch:
    """An ``instruments`` row, equity or index."""

    facts: InstrumentFacts

    @property
    def market_id(self) -> MarketId:
        return ASSET_CLASS_MARKET[self.facts.asset_class]


@dataclass(frozen=True)
class ProductMatch:
    """A futures product."""

    entry: TickUniverseEntry

    @property
    def product(self) -> str:
        return self.entry.product

    @property
    def market_id(self) -> MarketId:
        return MarketId.CME_FUTURES


@dataclass(frozen=True)
class ContractMatch:
    """A futures contract, outright or spread."""

    target: ContractTarget

    @property
    def product(self) -> str:
        return self.target.product

    @property
    def market_id(self) -> MarketId:
        return MarketId.CME_FUTURES


@dataclass(frozen=True)
class KalshiMatch:
    """A Kalshi market."""

    row: MarketRow

    @property
    def market_id(self) -> MarketId:
        return MarketId.KALSHI


type Match = EquityMatch | ProductMatch | ContractMatch | KalshiMatch

_INSTRUMENTS_MARKETS = frozenset(ASSET_CLASS_MARKET.values())


def _searched(market: MarketId | None, candidate: MarketId) -> bool:
    """Whether a request for ``market`` (all when ``None``) covers ``candidate``."""
    return market is None or market is candidate


def primary_matches(
    conn: psycopg.Connection[Any], instrument_id: str, market: MarketId | None
) -> list[Match]:
    """The matches in the primary database. Reads only the tables that hold
    ``market``, or both when it is ``None``."""
    matches: list[Match] = []
    if any(_searched(market, held) for held in _INSTRUMENTS_MARKETS):
        rows = [EquityMatch(facts) for facts in instrument_facts(conn, instrument_id)]
        matches += [row for row in rows if _searched(market, row.market_id)]
    if _searched(market, MarketId.KALSHI):
        row = fetch_market(conn, instrument_id)
        if row is not None:
            matches.append(KalshiMatch(row))
    return matches


def product_matches(instrument_id: str, market: MarketId | None) -> list[Match]:
    """The futures product ``instrument_id`` names, if any. No query."""
    if not _searched(market, MarketId.CME_FUTURES):
        return []
    return [
        ProductMatch(entry) for entry in TICK_UNIVERSE if entry.product == instrument_id
    ]


def can_be_contract(instrument_id: str, market: MarketId | None) -> bool:
    """Whether the id has the form every stored contract symbol has, spreads
    included: it starts with a product code and contains a digit."""
    return (
        _searched(market, MarketId.CME_FUTURES)
        and instrument_id.startswith(tuple(entry.product for entry in TICK_UNIVERSE))
        and any(character.isdigit() for character in instrument_id)
    )


async def contract_matches(conn: Conn, instrument_id: str) -> list[Match]:
    """The futures contract ``instrument_id`` names, if any.

    Raises:
        ContractAmbiguous: the symbol names more than one contract.
    """
    try:
        return [ContractMatch(await resolve_contract(conn, instrument_id))]
    except ContractNotFound:
        # Not an error here: the id can still name an instrument in another
        # market. ``tick_errors`` would answer 404 before that is known.
        return []


def pick(instrument_id: str, matches: Sequence[Match]) -> Match:
    """The one match.

    Raises:
        HTTPException: ``404`` when there is none.
        InstrumentDataError: two matches are in one market.
        Refusal: ``422`` when the matches are in several markets.
    """
    if not matches:
        raise instrument_not_found(instrument_id)
    found = [match.market_id for match in matches]
    markets = [market for market in MarketId if market in found]
    repeated = [market for market in markets if found.count(market) > 1]
    if repeated:
        raise InstrumentDataError(
            f"{instrument_id!r} has more than one row in {', '.join(repeated)}; "
            "a symbol names one instrument per market"
        )
    if len(markets) > 1:
        raise ambiguous_instrument(instrument_id, markets)
    return matches[0]


def instrument_not_found(instrument_id: str) -> HTTPException:
    """The ``404`` of this route. Returned, like ``admission.not_found``."""
    return not_found("Instrument", instrument_id)
