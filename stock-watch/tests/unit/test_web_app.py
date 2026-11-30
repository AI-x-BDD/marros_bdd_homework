from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from stock_watch.charts.daily_chart import DailyBar, DailyChart, Instrument
from stock_watch.web.app import create_app


class FakeCharts:
    def __init__(self, charts):
        self._charts = {c.instrument.code: c for c in charts}

    def list_instruments(self):
        return [c.instrument for c in self._charts.values()]

    def find_daily_chart(self, code):
        return self._charts.get(code)


CHART = DailyChart(
    Instrument("1259", "安心"),
    (
        DailyBar(date(2026, 11, 27), Decimal("70.10"), Decimal("71.00"), Decimal("69.50"), Decimal("69.80"), 12),
        DailyBar(date(2026, 11, 30), None, None, None, None, 0),
    ),
)


@pytest.fixture
def client():
    return TestClient(create_app(FakeCharts([CHART])))


def test_lists_instruments(client):
    assert client.get("/api/instruments").json() == [{"code": "1259", "name": "安心"}]


def test_serves_a_daily_chart_with_numbers_and_gaps(client):
    response = client.get("/api/instruments/1259/daily-bars")

    assert response.status_code == 200
    assert response.json() == {
        "code": "1259",
        "name": "安心",
        "bars": [
            {"date": "2026-11-27", "open": 70.1, "high": 71.0, "low": 69.5, "close": 69.8, "volume_lots": 12},
            {"date": "2026-11-30", "open": None, "high": None, "low": None, "close": None, "volume_lots": 0},
        ],
    }


def test_an_unknown_code_is_404_with_a_readable_reason(client):
    response = client.get("/api/instruments/9999/daily-bars")

    assert response.status_code == 404
    assert response.json() == {"detail": "沒有 9999 的資料"}


def test_rejects_a_code_that_cannot_be_an_instrument(client):
    assert client.get("/api/instruments/x%27%20or%201=1/daily-bars").status_code == 422


def test_serves_the_built_frontend_when_given_one(tmp_path):
    (tmp_path / "index.html").write_text("<title>stock-watch</title>", encoding="utf-8")
    client = TestClient(create_app(FakeCharts([]), static_directory=tmp_path))

    assert "stock-watch" in client.get("/").text
    assert client.get("/api/instruments").json() == []
