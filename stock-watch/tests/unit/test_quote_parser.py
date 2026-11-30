import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from stock_watch.tpex.quote_parser import InvalidQuotesError, is_common_stock, parse_daily_quotes


@pytest.mark.parametrize("code", ["5483", "1259"])
def test_four_digit_codes_are_common_stocks(code):
    assert is_common_stock(code)


@pytest.mark.parametrize("code", ["006201", "00411A", "8349A", "700019", "123", ""])
def test_other_codes_are_not_common_stocks(code):
    assert not is_common_stock(code)


def test_keeps_only_common_stocks(tpex_row):
    batch = parse_daily_quotes(
        [
            tpex_row(SecuritiesCompanyCode="5483"),
            tpex_row(SecuritiesCompanyCode="006201", CompanyName="元大富櫃50"),
            tpex_row(SecuritiesCompanyCode="8349A"),
            tpex_row(SecuritiesCompanyCode="700019"),
        ]
    )
    assert [q.code for q in batch.quotes] == ["5483"]
    assert batch.row_count == 1


def test_maps_every_field_in_exchange_units(tpex_row):
    row = tpex_row()
    batch = parse_daily_quotes([row])

    assert batch.data_date == date(2026, 11, 30)
    quote = batch.quotes[0]
    assert quote.code == "5483"
    assert quote.name == "中美晶"
    assert quote.data_date == date(2026, 11, 30)
    assert (quote.open, quote.high, quote.low, quote.close) == (
        Decimal("145.50"),
        Decimal("151.00"),
        Decimal("143.50"),
        Decimal("149.00"),
    )
    assert quote.change == Decimal("7.50")
    assert quote.average == Decimal("148.04")
    assert quote.trading_shares == 8976718
    assert quote.transaction_amount == 1328896176
    assert quote.transaction_count == 8392
    assert quote.latest_bid_price == Decimal("149.00")
    assert quote.latest_ask_price == Decimal("150.00")
    assert quote.issued_shares == 641221651
    assert quote.next_reference_price == Decimal("149.00")
    assert quote.next_limit_up == Decimal("163.50")
    assert quote.next_limit_down == Decimal("134.50")
    assert quote.raw == row


def test_a_stock_with_no_board_lot_trade_has_no_prices_but_keeps_volume(tpex_row):
    batch = parse_daily_quotes(
        [
            tpex_row(
                SecuritiesCompanyCode="1259",
                Close=" ---",
                Change="--- ",
                Open="---",
                High="---",
                Low="---",
                TradingShares="218",
                TransactionNumber="43",
                NextReferencePrice="69.80",
            )
        ]
    )
    quote = batch.quotes[0]
    assert (quote.open, quote.high, quote.low, quote.close, quote.change) == (None,) * 5
    assert (quote.trading_shares, quote.transaction_count) == (218, 43)
    assert quote.next_reference_price == Decimal("69.80")


def test_rejects_an_empty_list():
    with pytest.raises(InvalidQuotesError, match="空的清單"):
        parse_daily_quotes([])


def test_rejects_a_response_that_is_not_a_list_of_objects(tpex_row):
    with pytest.raises(InvalidQuotesError, match="格式不對"):
        parse_daily_quotes({"Date": "1151130"})
    with pytest.raises(InvalidQuotesError, match="格式不對"):
        parse_daily_quotes([tpex_row(), "5483"])


def test_rejects_a_list_without_common_stocks(tpex_row):
    with pytest.raises(InvalidQuotesError, match="沒有上櫃普通股"):
        parse_daily_quotes([tpex_row(SecuritiesCompanyCode="006201")])


def test_rejects_a_stock_row_missing_a_field(tpex_row):
    row = tpex_row()
    del row["Close"]
    with pytest.raises(InvalidQuotesError, match="少了 Close 欄"):
        parse_daily_quotes([row])


def test_rejects_rows_from_more_than_one_data_date(tpex_row):
    with pytest.raises(InvalidQuotesError, match="1151127、1151130"):
        parse_daily_quotes([tpex_row(), tpex_row(SecuritiesCompanyCode="1565", Date="1151127")])


def test_rejects_an_unreadable_data_date(tpex_row):
    with pytest.raises(InvalidQuotesError, match="資料日期"):
        parse_daily_quotes([tpex_row(Date="11511x0")])


def test_rejects_a_value_that_is_not_a_number(tpex_row):
    with pytest.raises(InvalidQuotesError, match="5483 的 Close"):
        parse_daily_quotes([tpex_row(Close="abc")])


def test_rejects_the_same_stock_twice(tpex_row):
    with pytest.raises(InvalidQuotesError, match="5483 出現兩次"):
        parse_daily_quotes([tpex_row(), tpex_row()])


def test_parses_rows_saved_from_the_real_response_of_2026_11_30():
    # Ten rows copied verbatim from TPEx on 2026-12-01 00:43, covering an ETF,
    # an active ETF, a warrant, a preferred share, a fall, an unchanged close,
    # a limit-up stock with ask 0.00 and two stocks with no board-lot trade.
    fixture = Path(__file__).parent.parent / "fixtures" / "tpex_daily_close_quotes_1151130_sample.json"
    rows = json.loads(fixture.read_text(encoding="utf-8"))

    batch = parse_daily_quotes(rows)

    by_code = {q.code: q for q in batch.quotes}
    assert sorted(by_code) == ["1259", "1268", "1565", "3629", "5483", "6488"]
    assert by_code["1565"].change == Decimal("-0.20")
    assert by_code["1268"].change == Decimal("0.00")
    assert by_code["6488"].latest_ask_price == Decimal("0.00")
    assert by_code["3629"].close is None and by_code["3629"].trading_shares == 0
