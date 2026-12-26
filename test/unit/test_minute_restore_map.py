"""The symbol map of the minute restore (slice 179, D3), without a database."""

from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any

import pytest
from script_loader import load_script

restore_map: Any = load_script("minute_restore_map")
Instrument = restore_map.Instrument
BarDates = restore_map.BarDates
Refused = restore_map.MinuteRestoreRefused

APAC = Instrument(585, "APAC", date(2021, 9, 14), None)
APAC_SPLIT = Instrument(585, "APAC", date(2024, 4, 3), None)
APAC_TWIN = Instrument(32152, "APAC_old2", date(2021, 9, 14), date(2024, 4, 2))


def test_refusal_is_a_failed_step_of_the_step_runner() -> None:
    assert issubclass(Refused, load_script("cutover_172_build").BuildRefused)


def test_rename_split_and_neither() -> None:
    ant = Instrument(1, "ANT", date(2002, 3, 12), date(2006, 6, 8))
    ibm = Instrument(2, "IBM", date(1962, 1, 2), None)
    renamed = Instrument(1, "ANT_old", ant.first_data_date, ant.delisted_date)
    holder = Instrument(40000, "ANT", date(2026, 11, 18), None)

    result = restore_map.build_map(
        [ant, ibm, APAC], [renamed, holder, ibm, APAC_SPLIT, APAC_TWIN], []
    )

    assert [(m.old_symbol, m.new_symbol, m.before) for m in result.renames] == [
        ("ANT", "ANT_old", None)
    ]
    # 2024-04-02 ends at midnight ET, four hours after 00:00 UTC in summer.
    assert [(m.old_symbol, m.new_symbol, m.before) for m in result.splits] == [
        ("APAC", "APAC_old2", datetime(2024, 4, 3, 4, tzinfo=UTC))
    ]


def test_split_without_a_twin_is_refused() -> None:
    with pytest.raises(Refused, match="APAC: split needs one twin, found none"):
        restore_map.build_map([APAC], [APAC_SPLIT], [])


def test_split_with_two_twins_is_refused() -> None:
    other = Instrument(32153, "APAC_old3", date(2021, 9, 14), date(2023, 1, 5))
    with pytest.raises(Refused, match="found APAC_old2, APAC_old3"):
        restore_map.build_map([APAC], [APAC_SPLIT, APAC_TWIN, other], [])


def test_older_company_and_twin_already_in_the_backup_are_not_the_twin() -> None:
    older = Instrument(32285, "APAC_old1", date(1997, 12, 31), date(2011, 10, 14))
    known = Instrument(13246, "APAC_old", date(2021, 9, 14), date(2023, 1, 5))
    result = restore_map.build_map(
        [APAC, known], [APAC_SPLIT, APAC_TWIN, older, known], []
    )
    assert [m.new_symbol for m in result.splits] == ["APAC_old2"]


def test_every_offending_symbol_is_named() -> None:
    backup = [
        Instrument(1, "ABC", date(2010, 1, 4), None),
        Instrument(2, "GONE", date(2010, 1, 4), None),
        APAC,
    ]
    production = [Instrument(1, "ABD", date(2010, 1, 4), None), APAC_SPLIT]
    with pytest.raises(Refused) as caught:
        restore_map.build_map(backup, production, [])
    for text in ("ABC: renamed to ABD", "GONE: its instrument is gone", "APAC: split"):
        assert text in str(caught.value)


@pytest.mark.parametrize(
    "holder",
    [
        Instrument(9, "OLDW", date(2020, 1, 3), None),
        Instrument(9, "OLDW", date(2019, 1, 2), date(2021, 6, 29)),
        Instrument(9, "OLDW", None, None),
    ],
)
def test_bars_outside_their_instruments_dates_are_refused(holder: Any) -> None:
    bars = BarDates("OLDW", date(2020, 1, 2), date(2021, 6, 30))
    with pytest.raises(Refused, match="OLDW: bars 2020-01-02..2021-06-30"):
        restore_map.build_map([], [holder], [bars])


@pytest.mark.parametrize(
    "production",
    [
        [Instrument(9, "OLDW", date(2020, 1, 2), date(2021, 6, 30))],
        [Instrument(9, "OLDW", date(2019, 1, 2), None)],
        [],
    ],
)
def test_bars_inside_or_without_an_instrument_keep_their_symbol(
    production: list[Any],
) -> None:
    bars = BarDates("OLDW", date(2020, 1, 2), date(2021, 6, 30))
    assert restore_map.build_map([], production, [bars]).moves == ()
