from decimal import Decimal

import pytest

from stock_watch.indicators.moving_average import simple_moving_average


def _d(*values):
    return [None if v is None else Decimal(v) for v in values]


def test_averages_the_latest_values_once_there_are_enough():
    assert simple_moving_average(_d("140.00", "141.00", "142.50", "143.00", "144.00", "149.00"), 5) == [
        None,
        None,
        None,
        None,
        Decimal("142.1"),
        Decimal("143.9"),
    ]


def test_keeps_full_precision_for_display_rounding_later():
    assert simple_moving_average(_d("10.00", "10.01", "10.01"), 3)[-1] == Decimal("30.02") / 3


def test_skips_a_missing_value_instead_of_counting_it_as_zero():
    result = simple_moving_average(_d("70", "71", None, "72", "73", "74"), 5)

    assert result == [None, None, None, None, None, Decimal("72")]


def test_period_one_is_the_value_itself():
    assert simple_moving_average(_d("1.5", None, "2"), 1) == _d("1.5", None, "2")


def test_rejects_a_period_below_one():
    with pytest.raises(ValueError):
        simple_moving_average([], 0)
