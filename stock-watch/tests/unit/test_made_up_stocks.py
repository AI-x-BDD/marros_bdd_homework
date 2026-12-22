from datetime import date, timedelta
from decimal import Decimal

from stock_watch.sample_data.made_up_stocks import flat_price, newly_listed, suspended

# Every weekday from 2026-07-01 to 2026-12-18.
TRADING_DAYS = [
    d for d in (date(2026, 7, 1) + timedelta(days=i) for i in range(171)) if d.weekday() < 5
]


def test_the_newly_listed_stock_has_only_the_last_12_days():
    days = newly_listed(TRADING_DAYS)
    assert [d.data_date for d in days] == TRADING_DAYS[-12:]
    assert days[-1].data_date == date(2026, 12, 18)


def test_the_newly_listed_stock_has_valid_candles():
    days = newly_listed(TRADING_DAYS)
    assert days
    for day in days:
        assert day.low <= min(day.open, day.close) <= max(day.open, day.close) <= day.high


def test_the_flat_stock_never_moves():
    days = flat_price(TRADING_DAYS)
    assert len(days) == 60
    assert {(d.open, d.high, d.low, d.close) for d in days} == {(Decimal(20),) * 4}


def test_the_suspended_stock_does_not_trade_in_october():
    october = [d for d in suspended(TRADING_DAYS) if d.data_date.month == 10]
    assert len(october) == 22
    assert {(d.open, d.high, d.low, d.close, d.trading_shares) for d in october} == {(None, None, None, None, 0)}


def test_the_suspended_stock_misses_one_tuesday():
    closes = {d.data_date: d.close for d in suspended(TRADING_DAYS)}
    assert closes[date(2026, 12, 8)] is None
    assert closes[date(2026, 12, 7)] is not None
    assert closes[date(2026, 12, 9)] is not None


def test_made_up_days_say_so():
    for stock in (newly_listed, flat_price, suspended):
        days = stock(TRADING_DAYS)
        assert days
        assert all(d.raw == {"made_up": True} for d in days)


def test_change_is_measured_from_the_last_traded_close():
    days = [d for d in suspended(TRADING_DAYS) if d.close is not None]
    assert days[0].change is None
    assert all(b.change == b.close - a.close for a, b in zip(days, days[1:], strict=False))
