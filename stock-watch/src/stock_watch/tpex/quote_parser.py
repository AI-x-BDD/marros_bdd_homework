import re
from typing import Any

from stock_watch.exchange_numbers import parse_count, parse_decimal_or_none
from stock_watch.invalid_response import InvalidResponseError
from stock_watch.roc_date import parse_roc_date
from stock_watch.tpex.daily_quote import DailyQuote, QuoteBatch

# Field names exactly as TPEx spells them ("LatesAskPrice" is TPEx's typo).
REQUIRED_FIELDS = (
    "Date",
    "SecuritiesCompanyCode",
    "CompanyName",
    "Close",
    "Change",
    "Open",
    "High",
    "Low",
    "Average",
    "TradingShares",
    "TransactionAmount",
    "TransactionNumber",
    "LatestBidPrice",
    "LatesAskPrice",
    "Capitals",
    "NextReferencePrice",
    "NextLimitUp",
    "NextLimitDown",
)

# Common stock (普通股) codes are four digits; ETFs, warrants and preferred
# shares are longer (see stock-watch/docs/data-sources/資料來源研究.md, section 3).
_COMMON_STOCK_CODE = re.compile(r"\d{4}")


class InvalidQuotesError(InvalidResponseError):
    """The response cannot be trusted as one day's quotes; the message is shown to the user."""


def is_common_stock(code: str) -> bool:
    return bool(_COMMON_STOCK_CODE.fullmatch(code))


def parse_daily_quotes(rows: Any) -> QuoteBatch:
    """Turn the decoded JSON of ``tpex_mainboard_daily_close_quotes`` into a batch.

    Rejects the whole response rather than storing part of it, so a day is
    either collected completely or recorded as a failure.
    """
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise InvalidQuotesError("櫃買回的資料格式不對：不是物件的清單")
    if not rows:
        raise InvalidQuotesError("櫃買回了空的清單")

    stock_rows = [row for row in rows if is_common_stock(str(row.get("SecuritiesCompanyCode", "")).strip())]
    if not stock_rows:
        raise InvalidQuotesError("櫃買回的資料裡沒有上櫃普通股")

    for row in stock_rows:
        missing = [field for field in REQUIRED_FIELDS if not isinstance(row.get(field), str)]
        if missing:
            raise InvalidQuotesError(f"櫃買回的資料少了 {'、'.join(missing)} 欄（{row['SecuritiesCompanyCode']}）")

    roc_dates = sorted({row["Date"].strip() for row in stock_rows})
    if len(roc_dates) > 1:
        raise InvalidQuotesError(f"櫃買回的資料有兩個以上的資料日期：{'、'.join(roc_dates)}")
    try:
        data_date = parse_roc_date(roc_dates[0])
    except ValueError:
        raise InvalidQuotesError(f"櫃買回的資料日期看不懂：{roc_dates[0]!r}") from None

    quotes: list[DailyQuote] = []
    seen: set[str] = set()
    for row in stock_rows:
        code = row["SecuritiesCompanyCode"].strip()
        if code in seen:
            raise InvalidQuotesError(f"櫃買回的資料裡 {code} 出現兩次")
        seen.add(code)
        quotes.append(_to_quote(row, code, data_date))
    return QuoteBatch(data_date=data_date, quotes=tuple(quotes))


def _to_quote(row: dict[str, str], code: str, data_date) -> DailyQuote:
    def price(field: str):
        return _parse(code, field, row[field], parse_decimal_or_none)

    def count(field: str):
        return _parse(code, field, row[field], parse_count)

    return DailyQuote(
        code=code,
        name=row["CompanyName"].strip(),
        data_date=data_date,
        open=price("Open"),
        high=price("High"),
        low=price("Low"),
        close=price("Close"),
        change=price("Change"),
        average=price("Average"),
        trading_shares=count("TradingShares"),
        transaction_amount=count("TransactionAmount"),
        transaction_count=count("TransactionNumber"),
        latest_bid_price=price("LatestBidPrice"),
        latest_ask_price=price("LatesAskPrice"),
        issued_shares=count("Capitals"),
        next_reference_price=price("NextReferencePrice"),
        next_limit_up=price("NextLimitUp"),
        next_limit_down=price("NextLimitDown"),
        raw=dict(row),
    )


def _parse(code: str, field: str, text: str, parser):
    try:
        return parser(text)
    except ValueError:
        raise InvalidQuotesError(f"櫃買回的 {code} 的 {field} 不是數字：{text!r}") from None
