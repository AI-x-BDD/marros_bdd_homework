"""Step definitions for features/F7-自選清單.feature; shared site steps live in conftest.py."""

from datetime import date
from decimal import Decimal

from pytest_bdd import given, parsers, scenarios, then, when

from .conftest import table

scenarios("F7-自選清單.feature")

DAY = r"(?P<day>\d{4}-\d\d-\d\d)"
NAMES = {"5483": "中美晶", "1565": "精華", "1259": "安心"}
COLUMNS = {"收盤": "close", "漲跌": "change", "漲跌幅": "change_percent"}


def _codes(text: str) -> list[str]:
    return text.split("、")


# --- Given -----------------------------------------------------------------


@given(parsers.re(rf"存了 (?P<code>\d{{4}}) (?P<name>\S+?)在 {DAY} 的收盤 (?P<close>[\d.]+)、漲跌 (?P<change>[+-][\d.]+)"))
def stock_close(chart_world, code, name, day, close, change):
    chart_world.save_stock_day(code, date.fromisoformat(day), close, close, close, CompanyName=name, Change=change)


@given(parsers.re(rf"存了 (?P<code>\d{{4}}) (?P<name>\S+?)在 {DAY} 沒有整股成交"))
def stock_untraded(chart_world, code, name, day):
    chart_world.save_stock_day(code, date.fromisoformat(day), "---", "---", "---", CompanyName=name)


@given(parsers.parse("存了 5483 中美晶、1565 精華、1259 安心在 {day} 的行情"))
def three_stocks(chart_world, day):
    for code, name in NAMES.items():
        chart_world.save_stock_day(code, date.fromisoformat(day), "100.00", "100.00", "100.00", CompanyName=name)


@given(parsers.re(rf"存了加權指數 {DAY} 的收盤 (?P<close>[\d.]+)$"))
def one_index_day(chart_world, day, close):
    chart_world.save_index_days([(date.fromisoformat(day), close, close, close)])


@given(parsers.re(rf"存了加權指數 (?P<first>\d{{4}}-\d\d-\d\d) 的收盤 (?P<first_close>[\d.]+)、{DAY} 的收盤 (?P<close>[\d.]+)"))
def two_index_days(chart_world, first, first_close, day, close):
    chart_world.save_index_days(
        [
            (date.fromisoformat(first), first_close, first_close, first_close),
            (date.fromisoformat(day), close, close, close),
        ]
    )


@given(parsers.parse("已經把 {code} 加入自選清單"))
def already_added(chart_world, code):
    assert chart_world.client.put(f"/api/watchlist/{code}").status_code == 204


# --- When ------------------------------------------------------------------


@when(parsers.parse("把 {code} 加入自選清單"))
def add(chart_world, code):
    chart_world.response = chart_world.client.put(f"/api/watchlist/{code}")


@when(parsers.parse("依序把 {codes} 加入自選清單"))
def add_in_order(chart_world, codes):
    for code in _codes(codes):
        assert chart_world.client.put(f"/api/watchlist/{code}").status_code == 204


@when(parsers.parse("把 {code} 從自選清單移除"))
def remove(chart_world, code):
    assert chart_world.client.delete(f"/api/watchlist/{code}").status_code == 204


@when("重新開網站")
def reopen(chart_world):
    chart_world.reopen()


@when(parsers.parse("一個 Host 寫著 {host} 的請求要把 {code} 加入自選清單"))
def add_from_another_host(chart_world, host, code):
    chart_world.response = chart_world.client.put(f"/api/watchlist/{code}", headers={"Host": host})


# --- Then ------------------------------------------------------------------


def _watchlist(chart_world) -> list[dict]:
    response = chart_world.client.get("/api/watchlist")
    assert response.status_code == 200, response.text
    return response.json()


@then("自選清單是")
def watchlist_is(chart_world, datatable):
    rows = table(datatable)
    shown = _watchlist(chart_world)
    assert [(i["code"], i["name"], i["date"]) for i in shown] == [(r["代號"], r["名稱"], r["日期"]) for r in rows]
    for row, item in zip(rows, shown, strict=True):
        for column, key in COLUMNS.items():
            if row[column] == "–":
                assert item[key] is None, (row["代號"], column, item[key])
            else:
                assert item[key] is not None and Decimal(str(item[key])) == Decimal(row[column]), (row["代號"], column)


@then(parsers.parse("自選清單的代號依序是 {codes}"))
def watchlist_codes(chart_world, codes):
    assert [i["code"] for i in _watchlist(chart_world)] == _codes(codes)


@then("自選清單是空的")
def watchlist_empty(chart_world):
    assert _watchlist(chart_world) == []


@then(parsers.parse("頁面寫「{text}」"))
def page_says(chart_world, text):
    assert chart_world.response.status_code == 404
    assert chart_world.response.json()["detail"] == text


@then("請求被拒絕")
def rejected(chart_world):
    assert chart_world.response.status_code == 400
