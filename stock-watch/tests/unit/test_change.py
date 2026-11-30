from decimal import Decimal

from stock_watch.watchlist.change import change_percent


def test_is_the_change_over_the_previous_close_in_percent():
    assert change_percent(Decimal("7.50"), Decimal("141.50")) == Decimal("7.50") / Decimal("141.50") * 100
    assert round(change_percent(Decimal("-0.20"), Decimal("300.00")), 2) == Decimal("-0.07")


def test_is_missing_without_a_change_or_a_previous_close():
    assert change_percent(None, Decimal("100")) is None
    assert change_percent(Decimal("1"), None) is None
    assert change_percent(Decimal("1"), Decimal("0")) is None
