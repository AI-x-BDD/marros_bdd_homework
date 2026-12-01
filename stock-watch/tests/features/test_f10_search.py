"""Step definitions for features/F10-搜尋商品.feature.

The steps type into the search bar's API, GET /api/search, which holds the
only copy of the matching rules. How the page turns key presses and clicks
into a choice is covered by web/src/SearchBox.test.tsx; here a click or a
key press picks the same item from the API's answer.
"""

from dataclasses import dataclass, field
from datetime import date

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from .conftest import table

scenarios("F10-搜尋商品.feature")

DAY = date(2026, 11, 30)
COUNTS = {"一": 1, "兩": 2, "三": 3}


@dataclass
class SearchWorld:
    site: object
    found: dict = field(default_factory=dict)
    chosen: str | None = None


@pytest.fixture
def search_world(chart_world):
    return SearchWorld(site=chart_world)


def _store(world: SearchWorld, code: str, name: str) -> None:
    if code == "TAIEX":
        world.site.save_index_days([(DAY, "100.00", "100.00", "100.00")])
    else:
        world.site.save_stock_day(code, DAY, "100.00", "100.00", "100.00", CompanyName=name)


def _open(world: SearchWorld, code: str) -> None:
    world.chosen = code
    world.site.response = world.site.client.get(f"/api/instruments/{code}/daily-bars")


# --- Given -----------------------------------------------------------------


@given("存了這些商品")
def instruments(search_world, datatable):
    for row in table(datatable):
        _store(search_world, row["代號"], row["名稱"])


@given(parsers.parse("另外存了代號 {first:d} 到 {last:d} 的 {count:d} 檔"))
def many_instruments(search_world, first, last, count):
    assert last - first + 1 == count
    for code in range(first, last + 1):
        _store(search_world, str(code), f"測試{code}")


# --- When ------------------------------------------------------------------


@when(parsers.parse("在搜尋列打「{text}」"))
def type_into_search(search_world, text):
    response = search_world.site.client.get("/api/search", params={"q": text})
    assert response.status_code == 200, response.text
    search_world.found = response.json()


@when(parsers.parse("點「{code} {name}」"))
def click_result(search_world, code, name):
    item = next(i for i in search_world.found["items"] if i["code"] == code)
    assert item["name"] == name
    _open(search_world, code)


@when(parsers.re(r"按(?P<count>[一兩三])次下鍵，再按 Enter"))
def keyboard_choice(search_world, count):
    # The first press highlights the first item, so n presses land on the nth.
    _open(search_world, search_world.found["items"][COUNTS[count] - 1]["code"])


# --- Then ------------------------------------------------------------------


@then("列出")
def listed(search_world, datatable):
    shown = [(i["code"], i["name"]) for i in search_world.found["items"]]
    assert shown == [(row["代號"], row["名稱"]) for row in table(datatable)]


@then(parsers.parse("列出 {count:d} 筆，從 {first} 到 {last}"))
def listed_range(search_world, count, first, last):
    codes = [i["code"] for i in search_world.found["items"]]
    assert (len(codes), codes[0], codes[-1]) == (count, first, last)


@then(parsers.parse("清單最後寫「還有 {more:d} 筆，多打幾個字縮小範圍」"))
def more_hint(search_world, more):
    assert search_world.found["total"] - len(search_world.found["items"]) == more


@then("清單寫「找不到符合的商品」")
def nothing_found(search_world):
    assert search_world.found == {"items": [], "total": 0}


@then(parsers.re(r"打開 (?P<code>\S+) (?P<name>\S+?)的日 K 線頁"))
def chart_opened(search_world, code, name):
    response = search_world.site.response
    assert response.status_code == 200, response.text
    assert (search_world.chosen, response.json()["code"], response.json()["name"]) == (code, code, name)
