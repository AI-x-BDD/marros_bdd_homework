from datetime import date
from decimal import Decimal
from typing import Any

from stock_watch.exchange_numbers import parse_decimal_or_none
from stock_watch.invalid_response import InvalidResponseError
from stock_watch.roc_date import parse_roc_date
from stock_watch.twse.index_bar import IndexBar, IndexBatch

# TWSE's report has no code for the weighted index, so stock-watch names it.
TAIEX = "TAIEX"

_PRICE_FIELDS = {
    "open": "OpeningIndex",
    "high": "HighestIndex",
    "low": "LowestIndex",
    "close": "ClosingIndex",
}
REQUIRED_FIELDS = ("Date", *_PRICE_FIELDS.values())


class InvalidIndexError(InvalidResponseError):
    """TWSE's index response cannot be trusted, so none of it is stored."""


def parse_index_bars(rows: Any) -> IndexBatch:
    """Turn TWSE ``indicesReport/MI_5MINS_HIST`` rows into TAIEX bars, rejecting anything doubtful."""
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise InvalidIndexError("證交所回的格式不對：應該是物件的清單")
    if not rows:
        raise InvalidIndexError("證交所回了空的清單")

    bars: dict[date, IndexBar] = {}
    for row in rows:
        label = str(row.get("Date", "?"))
        for field in REQUIRED_FIELDS:
            if field not in row:
                raise InvalidIndexError(f"證交所回的資料少了 {field} 欄（{label}）")
        try:
            day = parse_roc_date(row["Date"])
        except ValueError:
            raise InvalidIndexError(f"證交所回的日期看不懂：{row['Date']!r}") from None
        if day in bars:
            raise InvalidIndexError(f"證交所回的 {label} 出現兩次")
        prices = {name: _index_value(row, field, label) for name, field in _PRICE_FIELDS.items()}
        bars[day] = IndexBar(index_code=TAIEX, data_date=day, raw=dict(row), **prices)
    return IndexBatch(bars=tuple(bars[d] for d in sorted(bars)))


def _index_value(row: dict, field: str, label: str) -> Decimal:
    text = row[field]
    try:
        value = parse_decimal_or_none(text) if isinstance(text, str) else None
    except ValueError:
        value = None
    if value is None:
        raise InvalidIndexError(f"證交所回的 {label} 的 {field} 不是數字：{text!r}")
    return value
