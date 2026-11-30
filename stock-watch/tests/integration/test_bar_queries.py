from datetime import date, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from stock_watch.charts.bar_queries import PostgresBarQueries
from stock_watch.charts.daily_chart import DailyBar, Instrument
from stock_watch.tpex.quote_parser import parse_daily_quotes
from stock_watch.twse.index_parser import parse_index_bars

TAIPEI = ZoneInfo("Asia/Taipei")
FETCHED = datetime(2026, 11, 30, 18, 0, tzinfo=TAIPEI)
TPEX = "tpex_mainboard_daily_close_quotes"
TWSE = "indicesReport/MI_5MINS_HIST"


def _save_quotes(repository, *rows):
    repository.save_batch(parse_daily_quotes(list(rows)), source=TPEX, fetched_at=FETCHED)


def test_lists_taiex_first_then_stocks_by_code_with_their_latest_name(
    repository, empty_database, tpex_row, twse_index_row
):
    _save_quotes(repository, tpex_row(Date="1151127", CompanyName="中美矽晶"), tpex_row(Date="1151127", SecuritiesCompanyCode="1565", CompanyName="精華"))
    _save_quotes(repository, tpex_row(), tpex_row(SecuritiesCompanyCode="1259", CompanyName="安心"))
    repository.save_index_batch(parse_index_bars([twse_index_row()]), source=TWSE, fetched_at=FETCHED)

    assert PostgresBarQueries(empty_database).list_instruments() == [
        Instrument("TAIEX", "加權指數"),
        Instrument("1259", "安心"),
        Instrument("1565", "精華"),
        Instrument("5483", "中美晶"),
    ]


def test_lists_no_taiex_before_it_is_collected(repository, empty_database, tpex_row):
    _save_quotes(repository, tpex_row())

    assert PostgresBarQueries(empty_database).list_instruments() == [Instrument("5483", "中美晶")]


def test_a_stock_chart_has_every_stored_day_oldest_first_with_volume_in_lots(repository, empty_database, tpex_row):
    _save_quotes(repository, tpex_row())
    _save_quotes(repository, tpex_row(Date="1151127", Open="140.00", High="142.50", Low="139.00", Close="141.50", TradingShares="5000000"))

    chart = PostgresBarQueries(empty_database).find_daily_chart("5483")

    assert chart.instrument == Instrument("5483", "中美晶")
    assert chart.bars == (
        DailyBar(date(2026, 11, 27), Decimal("140.00"), Decimal("142.50"), Decimal("139.00"), Decimal("141.50"), 5000),
        DailyBar(date(2026, 11, 30), Decimal("145.50"), Decimal("151.00"), Decimal("143.50"), Decimal("149.00"), 8977),
    )


def test_a_day_without_board_lot_trade_has_no_prices(repository, empty_database, tpex_row):
    _save_quotes(
        repository,
        tpex_row(SecuritiesCompanyCode="1259", Open="---", High="---", Low="---", Close=" ---", Change="---", TradingShares="218"),
    )

    (bar,) = PostgresBarQueries(empty_database).find_daily_chart("1259").bars

    assert bar == DailyBar(date(2026, 11, 30), None, None, None, None, 0)


def test_the_taiex_chart_has_no_volume(repository, empty_database, twse_index_row):
    repository.save_index_batch(
        parse_index_bars([twse_index_row(), twse_index_row(Date="1151126")]), source=TWSE, fetched_at=FETCHED
    )

    chart = PostgresBarQueries(empty_database).find_daily_chart("TAIEX")

    assert chart.instrument == Instrument("TAIEX", "加權指數")
    assert [b.data_date for b in chart.bars] == [date(2026, 11, 26), date(2026, 11, 27)]
    assert chart.bars[1].close == Decimal("39308.08")
    assert {b.volume_lots for b in chart.bars} == {None}


def test_finds_no_chart_for_an_unknown_code(repository, empty_database):
    queries = PostgresBarQueries(empty_database)
    assert queries.find_daily_chart("9999") is None
    assert queries.find_daily_chart("TAIEX") is None
