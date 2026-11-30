"""Step definitions for features/F3-日K線頁.feature.

The steps drive the page's API with real data in PostgreSQL; what the page
draws from that API is covered by the frontend's own tests (web/src).
"""

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient
from pytest_bdd import given, parsers, scenarios, then, when

from stock_watch.charts.bar_queries import PostgresBarQueries
from stock_watch.tpex.quote_parser import parse_daily_quotes
from stock_watch.twse.index_parser import parse_index_bars
from stock_watch.web.app import create_app

# The site only answers requests addressed to the local machine.
LOCAL = "http://127.0.0.1"

scenarios("F3-日K線頁.feature")

TAIPEI = ZoneInfo("Asia/Taipei")
FETCHED = datetime(2026, 11, 30, 18, 0, tzinfo=TAIPEI)
DAY = r"(?P<day>\d{4}-\d\d-\d\d)"
PRICE_COLUMNS = {"開盤": "open", "最高": "high", "最低": "low", "收盤": "close"}


@dataclass
class World:
    repository: object
    client: TestClient
    tpex_row: object
    twse_index_row: object
    response: object = None

    def save_stock(self, code: str, name: str, day: date, **fields: str) -> None:
        row = self.tpex_row(Date=_roc(day), SecuritiesCompanyCode=code, CompanyName=name, **fields)
        self.repository.save_batch(
            parse_daily_quotes([row]), source="tpex_mainboard_daily_close_quotes", fetched_at=FETCHED
        )

    def save_index(self, rows: list[dict]) -> None:
        self.repository.save_index_batch(
            parse_index_bars(rows), source="indicesReport/MI_5MINS_HIST", fetched_at=FETCHED
        )

    def bar(self, day: str) -> dict:
        assert self.response.status_code == 200, self.response.text
        return next(b for b in self.response.json()["bars"] if b["date"] == day)


@pytest.fixture
def world(repository, empty_database, tpex_row, twse_index_row):
    client = TestClient(create_app(PostgresBarQueries(empty_database)), base_url=LOCAL)
    return World(repository=repository, client=client, tpex_row=tpex_row, twse_index_row=twse_index_row)


def _roc(day: date) -> str:
    return f"{day.year - 1911}{day.month:02d}{day.day:02d}"


def _table(datatable) -> list[dict[str, str]]:
    header, *rows = datatable
    return [dict(zip(header, row, strict=True)) for row in rows]


# --- Given -----------------------------------------------------------------


@given(parsers.parse("存了 {code} {name}這兩天的行情"))
def stock_days(world, code, name, datatable):
    for row in _table(datatable):
        world.save_stock(
            code,
            name,
            date.fromisoformat(row["日期"]),
            Open=row["開盤"],
            High=row["最高"],
            Low=row["最低"],
            Close=row["收盤"],
            TradingShares=row["成交股數"],
        )


@given(parsers.re(rf"存了 (?P<code>\d{{4}}) 在 {DAY} 的成交股數是 (?P<shares>\d+)"))
def stock_volume(world, code, day, shares):
    world.save_stock(code, "中美晶", date.fromisoformat(day), TradingShares=shares)


@given(parsers.re(rf"存了 (?P<code>\d{{4}}) (?P<name>\S+?)在 {DAY} 有整股成交"))
def stock_traded(world, code, name, day):
    world.save_stock(code, name, date.fromisoformat(day))


@given(parsers.re(rf"存了 (?P<code>\d{{4}}) (?P<name>\S+?)在 {DAY} 沒有整股成交，成交股數是 (?P<shares>\d+)"))
def stock_not_traded(world, code, name, day, shares):
    world.save_stock(
        code,
        name,
        date.fromisoformat(day),
        Open="---",
        High="---",
        Low="---",
        Close=" ---",
        Change="---",
        TradingShares=shares,
    )


@given("存了加權指數這兩天的開高低收")
def index_days(world, datatable):
    world.save_index(
        [
            world.twse_index_row(
                Date=_roc(date.fromisoformat(row["日期"])),
                OpeningIndex=row["開盤"],
                HighestIndex=row["最高"],
                LowestIndex=row["最低"],
                ClosingIndex=row["收盤"],
            )
            for row in _table(datatable)
        ]
    )


@given("存了加權指數，以及 5483 中美晶、1259 安心、1565 精華的行情")
def index_and_stocks(world):
    world.save_index([world.twse_index_row()])
    for code, name in (("5483", "中美晶"), ("1259", "安心"), ("1565", "精華")):
        world.save_stock(code, name, date(2026, 11, 30))


@given(parsers.re(rf"存了 (?P<code>\d{{4}}) 在 {DAY} 的名稱是「(?P<name>.+)」"))
def stock_named(world, code, day, name):
    world.save_stock(code, name, date.fromisoformat(day))


# --- When ------------------------------------------------------------------


@when(parsers.parse("打開 {code} 的日 K 線頁"))
def open_chart(world, code):
    world.response = world.client.get(f"/api/instruments/{code}/daily-bars")


@when("打開日 K 線頁的選單")
def open_menu(world):
    world.response = world.client.get("/api/instruments")


# --- Then ------------------------------------------------------------------


@then(parsers.parse("標題是 {code} {name}"))
def title(world, code, name):
    body = world.response.json()
    assert (body["code"], body["name"]) == (code, name)


@then("看到這幾根 K 棒")
def bars(world, datatable):
    rows = _table(datatable)
    shown = world.response.json()["bars"]
    assert [b["date"] for b in shown] == [r["日期"] for r in rows]
    for row, bar in zip(rows, shown, strict=True):
        for column, key in PRICE_COLUMNS.items():
            assert Decimal(str(bar[key])) == Decimal(row[column]), (row["日期"], column)
        expected_lots = int(row["量（張）"]) if row["量（張）"] else None
        assert bar["volume_lots"] == expected_lots, row["日期"]


@then(parsers.re(rf"{DAY} 的量是 (?P<lots>\d+) 張"))
def volume(world, day, lots):
    assert world.bar(day)["volume_lots"] == int(lots)


@then(parsers.re(rf"{DAY} 有 K 棒"))
def has_candle(world, day):
    bar = world.bar(day)
    assert None not in (bar["open"], bar["high"], bar["low"], bar["close"])


@then(parsers.re(rf"{DAY} 沒有 K 棒，量是 (?P<lots>\d+) 張"))
def no_candle(world, day, lots):
    bar = world.bar(day)
    assert (bar["open"], bar["high"], bar["low"], bar["close"]) == (None,) * 4
    assert bar["volume_lots"] == int(lots)


@then("依序看到")
def menu(world, datatable):
    assert world.response.json() == [{"code": r["代號"], "name": r["名稱"]} for r in _table(datatable)]


@then(parsers.parse("頁面寫「{text}」"))
def page_says(world, text):
    assert world.response.status_code == 404
    assert world.response.json()["detail"] == text
