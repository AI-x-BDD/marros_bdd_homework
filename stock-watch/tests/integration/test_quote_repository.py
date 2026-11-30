from dataclasses import replace
from datetime import date, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

import psycopg
import pytest

from stock_watch.quote_repository import CollectionRun
from stock_watch.tpex.quote_parser import parse_daily_quotes

TAIPEI = ZoneInfo("Asia/Taipei")
SOURCE = "tpex_mainboard_daily_close_quotes"
EVENING = datetime(2026, 11, 30, 18, 5, tzinfo=TAIPEI)
MORNING = datetime(2026, 12, 1, 8, 30, tzinfo=TAIPEI)
NOV_30 = date(2026, 11, 30)


def test_stores_every_field_with_its_source_and_fetch_time(repository, tpex_row):
    batch = parse_daily_quotes([tpex_row()])

    repository.save_batch(batch, source=SOURCE, fetched_at=EVENING)

    stored = repository.find_quote(SOURCE, "5483", NOV_30)
    assert stored.quote == batch.quotes[0]
    assert stored.source == SOURCE
    assert stored.fetched_at == EVENING


def test_keeps_prices_exact_and_empty_prices_empty(repository, tpex_row):
    batch = parse_daily_quotes(
        [tpex_row(Close="9999.95"), tpex_row(SecuritiesCompanyCode="1259", Close=" ---", Open="---")]
    )

    repository.save_batch(batch, source=SOURCE, fetched_at=EVENING)

    assert repository.find_quote(SOURCE, "5483", NOV_30).quote.close == Decimal("9999.95")
    no_trade = repository.find_quote(SOURCE, "1259", NOV_30).quote
    assert (no_trade.open, no_trade.close) == (None, None)


def test_saving_the_same_day_again_keeps_one_row_and_the_first_fetch_time(repository, tpex_row):
    batch = parse_daily_quotes([tpex_row(), tpex_row(SecuritiesCompanyCode="1565")])

    repository.save_batch(batch, source=SOURCE, fetched_at=EVENING)
    repository.save_batch(batch, source=SOURCE, fetched_at=MORNING)

    assert repository.count_quotes(SOURCE, NOV_30) == 2
    assert repository.find_quote(SOURCE, "5483", NOV_30).fetched_at == EVENING


def test_a_corrected_value_replaces_the_old_one_with_the_new_fetch_time(repository, tpex_row):
    repository.save_batch(parse_daily_quotes([tpex_row()]), source=SOURCE, fetched_at=EVENING)

    repository.save_batch(parse_daily_quotes([tpex_row(Close="149.50")]), source=SOURCE, fetched_at=MORNING)

    stored = repository.find_quote(SOURCE, "5483", NOV_30)
    assert stored.quote.close == Decimal("149.50")
    assert stored.fetched_at == MORNING


def test_a_batch_is_stored_completely_or_not_at_all(repository, tpex_row):
    batch = parse_daily_quotes([tpex_row(), tpex_row(SecuritiesCompanyCode="1565")])
    # A share count beyond bigint makes the second insert fail inside the transaction.
    broken = replace(batch, quotes=(batch.quotes[0], replace(batch.quotes[1], trading_shares=10**20)))

    with pytest.raises(psycopg.errors.NumericValueOutOfRange):
        repository.save_batch(broken, source=SOURCE, fetched_at=EVENING)

    assert repository.count_quotes(SOURCE, NOV_30) == 0


def test_finds_nothing_for_a_day_not_collected(repository):
    assert repository.find_quote(SOURCE, "5483", NOV_30) is None


def test_records_collection_runs_in_order(repository):
    failed = CollectionRun(
        source=SOURCE,
        started_at=EVENING,
        finished_at=EVENING,
        succeeded=False,
        data_date=None,
        row_count=None,
        source_last_modified=None,
        error="櫃買回應 HTTP 500",
    )
    succeeded = replace(
        failed,
        started_at=MORNING,
        finished_at=MORNING,
        succeeded=True,
        data_date=NOV_30,
        row_count=897,
        source_last_modified="Mon, 30 Nov 2026 15:30:06 GMT",
        error=None,
    )

    repository.record_run(failed)
    repository.record_run(succeeded)

    assert repository.list_runs() == [failed, succeeded]
