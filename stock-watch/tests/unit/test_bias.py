from decimal import Decimal

import pytest

from stock_watch.indicators.bias import bias


def test_is_the_percentage_the_close_sits_above_or_below_the_average():
    result = bias([Decimal("144"), Decimal("97")], [Decimal("142.1"), Decimal("99.4")])

    assert round(result[0], 4) == Decimal("1.3371")
    assert round(result[1], 4) == Decimal("-2.4145")


def test_is_missing_where_the_close_or_the_average_is():
    assert bias([None, Decimal("10"), Decimal("10")], [Decimal("10"), None, Decimal("0")]) == [None, None, None]


def test_rejects_series_of_different_lengths():
    with pytest.raises(ValueError):
        bias([Decimal("1")], [])
