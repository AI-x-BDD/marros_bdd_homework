from datetime import date, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest

from stock_watch.tpex.quote_parser import parse_daily_quotes
from stock_watch.twse.index_parser import parse_index_bars
from stock_watch.watchlist.postgres_watchlist import PostgresWatchlist
from stock_watch.watchlist.watchlist_item import WatchlistItem

FETCHED = datetime(2026, 11, 30, 18, 0, tzinfo=ZoneInfo("Asia/Taipei"))


@pytest.fixture
def watchlist(repository, empty_database, tpex_row, twse_index_row):
    repository.save_batch(
        parse_daily_quotes([tpex_row(Date="1151127", Close="141.50", Change="+1.00")]),
        source="tpex_mainboard_daily_close_quotes",
        fetched_at=FETCHED,
    )
    repository.save_batch(
        parse_daily_quotes(
            [
                tpex_row(Close="149.00", Change="+7.50"),
                tpex_row(SecuritiesCompanyCode="1565", CompanyName="精華", Close="299.80", Change="-0.20 "),
            ]
        ),
        source="tpex_mainboard_daily_close_quotes",
        fetched_at=FETCHED,
    )
    repository.save_index_batch(
        parse_index_bars([twse_index_row(Date="1151126", ClosingIndex="39151.81"), twse_index_row()]),
        source="indicesReport/MI_5MINS_HIST",
        fetched_at=FETCHED,
    )
    return PostgresWatchlist(empty_database)


def test_lists_items_in_the_order_they_were_added_with_the_latest_day(watchlist):
    assert watchlist.add("1565")
    assert watchlist.add("5483")
    assert watchlist.add("TAIEX")

    items = watchlist.items()

    assert [i.code for i in items] == ["1565", "5483", "TAIEX"]
    assert items[1] == WatchlistItem(
        "5483", "中美晶", date(2026, 11, 30), Decimal("149.00"), Decimal("7.50"), Decimal("7.50") / Decimal("141.50") * 100
    )


def test_taiex_change_comes_from_the_previous_stored_close(watchlist):
    watchlist.add("TAIEX")

    (item,) = watchlist.items()

    assert (item.name, item.data_date, item.close) == ("加權指數", date(2026, 11, 27), Decimal("39308.08"))
    assert item.change == Decimal("156.27")
    assert round(item.change_percent, 2) == Decimal("0.40")


def test_adding_twice_keeps_one_item_and_removing_is_idempotent(watchlist):
    watchlist.add("5483")
    watchlist.add("5483")
    assert [i.code for i in watchlist.items()] == ["5483"]

    watchlist.remove("5483")
    watchlist.remove("5483")
    assert watchlist.items() == []


def test_cannot_add_a_code_without_data(watchlist):
    assert not watchlist.add("9999")
    assert watchlist.items() == []


def test_readding_after_removal_moves_the_item_to_the_end(watchlist):
    watchlist.add("5483")
    watchlist.add("1565")
    watchlist.remove("5483")
    watchlist.add("5483")

    assert [i.code for i in watchlist.items()] == ["1565", "5483"]
