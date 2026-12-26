"""Response models and vocabularies for the instrument metadata route (194).

One shape for every market. No field has a default, so every key is present in
every response and an unknown fact is an explicit ``null``. This module imports
neither ``admission`` nor ``responses``, which both need :class:`MarketId`.
"""

from __future__ import annotations

from datetime import date, datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from manta_trading.constants import BarStamp

__all__ = [
    "AdjustmentBasis",
    "Continuity",
    "EndKind",
    "EventKind",
    "InstrumentCalendar",
    "InstrumentEndOfLife",
    "InstrumentEvent",
    "InstrumentField",
    "InstrumentLifecycle",
    "InstrumentMarket",
    "InstrumentResponse",
    "InstrumentTerms",
    "MarketId",
    "ValueType",
]


class MarketId(StrEnum):
    """A market. Together with `instrument_id` it identifies an instrument."""

    # Declaration order is the order an ambiguity refusal lists markets in.
    US_EQUITY = "us_equity"
    INDEX = "index"
    CME_FUTURES = "cme_futures"
    KALSHI = "kalshi"


class AdjustmentBasis(StrEnum):
    """What prices are adjusted for: nothing, or splits and dividends."""

    RAW = "raw"
    SPLIT_DIVIDEND = "split_dividend"


class Continuity(StrEnum):
    """How a series in a market continues over time: one instrument adjusted for
    corporate actions, contracts that roll, or contracts that expire."""

    ADJUSTED = "adjusted"
    ROLLING = "rolling"
    EXPIRING = "expiring"


class EndKind(StrEnum):
    """How an instrument's life ends."""

    DELISTING = "delisting"
    SETTLEMENT = "settlement"
    RESULT = "result"


class EventKind(StrEnum):
    """A dated point in an instrument's life."""

    LISTING = "listing"
    ACTIVATION = "activation"
    EXPIRY = "expiry"
    TRADING_OPEN = "trading_open"
    TRADING_CLOSE = "trading_close"


class ValueType(StrEnum):
    """The type to hold a field's value in. It does not describe the encoding on
    the wire, which each data route states for itself."""

    FLOAT64 = "float64"


class _Documented(BaseModel):
    """Attribute docstrings are the published field descriptions."""

    model_config = ConfigDict(use_attribute_docstrings=True)


class InstrumentCalendar(_Documented):
    """The trading calendar, and the dates its sessions can be asked for."""

    calendar_id: str
    """The id `/api/v1/calendars/{calendar_id}/sessions` takes. Never null."""
    has_extended_hours: bool
    """Whether any session has hours outside the regular ones. Never null."""
    held_from: date
    """The first date the sessions route answers for. Never null."""
    held_through: date
    """The last date the sessions route answers for. Never null."""


class InstrumentMarket(_Documented):
    """The market an instrument trades on, and how its series are built."""

    market_id: MarketId
    """The market. Never null."""
    timezone: str
    """IANA time zone of the market's trading day. Never null."""
    calendar: InstrumentCalendar | None
    """The trading calendar. Null means the market is always open."""
    bar_stamping: BarStamp
    """Which end of its period a bar's stamp is. Never null."""
    adjustment_bases: list[AdjustmentBasis]
    """The price adjustments served, one or more. Never null."""
    continuity: Continuity
    """How the market's series continue over time. Never null."""


class InstrumentTerms(_Documented):
    """The contract terms, as decimal text."""

    tick_size: str | None
    """The smallest price step. Null when it is not known, or not one value."""
    lot_size: str | None
    """The trading lot. Null when it is not known or does not apply."""
    multiplier: str | None
    """Money per one point of price. Null when it is not known or does not
    apply."""
    currency: str | None
    """The currency of the prices. Null when it is not known, or not one
    value."""


class InstrumentEndOfLife(_Documented):
    """The end of an instrument's life, past or scheduled."""

    kind: EndKind
    """How it ends. Never null."""
    time: datetime | None
    """When it ends. Null when the end is known and its time is not."""
    price: str | None
    """The final value, as decimal text. Null when it is not held."""


class InstrumentEvent(_Documented):
    """One dated point in an instrument's life."""

    kind: EventKind
    """What happens. Never null."""
    time: datetime | None
    """When it happens. Null when the time is not known."""


class InstrumentLifecycle(_Documented):
    """When an instrument starts, and when and how it ends."""

    end_of_life: InstrumentEndOfLife | None
    """The end. Null when the instrument has none, or none is known yet."""
    events: list[InstrumentEvent]
    """The market's events, always the same kinds for one kind of instrument.
    Empty when it has none; never null."""


class InstrumentField(_Documented):
    """One value a bar, candle or trade of this instrument carries."""

    name: str
    """The name, the same in every market. Never null."""
    value_type: ValueType
    """The type to hold the value in. Never null."""
    is_price: bool
    """Whether it is a price, rather than a size or a count. Never null."""


class InstrumentResponse(_Documented):
    """What an instrument is, and what is held for it. Every key is always
    present; `null` states that a fact is not known or does not apply."""

    instrument_id: str
    """The id the data routes take. Never null."""
    market: InstrumentMarket
    """The market it trades on. Never null."""
    terms: InstrumentTerms
    """The contract terms. Never null; each term may be."""
    lifecycle: InstrumentLifecycle
    """When it starts and ends. Never null."""
    continuous: bool
    """Whether it is a series stitched from several contracts. Never null."""
    fields: list[InstrumentField]
    """The values served for this market. Never null."""
    served_from: dict[str, datetime | None]
    """For each granularity token, an instant before which nothing is held. It
    is a lower bound, not a promise of a row at that instant. Null means nothing
    is held. The tokens are fixed per market."""
