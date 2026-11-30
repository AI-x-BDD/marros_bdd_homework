"""Step definitions for features/F2-加權指數開高低收.feature.

Everything is real except the exchanges (local HTTP servers), the clock, the
retry waits and the osascript call.
"""

import json
import threading
import time
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from zoneinfo import ZoneInfo

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from stock_watch import cli
from stock_watch.collection import collect_index_bars
from stock_watch.notifier import MacNotifier
from stock_watch.roc_date import parse_roc_date
from stock_watch.twse.index_client import TwseIndexClient

scenarios("F2-加權指數開高低收.feature")

TAIPEI = ZoneInfo("Asia/Taipei")
SOURCE = "indicesReport/MI_5MINS_HIST"
TWSE_FIELD = {
    "資料日期": "Date",
    "開盤": "OpeningIndex",
    "最高": "HighestIndex",
    "最低": "LowestIndex",
    "收盤": "ClosingIndex",
}
STORED_ATTRIBUTE = {"開盤": "open", "最高": "high", "最低": "low", "收盤": "close"}
# TWSE's real 11/26 values, as in the feature's first scenario.
NOV_26 = {
    "Date": "1151126",
    "OpeningIndex": "38435.99",
    "HighestIndex": "39459.95",
    "LowestIndex": "38435.99",
    "ClosingIndex": "39151.81",
}


class _FakeExchangeHandler(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802 - http.server naming
        exchange = self.server.exchange
        if exchange.delay_seconds:
            time.sleep(exchange.delay_seconds)
        body = json.dumps(exchange.rows, ensure_ascii=False).encode("utf-8")
        self.send_response(exchange.status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


@dataclass
class FakeExchange:
    url: str
    rows: list = field(default_factory=list)
    status: int = 200
    delay_seconds: float = 0.0


@pytest.fixture
def fake_exchange():
    servers = []

    def start() -> FakeExchange:
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), _FakeExchangeHandler)
        host, port = httpd.server_address
        httpd.exchange = FakeExchange(url=f"http://{host}:{port}/")
        threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
        servers.append(httpd)
        return httpd.exchange

    yield start
    for httpd in servers:
        httpd.shutdown()
        httpd.server_close()


@dataclass
class World:
    twse: FakeExchange
    tpex: FakeExchange
    repository: object
    database_url: str
    twse_index_row: object
    tpex_row: object
    now: datetime = datetime(2026, 11, 30, 18, 0, tzinfo=TAIPEI)
    notifications: list = field(default_factory=list)

    def notifier(self) -> MacNotifier:
        return MacNotifier(run=lambda args, **options: self.notifications.append(args[-2:]))

    def collect(self) -> None:
        client = TwseIndexClient(url=self.twse.url, timeout_seconds=0.2)
        collect_index_bars(client, self.repository, self.notifier(), now=lambda: self.now, sleep=lambda s: None)

    def stored(self, day: date):
        stored = self.repository.find_index_bar(SOURCE, "TAIEX", day)
        assert stored is not None, f"TAIEX 在 {day} 沒有存下來"
        return stored


@pytest.fixture
def world(repository, empty_database, twse_index_row, tpex_row, fake_exchange):
    return World(
        twse=fake_exchange(),
        tpex=fake_exchange(),
        repository=repository,
        database_url=empty_database,
        twse_index_row=twse_index_row,
        tpex_row=tpex_row,
    )


def _day(text: str) -> date:
    return date.fromisoformat(text)


def _moment(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%d %H:%M").replace(tzinfo=TAIPEI)


def _roc(day: date) -> str:
    return f"{day.year - 1911}{day.month:02d}{day.day:02d}"


def _table(datatable) -> list[dict[str, str]]:
    header, *rows = datatable
    return [dict(zip(header, row, strict=True)) for row in rows]


# --- Given -----------------------------------------------------------------


@given("證交所回的加權指數是")
def twse_serves(world, datatable):
    world.twse.rows = [{TWSE_FIELD[c]: text for c, text in row.items()} for row in _table(datatable)]


@given(parsers.parse("已經在 {moment} 收過 11/26、11/27 兩天的加權指數"))
def already_collected(world, moment):
    world.twse.rows = [dict(NOV_26), world.twse_index_row()]
    world.now = _moment(moment)
    world.collect()


@given("證交所現在回 11/26、11/27、11/30 三天，前兩天的數值沒變")
def twse_adds_a_day(world):
    world.twse.rows.append(
        world.twse_index_row(
            Date="1151130",
            OpeningIndex="39400.00",
            HighestIndex="39500.00",
            LowestIndex="39100.00",
            ClosingIndex="39200.00",
        )
    )


@given(parsers.parse("證交所之後把 {day} 的收盤更正成 {close}"))
def twse_corrects_close(world, day, close):
    next(r for r in world.twse.rows if r["Date"] == _roc(_day(day)))["ClosingIndex"] = close


@given("證交所換成 12 月的資料，只有 12/01 一天")
def twse_turns_the_month(world):
    world.twse.rows = [world.twse_index_row(Date="1151201")]


@given(parsers.re(r"證交所這次(?P<situation>.+)"))
def twse_fails(world, situation):
    world.twse.rows = [dict(NOV_26), world.twse_index_row()]
    if situation == "回應 HTTP 500":
        world.twse.status = 500
    elif situation == "30 秒內沒有回應":
        world.twse.delay_seconds = 0.5  # the client under test waits 0.2 s, standing in for 30 s
    elif situation == "回了空的清單":
        world.twse.rows = []
    elif situation == "回的資料少了收盤欄":
        del world.twse.rows[1]["ClosingIndex"]
    elif situation == "回的收盤不是數字":
        world.twse.rows[1]["ClosingIndex"] = "--"
    else:
        raise AssertionError(f"unknown situation: {situation}")


@given(parsers.parse("櫃買正常回應 {day} 的上櫃行情"))
def tpex_serves(world, day):
    world.tpex.rows = [world.tpex_row(Date=_roc(_day(day)), SecuritiesCompanyCode=c) for c in ("5483", "1565")]


# --- When ------------------------------------------------------------------


@when("收一次加權指數")
@when("排定的那次收加權指數")
def collect_now(world):
    world.collect()


@when(parsers.parse("在 {moment} 收一次加權指數"))
def collect_at(world, moment):
    world.now = _moment(moment)
    world.collect()


@when("排定的那次收資料")
def scheduled_collect(world, monkeypatch):
    # The same entry point launchd runs; only the endpoints and retry waits are swapped.
    monkeypatch.setenv("STOCK_WATCH_DATABASE_URL", world.database_url)
    monkeypatch.setenv("STOCK_WATCH_TPEX_URL", world.tpex.url)
    monkeypatch.setenv("STOCK_WATCH_TWSE_INDEX_URL", world.twse.url)
    monkeypatch.setattr(cli, "DEFAULT_RETRY_WAITS", ())
    cli.main(["collect"], notifier=world.notifier())


# --- Then ------------------------------------------------------------------


@then("TAIEX 存了這幾天")
def stored_days(world, datatable):
    rows = _table(datatable)
    assert world.repository.count_index_bars(SOURCE, "TAIEX") == len(rows)
    for row in rows:
        bar = world.stored(_day(row["日期"])).bar
        for column, attribute in STORED_ATTRIBUTE.items():
            assert getattr(bar, attribute) == Decimal(row[column]), (row["日期"], column)


@then(parsers.parse("每一筆的來源是 {source}，取得時間是 {moment}"))
def every_row_has_source(world, source, moment):
    for row in world.twse.rows:
        stored = world.stored(parse_roc_date(row["Date"]))
        assert stored.source == source
        assert stored.fetched_at == _moment(moment)


@then(parsers.parse("TAIEX 存了 {count:d} 天"))
def stored_count(world, count):
    assert world.repository.count_index_bars(SOURCE, "TAIEX") == count


@then(parsers.re(r"(?P<day>\d{4}-\d\d-\d\d) 的取得時間(?:仍)?是 (?P<moment>\d{4}-\d\d-\d\d \d\d:\d\d)"))
def fetched_at(world, day, moment):
    assert world.stored(_day(day)).fetched_at == _moment(moment)


@then(parsers.parse("TAIEX 在 {day} 的收盤是 {close}，取得時間是 {moment}"))
def stored_close(world, day, close, moment):
    stored = world.stored(_day(day))
    assert stored.bar.close == Decimal(close)
    assert stored.fetched_at == _moment(moment)


@then("加權指數一筆都沒存")
def nothing_stored(world):
    assert world.repository.count_index_bars(SOURCE, "TAIEX") == 0


@then("留下一筆加權指數的失敗紀錄，寫著時間和原因")
def failure_recorded(world):
    (run,) = [r for r in world.repository.list_runs() if r.source == SOURCE]
    assert not run.succeeded
    assert run.started_at == world.now
    assert run.error


@then(parsers.parse("你收到一則 macOS 通知，寫著沒收到加權指數，以及原因是{reason}"))
def notified(world, reason):
    assert world.notifications == [["stock-watch", f"沒收到加權指數：{reason}"]]


@then(parsers.parse("上櫃行情存下了 {day} 的資料"))
def tpex_stored(world, day):
    assert world.repository.count_quotes("tpex_mainboard_daily_close_quotes", _day(day)) == len(world.tpex.rows)
