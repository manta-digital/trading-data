"""The factor of a day, and the spans a change of splits rescales (195 D3)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from fractions import Fraction

import pytest

from manta_trading.data.adjustment.k_factor import Split
from manta_trading.data.adjustment.split_store import _rescaled_spans, volume_factor

MAY, JUNE, JULY = date(2024, 5, 1), date(2024, 6, 10), date(2024, 7, 15)


def split(day: date, to: str, from_: str = "1") -> Split:
    return Split("AAA", day, Decimal(to), Decimal(from_))


@pytest.mark.parametrize(
    ("day", "factor"),
    [
        (date(2024, 4, 30), Fraction(4, 5)),
        (MAY, Fraction(1, 5)),  # the ex-date itself trades in new shares
        (date(2024, 6, 9), Fraction(1, 5)),
        (JUNE, Fraction(1)),
        (date(2024, 12, 31), Fraction(1)),
    ],
)
def test_the_factor_is_the_product_of_the_later_splits(
    day: date, factor: Fraction
) -> None:
    assert volume_factor([split(JUNE, "1", "5"), split(MAY, "4")], day) == factor


def test_a_fractional_ratio_is_exact() -> None:
    factor = volume_factor([split(MAY, "1.0234")], date(2020, 1, 2))
    assert factor == Fraction(10234, 10000)


def test_a_ratio_that_is_not_positive_is_refused() -> None:
    with pytest.raises(ValueError, match="not positive"):
        volume_factor([split(MAY, "0")], JUNE)


def test_the_same_splits_rescale_nothing() -> None:
    splits = [split(MAY, "4"), split(JUNE, "1", "20")]
    assert _rescaled_spans(splits, list(reversed(splits))) == []


def test_a_new_split_rescales_every_day_before_it() -> None:
    old = [split(MAY, "4")]
    new = [*old, split(JULY, "2")]
    assert _rescaled_spans(old, new) == [(None, JULY, Fraction(2))]


def test_a_moved_split_rescales_only_the_days_between() -> None:
    spans = _rescaled_spans([split(MAY, "4")], [split(JUNE, "4")])
    assert spans == [(MAY, JUNE, Fraction(4))]
