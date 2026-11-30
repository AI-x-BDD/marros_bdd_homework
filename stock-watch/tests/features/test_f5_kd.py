"""Step definitions for features/F5-KD.feature; shared chart steps live in conftest.py."""

from datetime import date

from pytest_bdd import given, parsers, scenarios, then

from .conftest import table, weekdays_from

scenarios("F5-KD.feature")

# The first example's first nine days, reused for TAIEX.
FIRST_NINE = [
    ("100.00", "90.00", "95.00"),
    ("102.00", "92.00", "100.00"),
    ("104.00", "95.00", "103.00"),
    ("106.00", "98.00", "99.00"),
    ("110.00", "100.00", "108.00"),
    ("108.00", "101.00", "102.00"),
    ("105.00", "97.00", "98.00"),
    ("103.00", "96.00", "101.00"),
    ("107.00", "100.00", "105.00"),
]


@given(parsers.parse("{code} 這幾天的最高、最低、收盤是"))
def stock_days(chart_world, code, datatable):
    for row in table(datatable):
        chart_world.save_stock_day(code, date.fromisoformat(row["日期"]), row["最高"], row["最低"], row["收盤"])


@given(parsers.parse("{code} 先連續 9 天收盤 100.00 到 108.00，每天加 1，之後 9 天都是 108.00；每天的開高低收都一樣"))
def rising_then_flat(chart_world, code):
    closes = [f"{100 + i}.00" for i in range(9)] + ["108.00"] * 9
    for day, close in zip(weekdays_from(date(2026, 11, 2), 18), closes, strict=True):
        chart_world.save_stock_day(code, day, close, close, close)


@given("加權指數連續 9 個交易日的最高、最低、收盤，和第一個例子 11/16～11/26 那 9 天一樣")
def index_days(chart_world):
    days = weekdays_from(date(2026, 11, 16), 9)
    chart_world.save_index_days([(d, h, low, c) for d, (h, low, c) in zip(days, FIRST_NINE, strict=True)])


@then("看到這幾天的 KD")
def kd(chart_world, datatable):
    chart_world.check_indicators(datatable, {"K": "k", "D": "d"})
