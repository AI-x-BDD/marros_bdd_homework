"""Step definitions for features/F1-上櫃股票盤後行情.feature.

Everything is real except TPEx itself (a local HTTP server), the clock, the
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

import psycopg
import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from stock_watch.collection import collect_daily_quotes
from stock_watch.notifier import MacNotifier
from stock_watch.tpex.quote_client import TpexQuoteClient

scenarios("F1-上櫃股票盤後行情.feature")

TAIPEI = ZoneInfo("Asia/Taipei")
SOURCE = "tpex_mainboard_daily_close_quotes"

# Feature-file column names mapped to TPEx fields and to stored attributes.
TPEX_FIELD = {
    "資料日期": "Date",
    "開盤": "Open",
    "最高": "High",
    "最低": "Low",
    "收盤": "Close",
    "漲跌": "Change",
    "成交股數": "TradingShares",
    "成交金額": "TransactionAmount",
    "成交筆數": "TransactionNumber",
    "次日參考價": "NextReferencePrice",
}
STORED_ATTRIBUTE = {
    "開盤": "open",
    "最高": "high",
    "最低": "low",
    "收盤": "close",
    "漲跌": "change",
    "成交股數": "trading_shares",
    "成交金額": "transaction_amount",
    "成交筆數": "transaction_count",
    "次日參考價": "next_reference_price",
}


class _FakeTpexHandler(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802 - http.server naming
        tpex = self.server.tpex
        if tpex.delay_seconds:
            time.sleep(tpex.delay_seconds)
        body = json.dumps(tpex.rows, ensure_ascii=False).encode("utf-8")
        self.send_response(tpex.status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


@dataclass
class FakeTpex:
    url: str
    rows: list = field(default_factory=list)
    status: int = 200
    delay_seconds: float = 0.0


@dataclass
class World:
    tpex: FakeTpex
    repository: object
    database_url: str
    tpex_row: object
    now: datetime = datetime(2026, 11, 30, 18, 0, tzinfo=TAIPEI)
    notifications: list = field(default_factory=list)
    current: tuple[str, date] | None = None

    def row(self, code: str) -> dict:
        return next(r for r in self.tpex.rows if r["SecuritiesCompanyCode"] == code)

    def collect(self) -> None:
        client = TpexQuoteClient(url=self.tpex.url, timeout_seconds=0.2)
        notifier = MacNotifier(run=lambda args, **options: self.notifications.append(args[-2:]))
        collect_daily_quotes(client, self.repository, notifier, now=lambda: self.now, sleep=lambda s: None)

    def stored(self, code: str, day: date):
        stored = self.repository.find_quote(SOURCE, code, day)
        assert stored is not None, f"{code} 在 {day} 沒有存下來"
        self.current = (code, day)
        return stored


@pytest.fixture
def world(repository, empty_database, tpex_row):
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), _FakeTpexHandler)
    host, port = httpd.server_address
    httpd.tpex = FakeTpex(url=f"http://{host}:{port}/openapi/v1/tpex_mainboard_daily_close_quotes")
    thread = threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
    thread.start()
    yield World(tpex=httpd.tpex, repository=repository, database_url=empty_database, tpex_row=tpex_row)
    httpd.shutdown()
    httpd.server_close()


def _day(text: str) -> date:
    return date.fromisoformat(text)


def _moment(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%d %H:%M").replace(tzinfo=TAIPEI)


def _roc(day: date) -> str:
    return f"{day.year - 1911}{day.month:02d}{day.day:02d}"


def _table(datatable) -> list[dict[str, str]]:
    header, *rows = datatable
    return [dict(zip(header, row, strict=True)) for row in rows]


def _expected(column: str, text: str):
    return int(text) if column in ("成交股數", "成交金額", "成交筆數") else Decimal(text)


# --- Given -----------------------------------------------------------------


@given(parsers.parse("櫃買回的 {day} 行情裡有這幾列"))
def tpex_serves_rows(world, day, datatable):
    world.tpex.rows = [
        world.tpex_row(Date=_roc(_day(day)), SecuritiesCompanyCode=r["代號"], CompanyName=r["名稱"])
        for r in _table(datatable)
    ]


@given(parsers.parse("櫃買回的行情裡，{code} {name}是"))
def tpex_serves_one_stock(world, code, name, datatable):
    (values,) = _table(datatable)
    fields = {TPEX_FIELD[column]: text for column, text in values.items()}
    world.tpex.rows = [world.tpex_row(SecuritiesCompanyCode=code, CompanyName=name, **fields)]


@given(parsers.parse("櫃買回的 {day} 行情裡，漲跌欄是"))
def tpex_serves_changes(world, day, datatable):
    world.tpex.rows = [
        world.tpex_row(Date=_roc(_day(day)), SecuritiesCompanyCode=r["代號"], Change=r["漲跌"].strip('"'))
        for r in _table(datatable)
    ]


@given(parsers.parse('櫃買回的 {day} 行情裡，{code} {name}的開盤、最高、最低、收盤、漲跌都是 "---"'))
def tpex_serves_a_stock_without_board_lot_trade(world, day, code, name):
    world.tpex.rows = [
        world.tpex_row(
            Date=_roc(_day(day)),
            SecuritiesCompanyCode=code,
            CompanyName=name,
            Open="---",
            High="---",
            Low="---",
            Close=" ---",
            Change="--- ",
        )
    ]


@given(parsers.parse("{code} 的成交股數是 {shares}，成交筆數是 {count}，次日參考價是 {reference}"))
def tpex_serves_volume(world, code, shares, count, reference):
    world.row(code).update(TradingShares=shares, TransactionNumber=count, NextReferencePrice=reference)


def _serve_a_day(world, day: date) -> None:
    world.tpex.rows = [
        world.tpex_row(Date=_roc(day), SecuritiesCompanyCode=code) for code in ("5483", "1565", "1268", "1259")
    ]


@given(parsers.parse("已經收過 {day} 的上櫃行情"))
def already_collected(world, day):
    _serve_a_day(world, _day(day))
    world.now = datetime.combine(_day(day), datetime.min.time(), TAIPEI).replace(hour=18)
    world.collect()


@given(parsers.parse("已經收過 {day} 的上櫃行情，{code} 的收盤是 {close}"))
def already_collected_with_close(world, day, code, close):
    _serve_a_day(world, _day(day))
    world.row(code)["Close"] = close
    world.now = datetime.combine(_day(day), datetime.min.time(), TAIPEI).replace(hour=18)
    world.collect()


@given(parsers.parse("櫃買現在回的還是 {day} 的資料"))
def tpex_still_serves(world, day):
    assert {r["Date"] for r in world.tpex.rows} == {_roc(_day(day))}


@given(parsers.parse("{day} 晚上排定的那次沒有跑，因為電腦沒開"))
def evening_run_missed(world, day):
    assert world.repository.count_quotes(SOURCE, _day(day)) == 0


@given(parsers.parse("{moment} 櫃買回的仍是 {day} 的資料"))
def tpex_still_serves_next_morning(world, moment, day):
    _serve_a_day(world, _day(day))
    world.now = _moment(moment)


@given(parsers.parse("櫃買之後把 {code} 在 {day} 的收盤更正成 {close}"))
def tpex_corrects_close(world, code, day, close):
    row = world.row(code)
    assert row["Date"] == _roc(_day(day))
    row["Close"] = close


@given(parsers.re(r"櫃買這次(?P<situation>.+)"))
def tpex_fails(world, situation):
    _serve_a_day(world, date(2026, 11, 30))
    if situation == "回應 HTTP 500":
        world.tpex.status = 500
    elif situation == "30 秒內沒有回應":
        world.tpex.delay_seconds = 0.5  # the client under test waits 0.2 s, standing in for 30 s
    elif situation == "回了空的清單":
        world.tpex.rows = []
    elif situation == "回的資料少了收盤欄":
        del world.tpex.rows[0]["Close"]
    elif situation == "回的資料裡有兩個不同的資料日期":
        world.tpex.rows[0]["Date"] = "1151127"
    else:
        raise AssertionError(f"unknown situation: {situation}")


# --- When ------------------------------------------------------------------


@when("收一次上櫃行情")
@when("早上排定的那次跑了")
@when("排定的那次收上櫃行情")
def collect_now(world):
    world.collect()


@when(parsers.re(r"在 (?P<moment>\d{4}-\d\d-\d\d \d\d:\d\d) (?:收一次上櫃行情|再收一次)"))
def collect_at(world, moment):
    world.now = _moment(moment)
    world.collect()


@when(parsers.parse("在 {day} 週六再收一次"))
def collect_on_saturday(world, day):
    assert _day(day).weekday() == 5
    world.now = datetime.combine(_day(day), datetime.min.time(), TAIPEI).replace(hour=18)
    world.collect()


# --- Then ------------------------------------------------------------------


@then(parsers.parse("只存下 {code} {name}"))
def only_stored(world, code, name):
    day = _day("2026-11-30")
    assert world.repository.count_quotes(SOURCE, day) == 1
    assert world.stored(code, day).quote.name == name


@then(parsers.parse("{code} 在 {day} 存了一筆"))
def stored_with_values(world, code, day, datatable):
    quote = world.stored(code, _day(day)).quote
    (values,) = _table(datatable)
    for column, text in values.items():
        assert getattr(quote, STORED_ATTRIBUTE[column]) == _expected(column, text), column


@then(parsers.parse("這筆的來源是 {source}，取得時間是 {moment}"))
def stored_with_source(world, source, moment):
    stored = world.stored(*world.current)
    assert stored.source == source
    assert stored.fetched_at == _moment(moment)


@then("存下的漲跌是")
def stored_changes(world, datatable):
    for row in _table(datatable):
        assert world.stored(row["代號"], _day("2026-11-30")).quote.change == Decimal(row["漲跌"])


@then(parsers.parse("{code} 在 {day} 存了一筆，開盤、最高、最低、收盤、漲跌都是空的"))
def stored_without_prices(world, code, day):
    quote = world.stored(code, _day(day)).quote
    assert (quote.open, quote.high, quote.low, quote.close, quote.change) == (None,) * 5


@then(parsers.parse("這筆的成交股數是 {shares:d}，成交筆數是 {count:d}，次日參考價是 {reference}"))
def stored_volume(world, shares, count, reference):
    quote = world.stored(*world.current).quote
    assert (quote.trading_shares, quote.transaction_count) == (shares, count)
    assert quote.next_reference_price == Decimal(reference)


@then(parsers.parse("{day} 的每一檔仍然各只有一筆"))
def one_row_per_stock(world, day):
    assert world.repository.count_quotes(SOURCE, _day(day)) == len(world.tpex.rows)
    assert len(world.repository.list_runs()) == 2


@then(parsers.parse("存下 {day} 的上櫃行情"))
def stored_the_day(world, day):
    assert world.repository.count_quotes(SOURCE, _day(day)) == len(world.tpex.rows)


@then(parsers.parse("{code} 在 {day} 的收盤是 {close}，取得時間是 {moment}"))
def stored_close(world, code, day, close, moment):
    stored = world.stored(code, _day(day))
    assert stored.quote.close == Decimal(close)
    assert stored.fetched_at == _moment(moment)


@then("這次一筆都不存")
def nothing_stored(world):
    with psycopg.connect(world.database_url) as conn:
        (count,) = conn.execute("SELECT count(*) FROM stock_daily_quotes").fetchone()
    assert count == 0


@then("留下一筆失敗紀錄，寫著時間和原因")
def failure_recorded(world):
    (run,) = world.repository.list_runs()
    assert not run.succeeded
    assert run.started_at == world.now
    assert run.error


@then(parsers.parse("你收到一則 macOS 通知，寫著沒收到上櫃行情，以及原因是{reason}"))
def notified(world, reason):
    assert world.notifications == [["stock-watch", f"沒收到上櫃行情：{reason}"]]
