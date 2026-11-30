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


@pytest.fixture
def tpex_url(tpex_row):
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), _Rows)
    httpd.rows = [tpex_row(), tpex_row(SecuritiesCompanyCode="1565")]
    thread = threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
    thread.start()
    host, port = httpd.server_address
    yield f"http://{host}:{port}/"
    httpd.shutdown()
    httpd.server_close()


class _Notifier:
    def __init__(self):
        self.messages = []

    def notify(self, title, message):
        self.messages.append(message)


def test_collect_migrates_the_database_and_stores_the_day(empty_database, tpex_url, monkeypatch, capsys):
    monkeypatch.setenv("STOCK_WATCH_DATABASE_URL", empty_database)
    monkeypatch.setenv("STOCK_WATCH_TPEX_URL", tpex_url)
    notifier = _Notifier()

    assert main(["collect"], notifier=notifier) == 0

    repository = PostgresQuoteRepository(empty_database)
    assert repository.count_quotes("tpex_mainboard_daily_close_quotes", date(2026, 11, 30)) == 2
    assert "2026-11-30" in capsys.readouterr().out
    assert notifier.messages == []


def test_collect_notifies_when_the_database_is_unreachable(monkeypatch):
    monkeypatch.setenv("STOCK_WATCH_DATABASE_URL", "postgresql://127.0.0.1:1/nowhere?connect_timeout=1")
    notifier = _Notifier()

    assert main(["collect"], notifier=notifier) == 1

    (message,) = notifier.messages
    assert message.startswith("沒收到上櫃行情：連不上資料庫")


def test_collect_fails_with_exit_code_1_when_tpex_fails(empty_database, monkeypatch):
    monkeypatch.setenv("STOCK_WATCH_DATABASE_URL", empty_database)
    monkeypatch.setenv("STOCK_WATCH_TPEX_URL", "http://127.0.0.1:1/")
    monkeypatch.setattr("stock_watch.cli.DEFAULT_RETRY_WAITS", ())
    notifier = _Notifier()

    assert main(["collect"], notifier=notifier) == 1
    assert notifier.messages[0].startswith("沒收到上櫃行情：連不上櫃買")


def test_schedule_plist_prints_the_launch_agent(capsys):
    assert main(["schedule-plist"]) == 0

    agent = plistlib.loads(capsys.readouterr().out.encode("utf-8"))
    assert agent["ProgramArguments"][1:] == ["-m", "stock_watch", "collect"]


def test_migrate_creates_the_tables(empty_database, monkeypatch, capsys):
    monkeypatch.setenv("STOCK_WATCH_DATABASE_URL", empty_database)

    assert main(["migrate"]) == 0
    assert "0002_create_index_daily_bars" in capsys.readouterr().out
