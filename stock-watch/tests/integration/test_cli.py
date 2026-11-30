import json
import plistlib
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from datetime import date

import pytest

from stock_watch.cli import main
from stock_watch.quote_repository import PostgresQuoteRepository


class _Rows(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802 - http.server naming
        body = json.dumps(self.server.rows, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def _serve(rows):
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), _Rows)
    httpd.rows = rows
    thread = threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
    thread.start()
    host, port = httpd.server_address
    return httpd, f"http://{host}:{port}/"


@pytest.fixture
def tpex_url(tpex_row):
    httpd, url = _serve([tpex_row(), tpex_row(SecuritiesCompanyCode="1565")])
    yield url
    httpd.shutdown()
    httpd.server_close()


@pytest.fixture
def twse_index_url(twse_index_row, monkeypatch):
    """Serve two days of TAIEX and point collect at it, so no test reaches the real TWSE."""
    httpd, url = _serve([twse_index_row(Date="1151126"), twse_index_row()])
    monkeypatch.setenv("STOCK_WATCH_TWSE_INDEX_URL", url)
    yield url
    httpd.shutdown()
    httpd.server_close()


class _Notifier:
    def __init__(self):
        self.messages = []

    def notify(self, title, message):
        self.messages.append(message)


def test_collect_migrates_the_database_and_stores_both_sources(
    empty_database, tpex_url, twse_index_url, monkeypatch, capsys
):
    monkeypatch.setenv("STOCK_WATCH_DATABASE_URL", empty_database)
    monkeypatch.setenv("STOCK_WATCH_TPEX_URL", tpex_url)
    notifier = _Notifier()

    assert main(["collect"], notifier=notifier) == 0

    repository = PostgresQuoteRepository(empty_database)
    assert repository.count_quotes("tpex_mainboard_daily_close_quotes", date(2026, 11, 30)) == 2
    assert repository.count_index_bars("indicesReport/MI_5MINS_HIST", "TAIEX") == 2
    out = capsys.readouterr().out
    assert "2 quotes for 2026-11-30" in out
    assert "2 TAIEX days up to 2026-11-27" in out
    assert notifier.messages == []


def test_collect_notifies_when_the_database_is_unreachable(monkeypatch):
    monkeypatch.setenv("STOCK_WATCH_DATABASE_URL", "postgresql://127.0.0.1:1/nowhere?connect_timeout=1")
    notifier = _Notifier()

    assert main(["collect"], notifier=notifier) == 1

    (message,) = notifier.messages
    assert message.startswith("沒收到上櫃行情、加權指數：連不上資料庫")


def test_collect_fails_with_exit_code_1_when_tpex_fails(empty_database, twse_index_url, monkeypatch):
    monkeypatch.setenv("STOCK_WATCH_DATABASE_URL", empty_database)
    monkeypatch.setenv("STOCK_WATCH_TPEX_URL", "http://127.0.0.1:1/")
    monkeypatch.setattr("stock_watch.cli.DEFAULT_RETRY_WAITS", ())
    notifier = _Notifier()

    assert main(["collect"], notifier=notifier) == 1
    (message,) = notifier.messages
    assert message.startswith("沒收到上櫃行情：連不上櫃買")
    assert PostgresQuoteRepository(empty_database).count_index_bars("indicesReport/MI_5MINS_HIST", "TAIEX") == 2


def test_collect_still_stores_tpex_when_the_index_fails(empty_database, tpex_url, monkeypatch):
    monkeypatch.setenv("STOCK_WATCH_DATABASE_URL", empty_database)
    monkeypatch.setenv("STOCK_WATCH_TPEX_URL", tpex_url)
    monkeypatch.setenv("STOCK_WATCH_TWSE_INDEX_URL", "http://127.0.0.1:1/")
    monkeypatch.setattr("stock_watch.cli.DEFAULT_RETRY_WAITS", ())
    notifier = _Notifier()

    assert main(["collect"], notifier=notifier) == 1
    (message,) = notifier.messages
    assert message.startswith("沒收到加權指數：連不上證交所")
    assert PostgresQuoteRepository(empty_database).count_quotes("tpex_mainboard_daily_close_quotes", date(2026, 11, 30)) == 2


def test_schedule_plist_prints_the_launch_agent(capsys):
    assert main(["schedule-plist"]) == 0

    agent = plistlib.loads(capsys.readouterr().out.encode("utf-8"))
    assert agent["ProgramArguments"][1:] == ["-m", "stock_watch", "collect"]


def test_migrate_creates_the_tables(empty_database, monkeypatch, capsys):
    monkeypatch.setenv("STOCK_WATCH_DATABASE_URL", empty_database)

    assert main(["migrate"]) == 0
    assert "0002_create_index_daily_bars" in capsys.readouterr().out


def test_serve_listens_on_localhost_only(empty_database, monkeypatch):
    monkeypatch.setenv("STOCK_WATCH_DATABASE_URL", empty_database)
    calls = []
    monkeypatch.setattr("uvicorn.run", lambda app, **options: calls.append(options))

    assert main(["serve", "--port", "8123"]) == 0

    assert calls == [{"host": "127.0.0.1", "port": 8123}]
