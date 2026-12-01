import pytest

from stock_watch.charts.daily_chart import Instrument
from stock_watch.charts.instrument_search import SEARCH_LIMIT, normalize, search_instruments

INSTRUMENTS = [
    Instrument("6274", "台燿"),
    Instrument("3357", "臺慶科"),
    Instrument("TAIEX", "加權指數"),
    Instrument("2035", "唐榮"),
    Instrument("4971", "IET-KY"),
    Instrument("00635U", "期元大S&P黃金"),
    Instrument("700019", "宏捷科統一5C購01"),
]


def codes(query: str) -> list[str]:
    return [i.code for i in search_instruments(INSTRUMENTS, query).instruments]


@pytest.mark.parametrize(
    ("typed", "expected"),
    [
        ("２０３５", "2035"),  # full-width digits from a Chinese input method
        ("TaIeX", "taiex"),
        ("臺灣", "台灣"),
        ("  台 ", "台"),
    ],
)
def test_normalize_folds_width_case_and_tai(typed, expected):
    assert normalize(typed) == expected


def test_digits_match_the_start_of_a_code_only():
    assert codes("5") == []  # 700019's name has a 5, but digits only look at codes
    assert codes("20") == ["2035"]
    assert codes("7") == ["700019"]


def test_text_matches_anywhere_in_the_name():
    assert codes("燿") == ["6274"]
    assert codes("黃金") == ["00635U"]


def test_tai_and_its_traditional_form_find_each_other():
    assert codes("台") == ["3357", "6274"]
    assert codes("臺") == ["3357", "6274"]


def test_letters_ignore_case_and_also_match_the_start_of_a_code():
    assert codes("ky") == ["4971"]
    assert codes("taiex") == ["TAIEX"]
    assert codes("00635u") == ["00635U"]


def test_taiex_comes_first_then_codes_in_order():
    assert codes("t") == ["TAIEX", "4971"]


def test_full_width_digits_search_codes():
    assert codes("２") == ["2035"]


def test_a_blank_query_finds_nothing():
    result = search_instruments(INSTRUMENTS, "   ")
    assert (result.instruments, result.total) == ((), 0)


def test_lists_at_most_the_limit_but_counts_every_match():
    many = [Instrument(str(5000 + n), f"測試{n}") for n in range(SEARCH_LIMIT + 10)]
    result = search_instruments(many, "5")
    assert (len(result.instruments), result.total) == (SEARCH_LIMIT, SEARCH_LIMIT + 10)
    assert result.instruments[0].code == "5000"
