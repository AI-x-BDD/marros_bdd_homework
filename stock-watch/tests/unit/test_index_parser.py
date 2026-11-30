from datetime import date
from decimal import Decimal

import pytest

from stock_watch.twse.index_parser import TAIEX, InvalidIndexError, parse_index_bars


def test_maps_each_day_of_the_month(twse_index_row):
    rows = [twse_index_row(Date="1151126", OpeningIndex="38435.99"), twse_index_row()]

    batch = parse_index_bars(rows)

    assert [b.data_date for b in batch.bars] == [date(2026, 11, 26), date(2026, 11, 27)]
    bar = batch.bars[1]
    assert bar.index_code == TAIEX == "TAIEX"
    assert (bar.open, bar.high, bar.low, bar.close) == (
        Decimal("39168.57"),
        Decimal("39495.41"),
        Decimal("38890.53"),
        Decimal("39308.08"),
    )
    assert bar.raw == twse_index_row()


def test_the_batch_date_is_the_latest_day_and_counts_the_days(twse_index_row):
    batch = parse_index_bars([twse_index_row(), twse_index_row(Date="1151126")])

    assert batch.data_date == date(2026, 11, 27)
    assert batch.row_count == 2


def test_rejects_an_empty_list():
    with pytest.raises(InvalidIndexError, match="證交所回了空的清單"):
        parse_index_bars([])


def test_rejects_a_response_that_is_not_a_list_of_objects(twse_index_row):
    with pytest.raises(InvalidIndexError, match="格式不對"):
        parse_index_bars({"Date": "1151127"})
    with pytest.raises(InvalidIndexError, match="格式不對"):
        parse_index_bars([twse_index_row(), 1])


def test_rejects_a_row_missing_a_field(twse_index_row):
    row = twse_index_row()
    del row["ClosingIndex"]
    with pytest.raises(InvalidIndexError, match="少了 ClosingIndex 欄（1151127）"):
        parse_index_bars([row])


@pytest.mark.parametrize("text", ["abc", "---", ""])
def test_rejects_a_value_that_is_not_a_number(twse_index_row, text):
    with pytest.raises(InvalidIndexError, match="1151127 的 ClosingIndex 不是數字"):
        parse_index_bars([twse_index_row(ClosingIndex=text)])


def test_rejects_an_unreadable_date(twse_index_row):
    with pytest.raises(InvalidIndexError, match="日期看不懂"):
        parse_index_bars([twse_index_row(Date="1151x27")])


def test_rejects_the_same_day_twice(twse_index_row):
    with pytest.raises(InvalidIndexError, match="1151127 出現兩次"):
        parse_index_bars([twse_index_row(), twse_index_row()])
