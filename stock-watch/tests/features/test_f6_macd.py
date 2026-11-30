"""Step definitions for features/F6-MACD.feature; shared chart steps live in conftest.py."""

from datetime import date
from decimal import Decimal

from pytest_bdd import given, parsers, scenarios, then

from .conftest import weekdays_from

scenarios("F6-MACD.feature")

RISE = "連續 35 個交易日的收盤是 101.00、102.00，一路到 135.00；每天最高比收盤高 2.00、最低比收盤低 4.00"
# 2026-10-12 to 11-27 is exactly 35 weekdays.
DAYS = weekdays_from(date(2026, 10, 12), 35)


def _rising_days():
    for day, t in zip(DAYS, range(1, 36), strict=True):
        close = Decimal(100 + t)
        yield day, f"{close + 2:.2f}", f"{close - 4:.2f}", f"{close:.2f}"


@given(parsers.parse("{code} " + RISE))
def stock_rises(chart_world, code):
    for day, high, low, close in _rising_days():
        chart_world.save_stock_day(code, day, high, low, close)


@given("加權指數" + RISE)
def index_rises(chart_world):
    chart_world.save_index_days(list(_rising_days()))


@given("第 35 天的最高改成比收盤高 20.00，收盤不變")
def long_upper_wick(chart_world):
    day, _, low, close = list(_rising_days())[-1]
    chart_world.save_stock_day("5483", day, f"{Decimal(close) + 20:.2f}", low, close)


@then("看到這幾天的 MACD")
def macd(chart_world, datatable):
    chart_world.check_indicators(datatable, {"DIF": "dif", "MACD": "macd", "OSC": "osc"})
