import json
import threading
from datetime import date
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

import pytest

from stock_watch.invalid_response import InvalidResponseError
from stock_watch.sample_data.finmind_history import fetch_history, parse_history

# 2330 on 2026-12-18 as FinMind returned it.
ROW = {
    "date": "2026-12-18",
    "stock_id": "2330",
    "Trading_Volume": 54350348,
    "Trading_money": 115684916275,
    "open": 2155.0,
    "max": 2165.0,
    "min": 2105.0,
    "close": 2125.0,
    "spread": 35.0,
    "Trading_turnover": 79314,
}


def payload(*rows):
    return {"msg": "success", "status": 200, "data": list(rows)}


def test_reads_every_field_of_a_day():
    (day,) = parse_history(payload(ROW), "2330")

    assert day.data_date == date(2026, 12, 18)
    assert (day.open, day.high, day.low, day.close) == (Decimal("2155"), Decimal("2165"), Decimal("2105"), Decimal("2125"))
    assert day.change == Decimal("35")
    assert (day.trading_shares, day.transaction_amount, day.transaction_count) == (54350348, 115684916275, 79314)
    assert day.raw == ROW


def test_keeps_decimal_prices_exact():
    (day,) = parse_history(payload({**ROW, "close": 38437.38}), "TAIEX")
    assert day.close == Decimal("38437.38")


def test_a_zero_price_means_nothing_traded():
    row = {**ROW, "open": 0.0, "max": 0.0, "min": 0.0, "close": 0.0, "spread": 0.0, "Trading_Volume": 612}

    (day,) = parse_history(payload(row), "1259")

    assert (day.open, day.high, day.low, day.close, day.change) == (None, None, None, None, None)
    assert day.trading_shares == 612


def test_returns_days_oldest_first():
    days = parse_history(payload(ROW, {**ROW, "date": "2026-12-17"}), "2330")
    assert [d.data_date for d in days] == [date(2026, 12, 17), date(2026, 12, 18)]


@pytest.mark.parametrize(
    ("body", "reason"),
    [
        ({"msg": "success", "status": 200, "data": []}, "FinMind 沒有 2330 的歷史資料"),
        ({"msg": "error"}, "FinMind 回的 2330 格式不對"),
        ([], "FinMind 回的 2330 格式不對"),
        ({"data": [{"date": "2026-12-18"}]}, "FinMind 回的 2330 格式不對"),
        ({"data": [{**ROW, "close": "abc"}]}, "FinMind 回的 2330 格式不對"),
    ],
)
def test_rejects_a_response_it_cannot_trust(body, reason):
    with pytest.raises(InvalidResponseError, match=reason):
        parse_history(body, "2330")


def test_asks_for_one_code_and_date_range():
    asked = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802 - http.server naming
            asked.append(parse_qs(urlsplit(self.path).query))
            body = json.dumps(payload(ROW)).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.handle_request, daemon=True).start()
    try:
        days = fetch_history(
            "2330", date(1990, 1, 1), date(2026, 12, 18), base_url=f"http://127.0.0.1:{server.server_port}/data"
        )
    finally:
        server.server_close()

    assert len(days) == 1
    assert asked == [
        {
            "dataset": ["TaiwanStockPrice"],
            "data_id": ["2330"],
            "start_date": ["1990-01-01"],
            "end_date": ["2026-12-18"],
        }
    ]
