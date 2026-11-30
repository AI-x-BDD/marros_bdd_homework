from datetime import date, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from stock_watch.twse.index_parser import parse_index_bars

TAIPEI = ZoneInfo("Asia/Taipei")
SOURCE = "indicesReport/MI_5MINS_HIST"
EVENING = datetime(2026, 11, 30, 18, 0, tzinfo=TAIPEI)
MORNING = datetime(2026, 12, 1, 8, 30, tzinfo=TAIPEI)
NOV_27 = date(2026, 11, 27)


def test_stores_each_day_with_source_and_fetch_time(repository, twse_index_row):
    batch = parse_index_bars([twse_index_row(Date="1151126"), twse_index_row()])

    repository.save_index_batch(batch, source=SOURCE, fetched_at=EVENING)

    stored = repository.find_index_bar(SOURCE, "TAIEX", NOV_27)
    assert stored.bar == batch.bars[1]
    assert stored.source == SOURCE
    assert stored.fetched_at == EVENING
    assert repository.count_index_bars(SOURCE, "TAIEX") == 2


def test_an_unchanged_day_keeps_its_first_fetch_time_and_a_corrected_one_is_replaced(repository, twse_index_row):
    repository.save_index_batch(
        parse_index_bars([twse_index_row(Date="1151126"), twse_index_row()]), source=SOURCE, fetched_at=EVENING
    )

    repository.save_index_batch(
        parse_index_bars([twse_index_row(Date="1151126"), twse_index_row(ClosingIndex="39310.00")]),
        source=SOURCE,
        fetched_at=MORNING,
    )

    assert repository.find_index_bar(SOURCE, "TAIEX", date(2026, 11, 26)).fetched_at == EVENING
    corrected = repository.find_index_bar(SOURCE, "TAIEX", NOV_27)
    assert corrected.bar.close == Decimal("39310.00")
    assert corrected.fetched_at == MORNING


def test_finds_nothing_for_a_day_not_collected(repository):
    assert repository.find_index_bar(SOURCE, "TAIEX", NOV_27) is None
