from decimal import Decimal

import pytest

from stock_watch.exchange_numbers import parse_count, parse_decimal_or_none


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("149.00", Decimal("149.00")),
        ("+7.50", Decimal("7.50")),
        ("-0.20 ", Decimal("-0.20")),
        ("0.00 ", Decimal("0.00")),
        (" 9999.95", Decimal("9999.95")),
    ],
)
def test_parses_prices_and_signed_changes_exactly(text, expected):
    parsed = parse_decimal_or_none(text)
    assert parsed == expected
    assert str(parsed) == str(expected)  # keeps the scale, so 149.00 stays 149.00


@pytest.mark.parametrize("text", ["---", " ---", "--- ", "--"])
def test_dash_placeholders_mean_no_value(text):
    assert parse_decimal_or_none(text) is None


@pytest.mark.parametrize("text", ["", "abc", "1,234.5", "NaN", "Infinity", "1e3"])
def test_rejects_text_that_is_not_a_plain_decimal(text):
    with pytest.raises(ValueError):
        parse_decimal_or_none(text)


def test_parses_counts_as_integers():
    assert parse_count("12969801170") == 12969801170
    assert parse_count(" 0 ") == 0


@pytest.mark.parametrize("text", ["", "---", "-1", "1.0", "1,000"])
def test_rejects_counts_that_are_not_whole_numbers(text):
    with pytest.raises(ValueError):
        parse_count(text)
