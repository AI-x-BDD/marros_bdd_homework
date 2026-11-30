"""Step definitions for features/F4-均線與乖離率.feature.

Like F3, the steps read what the page's API returns for real data in
PostgreSQL; the frontend tests cover how the page draws it.
"""

from dataclasses import dataclass
from datetime import date, datetime, timedelta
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

scenarios("F4-均線與乖離率.feature")

TAIPEI = ZoneInfo("Asia/Taipei")
FETCHED = datetime(2026, 11, 30, 18, 0, tzinfo=TAIPEI)
INDICATOR = {"MA5": "ma5", "MA10": "ma10", "MA20": "ma20", "BIAS5": "bias5", "BIAS10": "bias10"}


@dataclass
class World:
    repository: object
    client: TestClient
    tpex_row: object
    twse_index_row: object
    response: object = None

    def bars(self) -> list[dict]:
        assert self.response.status_code == 200, self.response.text
        return self.response.json()["bars"]


@pytest.fixture
def world(repository, empty_database, tpex_row, twse_index_row):
    client = TestClient(create_app(PostgresBarQueries(empty_database)), base_url=LOCAL)
    return World(repository=repository, client=client, tpex_row=tpex_row, twse_index_row=twse_index_row)


def _roc(day: date) -> str:
    return f"{day.year - 1911}{day.month:02d}{day.day:02d}"


def _table(datatable) -> list[dict[str, str]]:
    header, *rows = datatable
    return [dict(zip(header, row, strict=True)) for row in rows]


@given(parsers.parse("{code} 這幾天的收盤是"))
def closes(world, code, datatable):
    for row in _table(datatable):
        close = row["收盤"]
        prices = {"Open": close, "High": close, "Low": close, "Close": close}
        if close == "---":
            prices["Change"] = "---"
        quote = world.tpex_row(Date=_roc(date.fromisoformat(row["日期"])), SecuritiesCompanyCode=code, **prices)
        world.repository.save_batch(
            parse_daily_quotes([quote]), source="tpex_mainboard_daily_close_quotes", fetched_at=FETCHED
        )


@given("加權指數連續 20 個交易日的收盤是 100.00、101.00，一路到 119.00")
def twenty_index_days(world):
    # 2026-11-02 to 11-27 has exactly 20 weekdays.
    days = [date(2026, 11, 2) + timedelta(days=i) for i in range(26)]
    weekdays = [d for d in days if d.weekday() < 5]
    rows = []
    for i, day in enumerate(weekdays):
        close = f"{100 + i}.00"
        rows.append(
            world.twse_index_row(
                Date=_roc(day), OpeningIndex=close, HighestIndex=close, LowestIndex=close, ClosingIndex=close
            )
        )
    assert len(rows) == 20
    world.repository.save_index_batch(
        parse_index_bars(rows), source="indicesReport/MI_5MINS_HIST", fetched_at=FETCHED
    )


@when(parsers.parse("打開 {code} 的日 K 線頁"))
def open_chart(world, code):
    world.response = world.client.get(f"/api/instruments/{code}/daily-bars")


@then("看到這幾天的均線和乖離率")
def indicators(world, datatable):
    bars = world.bars()
    for row in _table(datatable):
        if "日期" in row:
            bar = next(b for b in bars if b["date"] == row["日期"])
            label = row["日期"]
        else:
            label = f"第 {row['第幾天']} 天"
            bar = bars[int(row["第幾天"]) - 1]
        for column, name in INDICATOR.items():
            if column not in row:
                continue
            shown = bar["indicators"][name]
            if row[column] == "–":
                assert shown is None, (label, column, shown)
            else:
                assert shown is not None and Decimal(str(shown)) == Decimal(row[column]), (label, column, shown)
