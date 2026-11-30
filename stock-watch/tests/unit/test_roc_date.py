from datetime import date

import pytest

from stock_watch.roc_date import parse_roc_date


def test_converts_a_seven_digit_roc_date():
    assert parse_roc_date("1151130") == date(2026, 11, 30)


def test_converts_a_six_digit_roc_date_from_before_roc_100():
    assert parse_roc_date("991231") == date(2010, 12, 31)


def test_ignores_surrounding_spaces():
    assert parse_roc_date(" 1151127 ") == date(2026, 11, 27)


@pytest.mark.parametrize("text", ["", "115113", "11511300", "1151131", "11513x0", "1150230"])
def test_rejects_text_that_is_not_a_roc_date(text):
    with pytest.raises(ValueError):
        parse_roc_date(text)
