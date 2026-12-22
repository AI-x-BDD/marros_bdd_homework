from datetime import date, datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest

from stock_watch.charts.bar_queries import PostgresBarQueries
from stock_watch.cli import main
from stock_watch.open_api_client import FetchError
from stock_watch.sample_data.history_day import HistoryDay
from stock_watch.sample_data.loader import load_sample

NOW = datetime(2026, 12, 22, 9, 0, tzinfo=ZoneInfo("Asia/Taipei"))


def fake_fetch(code: str, start: date, end: date) -> list[HistoryDay]:
    """120 weekdays up to ``end``, whatever the code."""
    days = [d for d in (end - timedelta(days=i) for i in range(168)) if d.weekday() < 5]
    price = Decimal(100)
    return [HistoryDay(d, price, price, price, price, Decimal(0), 5000, 500000, 5, {}) for d in reversed(days)]


def test_the_site_can_show_every_sample_instrument(repository, empty_database):
    counts = load_sample(repository, fake_fetch, fetched_at=NOW)

    queries = PostgresBarQueries(empty_database)
    assert [(i.code, i.name) for i in queries.list_instruments()] == [
        ("TAIEX", "加權指數"),
        ("0001", "測試剛上市"),
        ("0002", "測試平盤"),
        ("0003", "測試停牌"),
        ("0050", "元大台灣50"),
        ("1259", "安心"),
        ("2330", "台積電"),
    ]
    assert {code: len(queries.find_daily_chart(code).bars) for code in counts} == counts
    assert counts["2330"] == 120
    assert counts["0001"] == 12


def test_loading_twice_keeps_the_same_days(repository):
    first = load_sample(repository, fake_fetch, fetched_at=NOW)
    assert load_sample(repository, fake_fetch, fetched_at=NOW) == first
    assert repository.count_index_bars("indicesReport/MI_5MINS_HIST", "TAIEX") == first["TAIEX"] == 120


def test_stores_nothing_when_one_fetch_fails(repository, empty_database):
    def fails_on_2330(code, start, end):
        if code == "2330":
            raise FetchError("FinMind回應 HTTP 402", transient=False)
        return fake_fetch(code, start, end)

    with pytest.raises(FetchError):
        load_sample(repository, fails_on_2330, fetched_at=NOW)
    assert PostgresBarQueries(empty_database).list_instruments() == []


def test_the_command_ignores_the_real_database_setting(empty_database, monkeypatch, capsys):
    # The real quotes must stay clean even if the variable points at them.
    monkeypatch.setenv("STOCK_WATCH_DATABASE_URL", "postgresql://127.0.0.1:1/nowhere?connect_timeout=1")
    monkeypatch.setattr("stock_watch.cli.SAMPLE_DATABASE_URL", empty_database)
    monkeypatch.setattr("stock_watch.cli.fetch_history", fake_fetch)

    assert main(["load-sample"]) == 0
    assert "2330 120" in capsys.readouterr().out


def test_the_command_explains_a_failed_fetch(empty_database, monkeypatch, capsys):
    def fails(code, start, end):
        raise FetchError("FinMind回應 HTTP 402", transient=False)

    monkeypatch.setattr("stock_watch.cli.SAMPLE_DATABASE_URL", empty_database)
    monkeypatch.setattr("stock_watch.cli.fetch_history", fails)

    assert main(["load-sample"]) == 1
    assert "FinMind回應 HTTP 402" in capsys.readouterr().err
