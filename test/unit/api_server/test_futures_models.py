"""The futures response models (slice 231, TD5).

Catalog models are compared with ``roll_payload``'s dictionaries over sample
dataclasses: equal JSON means equal keys at every level, in order, and equal
values, so the CLI's ``--json`` and the API cannot drift.
"""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import UTC, date, datetime
from typing import Any

import pytest

from manta_trading.api_server.models.futures import (
    AppliedBarParams,
    FuturesBarRecord,
    FuturesBarsResponse,
    TickAccountingRecord,
    TickBlock,
)
from manta_trading.api_server.models.futures_catalog import (
    ActiveLineRecord,
    ContractAnswerRecord,
    FuturesScheduleResponse,
    ScheduleSegmentRecord,
)
from manta_trading.api_server.models.futures_ticks import FuturesTicksResponse
from manta_trading.data.tick.get_plan import (
    ContractTarget,
    DisplaySegment,
    GetPlan,
    Incomplete,
    ProductTarget,
)
from manta_trading.data.tick.line_state import TickLineState, TickUnavailable
from manta_trading.data.tick.roll_payload import (
    _segment_dict,
    active_line_dict,
    contract_dict,
    schedule_dict,
    unresolved_dict,
)
from manta_trading.data.tick.roll_rules import DEFAULT_ROLL_RULE, RollRule
from manta_trading.data.tick.roll_types import (
    ActiveContract,
    ActiveLine,
    NextRoll,
    RollSchedule,
    Segment,
    Unresolved,
)
from manta_trading.data.tick.schema_families import SchemaFamily
from manta_trading.data.tick.tick_accounting import TickAccountingLine
from manta_trading.data.tick.tick_format import ts_text
from manta_trading.data.tick.tick_reads import BAR_COLUMNS, TickWindow
from manta_trading.data.tick.tick_status import TickSessionStatus
from manta_trading.data.tick.time_bar_size import NS_PER_SECOND
from manta_trading.data.tick.time_bar_source import SourceRun

#: 2024-09-18 14:00 UTC plus 123456789 ns: past 2^53, as every 2024 stamp is.
TS_2024 = 1_726_668_000_123_456_789
HOUR_NS = 3_600 * NS_PER_SECOND
ESU4 = ActiveContract(
    session_date=date(2024, 9, 17),
    instrument_id=118,
    raw_symbol="ESU4",
    expiration=datetime(2024, 9, 20, 13, 30, tzinfo=UTC),
    basis_session=date(2024, 9, 16),
    definitions_as_of=date(2024, 12, 31),
    definition_unit_id=7,
    basis_unit_ids=(11, 12),
    basis_family=SchemaFamily.TICK_TIER,
)
ESZ4 = ActiveContract(
    session_date=date(2024, 9, 19),
    instrument_id=183748,
    raw_symbol="ESZ4",
    expiration=datetime(2024, 12, 20, 14, 30, tzinfo=UTC),
    basis_session=date(2024, 9, 18),
    definitions_as_of=date(2024, 12, 31),
    definition_unit_id=7,
    basis_unit_ids=(13,),
    basis_family=SchemaFamily.TICK_TIER,
)
GAP = Unresolved(date(2024, 9, 18), "no volume held for the lag session")
SCHEDULE = RollSchedule("ES", DEFAULT_ROLL_RULE, (ESU4, GAP, ESZ4))


def _json(model: Any) -> Any:
    return json.loads(model.model_dump_json())


def test_bar_fields_are_the_read_columns_in_order() -> None:
    assert tuple(FuturesBarRecord.model_fields) == (
        *BAR_COLUMNS,
        "period_end",
    )


def test_a_contract_answer_equals_contract_dict() -> None:
    assert _json(ContractAnswerRecord.from_answer(ESU4)) == contract_dict(ESU4)


def test_a_schedule_segment_equals_the_schedule_dict_segment() -> None:
    segment = Segment(ESU4.session_date, ESU4.session_date, ESU4)

    assert _json(ScheduleSegmentRecord.from_segment(segment)) == _segment_dict(segment)


def test_the_schedule_equals_schedule_dict() -> None:
    body = _json(FuturesScheduleResponse.from_schedule(SCHEDULE))

    assert body == schedule_dict(SCHEDULE)
    assert body["unresolved"] == [unresolved_dict(GAP)]


@pytest.mark.parametrize(
    "line",
    [
        ActiveLine(
            "ES",
            DEFAULT_ROLL_RULE,
            session_date=ESU4.session_date,
            answer=ESU4,
            next_roll=NextRoll(ESZ4.session_date, ESZ4),
            known_through=date(2024, 9, 25),
            roll_no_later_than=date(2024, 9, 19),
        ),
        ActiveLine(
            "ES", RollRule.parse("c.0"), session_date=GAP.session_date, answer=GAP
        ),
        ActiveLine("ES", DEFAULT_ROLL_RULE, reason="no sessions held for ES"),
        ActiveLine("ES", DEFAULT_ROLL_RULE, error="ESU4 has two definitions"),
    ],
    ids=["contract", "unresolved", "reason", "error"],
)
def test_an_active_line_equals_active_line_dict(line: ActiveLine) -> None:
    assert _json(ActiveLineRecord.from_line(line)) == active_line_dict(line)


def _plan() -> GetPlan:
    return GetPlan(
        target=ProductTarget("ES", DEFAULT_ROLL_RULE),
        start=date(2024, 9, 18),
        end=date(2024, 9, 19),
        segments=(),
        display=(
            DisplaySegment(
                date(2024, 9, 18),
                date(2024, 9, 18),
                "ESZ4",
                1,
                SchemaFamily.BAR_1M,
            ),
        ),
        unresolved=(),
        incomplete=(Incomplete(date(2024, 9, 18), TickSessionStatus.MISSING),),
        definitions_as_of=date(2024, 12, 31),
    )


def _bars(
    plan: GetPlan,
    size: str,
    rows: list[Any],
    runs: tuple[SourceRun, ...] = (),
    instants: tuple[datetime | None, datetime | None] = (None, None),
) -> Any:
    applied = AppliedBarParams.from_plan(plan, size, instants, "json")
    return _json(FuturesBarsResponse.from_plan(plan, list(runs), applied, rows))


def _tick(price: int) -> tuple[Any, ...]:
    return (TS_2024, date(2024, 9, 18), "ESZ4", 1, price, 2, "A")


def _integers(value: Any) -> list[int]:
    if isinstance(value, bool):
        return []
    if isinstance(value, int):
        return [value]
    if isinstance(value, dict):
        return [n for v in value.values() for n in _integers(v)]
    if isinstance(value, list):
        return [n for v in value for n in _integers(v)]
    return []


def test_no_integer_on_the_wire_reaches_2_to_the_53() -> None:
    row = (*_tick(5_950_250_000_000), None, None, None, None, None, None, 9, 0)
    bar = (TS_2024, date(2024, 9, 18), "ESZ4", 1, *[5_950_250_000_000] * 4, 10)

    window = TickWindow(date(2024, 9, 18), 1, "ESZ4", TS_2024, TS_2024 + HOUR_NS)

    ticks = _json(FuturesTicksResponse.from_plan(_plan(), [row], (None, None)))
    bars = _bars(replace(_plan(), segments=(window,)), "1m", [bar])

    assert max(_integers(ticks) + _integers(bars)) < 2**53


def test_from_and_until_are_on_the_wire_under_their_names() -> None:
    bounds = (
        datetime(2024, 9, 18, 14, tzinfo=UTC),
        datetime(2024, 9, 18, 15, tzinfo=UTC),
    )

    body = _json(FuturesTicksResponse.from_plan(_plan(), [], bounds))

    assert (body["from"], body["until"]) == (
        "2024-09-18T14:00:00Z",
        "2024-09-18T15:00:00Z",
    )
    assert "from_" not in body
    assert body["incomplete"] == [{"session_date": "2024-09-18", "status": "missing"}]


@pytest.mark.parametrize("size", ["1s", "15s", "1m", "5m", "90m", "4h", "1d"])
def test_sources_list_each_run_of_sessions(size: str) -> None:
    runs = (
        SourceRun(date(2024, 9, 16), date(2024, 9, 17), "ohlcv-1m"),
        SourceRun(date(2024, 9, 18), date(2024, 9, 18), "ticks"),
    )
    body = _bars(_plan(), size, [], runs)

    assert body["granularity"] == size
    assert "source" not in body
    assert body["sources"] == [
        {
            "first_session": "2024-09-16",
            "last_session": "2024-09-17",
            "source": "ohlcv-1m",
        },
        {
            "first_session": "2024-09-18",
            "last_session": "2024-09-18",
            "source": "ticks",
        },
    ]


def test_applied_echoes_every_parameter_used_defaults_included() -> None:
    """Issue #77: no rule and no range given; the server's choices are echoed."""
    body = _bars(_plan(), "15s", [])

    assert body["applied"] == {
        "granularity": "15s",
        "rule": str(DEFAULT_ROLL_RULE),
        "start": "2024-09-18",
        "end": "2024-09-19",
        "from": None,
        "until": None,
        "format": "json",
    }


def test_a_contract_response_applies_no_rule() -> None:
    plan = replace(_plan(), target=ContractTarget("ESZ4", 1, "ES"))
    instants = (datetime(2024, 9, 18, 14, tzinfo=UTC), None)
    body = _bars(plan, "1m", [], instants=instants)

    assert "rule" not in body["applied"]
    assert body["applied"]["from"] == "2024-09-18T14:00:00Z"


def test_every_segment_of_a_time_series_carries_its_basis() -> None:
    ticks = _json(FuturesTicksResponse.from_plan(_plan(), [], (None, None)))
    bars = _bars(_plan(), "1m", [])
    assert [s["basis"] for s in ticks["segments"]] == ["bar_1m"]
    assert [s["basis"] for s in bars["segments"]] == ["bar_1m"]


def test_a_contract_segment_has_no_basis_and_a_ranked_one_names_its_family() -> None:
    segment = Segment(ESU4.session_date, ESU4.session_date, ESU4)
    assert _json(ScheduleSegmentRecord.from_segment(segment))["basis"] == "tick_tier"
    named = DisplaySegment(date(2024, 9, 18), date(2024, 9, 18), "ESZ4", 1, None)
    plan = replace(_plan(), display=(named,))
    body = _json(FuturesTicksResponse.from_plan(plan, [], (None, None)))
    assert [s["basis"] for s in body["segments"]] == [None]


# -- the time bars' periods (slice 193 D4) ----------------------------------------


def _parsed(text: str) -> int:
    """Nine-digit text back to nanoseconds, for whole-second stamps."""
    return _ns(datetime.fromisoformat(text[:19]).replace(tzinfo=UTC))


def _ns(instant: datetime) -> int:
    return int(instant.timestamp()) * NS_PER_SECOND


def _window(day: date, open_at: datetime, close_at: datetime, iid: int = 1) -> Any:
    return TickWindow(day, iid, "ESZ4", _ns(open_at), _ns(close_at))


def _bar_at(window: TickWindow, stamp_ns: int) -> tuple[Any, ...]:
    price = 5_950_250_000_000
    day, iid = window.session_date, window.instrument_id
    return (stamp_ns, day, window.raw_symbol, iid, *[price] * 4, 10)


def _session_bars(window: TickWindow, width_ns: int) -> list[tuple[Any, ...]]:
    """One row per bucket of the session, stamped from its open."""
    stamps = range(window.open_ns, window.close_ns, width_ns)
    return [_bar_at(window, stamp) for stamp in stamps]


def _periods(
    windows: tuple[TickWindow, ...], size: str, rows: list[tuple[Any, ...]]
) -> list[tuple[str, str]]:
    body = _bars(replace(_plan(), segments=windows), size, rows)
    assert body["stamp"] == "period_start"
    assert all("period_start" not in b for b in body["bars"])
    return [(b["time"], b["period_end"]) for b in body["bars"]]


def _text(year: int, month: int, day: int, hour: int, minute: int = 0) -> str:
    return ts_text(_ns(datetime(year, month, day, hour, minute, tzinfo=UTC)))


#: A regular 23-hour session and an early-close one (13:15 New York).
FULL = _window(
    date(2024, 9, 18),
    datetime(2024, 9, 17, 22, tzinfo=UTC),
    datetime(2024, 9, 18, 21, tzinfo=UTC),
)
EARLY = _window(
    date(2024, 11, 29),
    datetime(2024, 11, 28, 23, tzinfo=UTC),
    datetime(2024, 11, 29, 18, 15, tzinfo=UTC),
)


def test_four_hour_bars_of_a_full_session_end_with_a_three_hour_bar() -> None:
    periods = _periods((FULL,), "4h", _session_bars(FULL, 4 * HOUR_NS))

    assert len(periods) == 6
    lengths = [_parsed(end) - _parsed(start) for start, end in periods]
    assert lengths == [4 * HOUR_NS] * 5 + [3 * HOUR_NS]
    assert periods[-1][1] == ts_text(FULL.close_ns)


def test_the_last_bar_of_an_early_close_ends_at_the_early_close() -> None:
    periods = _periods((EARLY,), "4h", _session_bars(EARLY, 4 * HOUR_NS))

    assert periods[-1] == (_text(2024, 11, 29, 15), _text(2024, 11, 29, 18, 15))


def test_the_session_day_bar_is_open_to_close() -> None:
    periods = _periods((FULL,), "1d", [_bar_at(FULL, FULL.open_ns)])

    assert periods == [(ts_text(FULL.open_ns), ts_text(FULL.close_ns))]


def test_a_bar_stamped_at_the_close_has_a_zero_length_period() -> None:
    periods = _periods((FULL,), "1h", [_bar_at(FULL, FULL.close_ns)])

    assert periods == [(ts_text(FULL.close_ns), ts_text(FULL.close_ns))]


def test_a_width_that_does_not_divide_the_session_ends_short_at_the_close() -> None:
    width = 90 * 60 * NS_PER_SECOND
    periods = _periods((FULL,), "90m", _session_bars(FULL, width))

    start, end = periods[-1]
    assert end == ts_text(FULL.close_ns)
    assert _parsed(end) - _parsed(start) < width


def test_each_contract_of_a_roll_uses_its_own_session_close() -> None:
    second = _window(
        date(2024, 9, 19),
        datetime(2024, 9, 18, 22, tzinfo=UTC),
        datetime(2024, 9, 19, 17, tzinfo=UTC),
        iid=2,
    )
    rows = [_bar_at(FULL, FULL.open_ns), _bar_at(second, second.open_ns)]

    periods = _periods((FULL, second), "1d", rows)

    assert [end for _, end in periods] == [
        ts_text(FULL.close_ns),
        ts_text(second.close_ns),
    ]


def test_a_row_with_no_planned_window_is_an_error() -> None:
    with pytest.raises(KeyError):
        _periods((EARLY,), "1h", [_bar_at(FULL, FULL.open_ns)])


# -- the status tick block's families (slice 305 D8) -----------------------------

_BUCKETS = {"complete": 4, "missing": 1}
_EDGE = datetime(2026, 11, 6, 22, tzinfo=UTC)


def _line(family: str, schema: str | None, **overrides: Any) -> TickAccountingLine:
    fields: dict[str, Any] = {
        "product": "ES",
        "family": family,
        "schema": schema,
        "sessions_in_scope": 5,
        "sessions_complete": 4,
        "buckets": _BUCKETS,
        "records": 9,
        "caught_up": False,
        "source_edge": _EDGE,
        "load_complete_only": False,
        "cross_tier": (),
    }
    return TickAccountingLine(**(fields | overrides))


def test_a_product_record_has_the_tick_tier_figures_and_its_wanted_families() -> None:
    block = TickBlock.from_result(
        [
            _line("tick_tier", "tbbo"),
            _line("statistics", "statistics", caught_up=None, source_edge=None),
        ]
    )
    (product,) = block.products
    assert (product.sessions_complete, product.records) == (4, 9)
    tier, statistics = product.families
    assert (tier.family, tier.schema_name, tier.source_edge) == (
        "tick_tier",
        "tbbo",
        _EDGE,
    )
    assert statistics.caught_up is None and statistics.source_edge is None


def test_a_tick_tier_nothing_wants_is_a_product_but_not_a_family() -> None:
    block = TickBlock.from_result([_line("tick_tier", None, sessions_in_scope=0)])
    (product,) = block.products
    assert product.families == []


def test_a_product_without_one_tick_tier_line_names_the_product() -> None:
    with pytest.raises(ValueError, match="ES: expected one tick-tier"):
        TickBlock.from_result([_line("statistics", "statistics")])


def test_the_json_names_the_schema_key_and_carries_no_cross_tier() -> None:
    block = TickBlock.from_result([_line("tick_tier", "tbbo")])
    body = json.loads(block.model_dump_json(by_alias=True))
    (family,) = body["products"][0]["families"]
    assert family["schema"] == "tbbo" and "schema_name" not in family
    assert "cross_tier" not in family
    assert family["source_edge"] == "2026-11-06T22:00:00Z"


def test_the_231_record_without_families_still_validates() -> None:
    record = TickAccountingRecord.model_validate(
        {
            "product": "ES",
            "sessions_in_scope": 1,
            "sessions_complete": 1,
            "buckets": {"complete": 1},
            "records": 2,
        }
    )
    assert record.families == []


def test_an_unavailable_tick_tier_has_no_products() -> None:
    block = TickBlock.from_result(TickUnavailable(TickLineState.UNREACHABLE, "down"))
    assert (block.state, block.products) == (TickLineState.UNREACHABLE, [])
