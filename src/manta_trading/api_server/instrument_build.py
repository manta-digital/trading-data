"""Build an instrument's metadata from its stored facts (slice 194, D3 to D6).

One function per kind of instrument, each from frozen facts and the market's
profile to the response model. No I/O: ``instrument_reads`` reads the facts, so
every rule here is testable without a database.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from manta_trading.api_server.instrument_profiles import (
    ASSET_CLASS_MARKET,
    KALSHI_CURRENCY,
    KALSHI_TIMEZONE,
    MARKET_MULTIPLIER,
    MONEY_MULTIPLIER_UNITS,
    PROFILES,
    TICKS_TOKEN,
)
from manta_trading.api_server.latest_bars import family_of
from manta_trading.api_server.models.futures_catalog import fixed_text
from manta_trading.api_server.models.instruments import (
    EndKind,
    EventKind,
    InstrumentCalendar,
    InstrumentEndOfLife,
    InstrumentEvent,
    InstrumentField,
    InstrumentLifecycle,
    InstrumentMarket,
    InstrumentResponse,
    InstrumentTerms,
    MarketId,
    ValueType,
)
from manta_trading.constants import CycleGranularity, Granularity
from manta_trading.data.kalshi.serve_catalog import MarketRow
from manta_trading.data.kalshi.serve_timeseries import MarketContext, TapeFacts
from manta_trading.data.tick.catalog_reads import CatalogContract
from manta_trading.data.tick.constants import OUTRIGHT_CLASS
from manta_trading.data.tick.roll_types import utc_from_ns
from manta_trading.market.instrument_facts import InstrumentFacts

__all__ = [
    "CalendarFacts",
    "FuturesHeld",
    "KalshiFacts",
    "contract_instrument",
    "equity_instrument",
    "kalshi_instrument",
    "product_instrument",
]


@dataclass(frozen=True)
class CalendarFacts:
    """A trading calendar and the sessions it holds."""

    calendar_id: str
    zone: ZoneInfo
    has_extended_hours: bool
    first_session: date
    last_session: date
    holidays_seeded_through: date


@dataclass(frozen=True)
class FuturesHeld:
    """The open instant (UTC) of the first session held in each ledger; ``None``
    when that ledger holds nothing."""

    ticks: datetime | None
    provider_bars: datetime | None


@dataclass(frozen=True)
class KalshiFacts:
    """What a Kalshi market's row does not say about it."""

    price_steps: Sequence[str]
    context: MarketContext
    tape: TapeFacts | None
    tape_excluded: bool


# -- shared parts --------------------------------------------------------------


def _market(
    market_id: MarketId, timezone: str, calendar: InstrumentCalendar | None
) -> InstrumentMarket:
    profile = PROFILES[market_id]
    return InstrumentMarket(
        market_id=market_id,
        timezone=timezone,
        calendar=calendar,
        bar_stamping=profile.bar_stamping,
        adjustment_bases=list(profile.adjustment_bases),
        continuity=profile.continuity,
    )


def _calendar_market(market_id: MarketId, calendar: CalendarFacts) -> InstrumentMarket:
    """A market with a calendar. The held span is the widest range the calendar
    sessions route answers: it refuses past the holiday bound as well."""
    held = InstrumentCalendar(
        calendar_id=calendar.calendar_id,
        has_extended_hours=calendar.has_extended_hours,
        held_from=calendar.first_session,
        held_through=min(calendar.last_session, calendar.holidays_seeded_through),
    )
    return _market(market_id, str(calendar.zone), held)


def _fields(market_id: MarketId) -> list[InstrumentField]:
    return [
        InstrumentField(
            name=field.name, value_type=ValueType.FLOAT64, is_price=field.is_price
        )
        for field in PROFILES[market_id].fields
    ]


def _served_from(
    market_id: MarketId,
    bar_start: Callable[[Granularity], datetime | None],
    ticks: datetime | None = None,
) -> dict[str, datetime | None]:
    """The market's tokens in profile order, each with its bound."""
    profile = PROFILES[market_id]
    served = {str(token): bar_start(token) for token in profile.bar_tokens}
    if profile.has_ticks:
        served[TICKS_TOKEN] = ticks
    return served


def _decimal_text(value: Decimal | None) -> str | None:
    """The value as stored, trailing zeros kept, never in exponent form."""
    return None if value is None else format(value, "f")


def _utc(instant: datetime | None) -> datetime | None:
    return None if instant is None else instant.astimezone(UTC)


def _day_start(day: date, zone: ZoneInfo | None = None) -> datetime:
    """00:00 of ``day`` in ``zone`` (UTC when not given), as a UTC instant."""
    return datetime.combine(day, time.min, tzinfo=zone or UTC).astimezone(UTC)


# -- equities and indexes ------------------------------------------------------


def _delisting(facts: InstrumentFacts, zone: ZoneInfo) -> InstrumentEndOfLife | None:
    """The day after the last daily bar, in the calendar's own zone: that day's
    post-market can run past 00:00 UTC."""
    if not facts.delisted:
        return None
    last = facts.delisted_date
    return InstrumentEndOfLife(
        kind=EndKind.DELISTING,
        time=None if last is None else _day_start(last + timedelta(days=1), zone),
        price=None,
    )


def equity_instrument(
    facts: InstrumentFacts,
    calendar: CalendarFacts,
    ranges: Mapping[CycleGranularity, tuple[date, date]],
) -> InstrumentResponse:
    """An ``instruments`` row, equity or index. ``ranges`` is the first and last
    data date per bar family; a family that holds nothing is absent."""
    market_id = ASSET_CLASS_MARKET[facts.asset_class]
    listed = facts.first_listing_date

    def bar_start(token: Granularity) -> datetime | None:
        held = ranges.get(family_of(token))
        return None if held is None else _day_start(held[0])

    return InstrumentResponse(
        instrument_id=facts.symbol,
        market=_calendar_market(market_id, calendar),
        terms=InstrumentTerms(
            tick_size=_decimal_text(facts.tick_size),
            lot_size=_decimal_text(facts.lot_size),
            multiplier=MARKET_MULTIPLIER[market_id],
            currency=facts.currency,
        ),
        lifecycle=InstrumentLifecycle(
            end_of_life=_delisting(facts, calendar.zone),
            events=[
                InstrumentEvent(
                    kind=EventKind.LISTING,
                    time=None if listed is None else _day_start(listed),
                )
            ],
        ),
        continuous=False,
        fields=_fields(market_id),
        served_from=_served_from(market_id, bar_start),
    )


# -- futures -------------------------------------------------------------------


def _contract_terms(contract: CatalogContract) -> InstrumentTerms:
    """The multiplier is the unit quantity, and only for the units whose price
    is money per unit; the definition's own multiplier field is never filled."""
    is_money = contract.unit_of_measure in MONEY_MULTIPLIER_UNITS
    return InstrumentTerms(
        tick_size=fixed_text(contract.min_price_increment),
        lot_size=None,
        multiplier=fixed_text(contract.unit_of_measure_qty) if is_money else None,
        currency=contract.currency,
    )


def _shared(values: Sequence[str | None]) -> str | None:
    """The one value they all have, or ``None``."""
    distinct = set(values)
    return distinct.pop() if len(distinct) == 1 else None


def _product_terms(contracts: Sequence[CatalogContract]) -> InstrumentTerms:
    """What the product's outrights agree on, term by term."""
    outrights = [
        _contract_terms(contract)
        for contract in contracts
        if contract.instrument_class == OUTRIGHT_CLASS
    ]
    return InstrumentTerms(
        tick_size=_shared([terms.tick_size for terms in outrights]),
        lot_size=_shared([terms.lot_size for terms in outrights]),
        multiplier=_shared([terms.multiplier for terms in outrights]),
        currency=_shared([terms.currency for terms in outrights]),
    )


def _futures_served(
    market_id: MarketId, held: FuturesHeld
) -> dict[str, datetime | None]:
    """Bars of every size are cut from ticks or provider bars, whichever is
    held, so they start at the earlier of the two."""
    starts = [start for start in (held.ticks, held.provider_bars) if start is not None]
    bars = min(starts, default=None)
    return _served_from(market_id, lambda _token: bars, held.ticks)


def contract_instrument(
    symbol: str, contract: CatalogContract, calendar: CalendarFacts, held: FuturesHeld
) -> InstrumentResponse:
    """One futures contract, outright or spread, by its exchange symbol."""
    market_id = MarketId.CME_FUTURES
    expiration = utc_from_ns(contract.expiration_ns)
    return InstrumentResponse(
        instrument_id=symbol,
        market=_calendar_market(market_id, calendar),
        terms=_contract_terms(contract),
        lifecycle=InstrumentLifecycle(
            end_of_life=InstrumentEndOfLife(
                kind=EndKind.SETTLEMENT, time=expiration, price=None
            ),
            events=[
                InstrumentEvent(
                    kind=EventKind.ACTIVATION, time=utc_from_ns(contract.activation_ns)
                ),
                InstrumentEvent(kind=EventKind.EXPIRY, time=expiration),
            ],
        ),
        continuous=False,
        fields=_fields(market_id),
        served_from=_futures_served(market_id, held),
    )


def product_instrument(
    product: str,
    contracts: Sequence[CatalogContract],
    calendar: CalendarFacts,
    held: FuturesHeld,
) -> InstrumentResponse:
    """A futures product: the series its contracts roll through."""
    market_id = MarketId.CME_FUTURES
    return InstrumentResponse(
        instrument_id=product,
        market=_calendar_market(market_id, calendar),
        terms=_product_terms(contracts),
        lifecycle=InstrumentLifecycle(end_of_life=None, events=[]),
        continuous=True,
        fields=_fields(market_id),
        served_from=_futures_served(market_id, held),
    )


# -- Kalshi --------------------------------------------------------------------


def _result(market: MarketRow) -> InstrumentEndOfLife | None:
    """Set once Kalshi has settled the market; an outcome that is determined
    and not settled can still change."""
    if market.settlement_ts is None:
        return None
    return InstrumentEndOfLife(
        kind=EndKind.RESULT,
        time=_utc(market.settlement_ts),
        price=_decimal_text(market.settlement_value_dollars),
    )


def kalshi_instrument(market: MarketRow, facts: KalshiFacts) -> InstrumentResponse:
    """One Kalshi market. It has no calendar: it is always open."""
    market_id = MarketId.KALSHI
    candles = _utc(facts.context.candle_coverage_from)
    tape = None if facts.tape is None else _utc(facts.tape.coverage_from)
    return InstrumentResponse(
        instrument_id=market.ticker,
        market=_market(market_id, KALSHI_TIMEZONE, None),
        terms=InstrumentTerms(
            tick_size=_shared(facts.price_steps),
            lot_size=None,
            multiplier=MARKET_MULTIPLIER[market_id],
            currency=KALSHI_CURRENCY,
        ),
        lifecycle=InstrumentLifecycle(
            end_of_life=_result(market),
            events=[
                InstrumentEvent(
                    kind=EventKind.TRADING_OPEN, time=_utc(market.open_time)
                ),
                InstrumentEvent(
                    kind=EventKind.TRADING_CLOSE, time=_utc(market.close_time)
                ),
            ],
        ),
        continuous=False,
        fields=_fields(market_id),
        served_from=_served_from(
            market_id,
            lambda _token: candles,
            None if facts.tape_excluded else tape,
        ),
    )
