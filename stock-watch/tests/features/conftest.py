"""Shared steps for the site features (F5 onwards): store bars, open the site's API, read what it shows."""

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient
from pytest_bdd import parsers, when

from stock_watch.charts.bar_queries import PostgresBarQueries
from stock_watch.tpex.quote_parser import parse_daily_quotes
from stock_watch.twse.index_parser import parse_index_bars
from stock_watch.watchlist.postgres_watchlist import PostgresWatchlist
from stock_watch.web.app import create_app

# The site only answers requests addressed to the local machine.
LOCAL = "http://127.0.0.1"

TAIPEI = ZoneInfo("Asia/Taipei")
FETCHED = datetime(2026, 11, 30, 18, 0, tzinfo=TAIPEI)


def roc(day: date) -> str:
    return f"{day.year - 1911}{day.month:02d}{day.day:02d}"


def weekdays_from(start: date, count: int) -> list[date]:
    days = []
    day = start
    while len(days) < count:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return days


def table(datatable) -> list[dict[str, str]]:
    header, *rows = datatable
    return [dict(zip(header, row, strict=True)) for row in rows]


def open_site(database_url: str) -> TestClient:
    """The site as `serve` builds it, minus the built frontend."""
    app = create_app(PostgresBarQueries(database_url), watchlist=PostgresWatchlist(database_url))
    return TestClient(app, base_url=LOCAL)


@dataclass
class ChartWorld:
    repository: object
    client: TestClient
    tpex_row: object
    twse_index_row: object
    database_url: str
    response: object = None

    def reopen(self) -> None:
        self.client = open_site(self.database_url)

    def save_stock_day(self, code: str, day: date, high: str, low: str, close: str, **fields: str) -> None:
        """Store one day; '---' for the prices means no board-lot trade that day."""
        prices = {"Open": close, "High": high, "Low": low, "Close": close}
        if close == "---":
            prices["Change"] = "---"
        row = self.tpex_row(Date=roc(day), SecuritiesCompanyCode=code, **{**prices, **fields})
        self.repository.save_batch(
            parse_daily_quotes([row]), source="tpex_mainboard_daily_close_quotes", fetched_at=FETCHED
        )

    def save_index_days(self, days: list[tuple[date, str, str, str]]) -> None:
        rows = [
            self.twse_index_row(Date=roc(d), OpeningIndex=c, HighestIndex=h, LowestIndex=low, ClosingIndex=c)
            for d, h, low, c in days
        ]
        self.repository.save_index_batch(
            parse_index_bars(rows), source="indicesReport/MI_5MINS_HIST", fetched_at=FETCHED
        )

    def bars(self) -> list[dict]:
        assert self.response.status_code == 200, self.response.text
        return self.response.json()["bars"]

    def check_indicators(self, datatable, columns: dict[str, str]) -> None:
        """Rows name a day by 日期 or 第幾天; '–' means the page shows no value yet."""
        bars = self.bars()
        for row in table(datatable):
            if "日期" in row:
                label, bar = row["日期"], next(b for b in bars if b["date"] == row["日期"])
            else:
                label, bar = f"第 {row['第幾天']} 天", bars[int(row["第幾天"]) - 1]
            for column, name in columns.items():
                if column not in row:
                    continue
                shown = bar["indicators"][name]
                if row[column] == "–":
                    assert shown is None, (label, column, shown)
                else:
                    assert shown is not None and Decimal(str(shown)) == Decimal(row[column]), (label, column, shown)


@pytest.fixture
def chart_world(repository, empty_database, tpex_row, twse_index_row):
    return ChartWorld(
        repository=repository,
        client=open_site(empty_database),
        tpex_row=tpex_row,
        twse_index_row=twse_index_row,
        database_url=empty_database,
    )


@when(parsers.parse("打開 {code} 的日 K 線頁"))
def open_daily_chart(chart_world, code):
    chart_world.response = chart_world.client.get(f"/api/instruments/{code}/daily-bars")
