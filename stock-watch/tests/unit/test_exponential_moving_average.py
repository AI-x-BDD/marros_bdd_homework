from decimal import Decimal

import pytest

from stock_watch.indicators.exponential_moving_average import exponential_moving_average


def _d(*values):
    return [None if v is None else Decimal(v) for v in values]


def test_seeds_with_the_simple_average_then_smooths_by_2_over_n_plus_1():
    result = exponential_moving_average(_d("1", "2", "3", "10"), 3)

    assert result[:2] == [None, None]
    assert result[2] == Decimal("2")
    assert result[3] == Decimal("2") + Decimal("0.5") * (Decimal("10") - Decimal("2"))


def test_lags_a_steady_rise_by_half_the_period_minus_one():
    rising = [Decimal(100 + t) for t in range(40)]

    result = exponential_moving_average(rising, 12)

    assert all(ema == value - Decimal("5.5") for ema, value in zip(result[11:], rising[11:], strict=True))


def test_skips_a_missing_value():
    assert exponential_moving_average(_d("1", None, "2", "3"), 3) == [None, None, None, Decimal("2")]


def test_rejects_a_period_below_one():
    with pytest.raises(ValueError):
        exponential_moving_average([], 0)
