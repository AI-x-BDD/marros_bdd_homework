from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any
from urllib.parse import urlencode

from stock_watch.invalid_response import InvalidResponseError
from stock_watch.open_api_client import OpenApiClient
from stock_watch.sample_data.history_day import HistoryDay

DATASET = "TaiwanStockPrice"
DEFAULT_URL = "https://api.finmindtrade.com/api/v4/data"


def fetch_history(code: str, start: date, end: date, *, base_url: str = DEFAULT_URL) -> list[HistoryDay]:
    """One code's whole history in a single request; FinMind needs no key for this."""
    query = urlencode({"dataset": DATASET, "data_id": code, "start_date": start, "end_date": end})
    client = OpenApiClient(f"{base_url}?{query}", source_name=DATASET, provider="FinMind")
    return parse_history(client.fetch().payload, code)


def parse_history(payload: Any, code: str) -> list[HistoryDay]:
    """Oldest first; rejects the whole response rather than leaving a hole in the history."""
    try:
        rows = payload["data"]
        days = sorted((_to_day(row) for row in rows), key=lambda day: day.data_date)
    except (KeyError, TypeError, ValueError, InvalidOperation):
        raise InvalidResponseError(f"FinMind 回的 {code} 格式不對") from None
    if not days:
        raise InvalidResponseError(f"FinMind 沒有 {code} 的歷史資料")
    return days


def _to_day(row: dict) -> HistoryDay:
    prices = [Decimal(str(row[field])) for field in ("open", "max", "min", "close")]
    change = Decimal(str(row["spread"]))
    # FinMind writes 0 where the exchange writes "---": nothing traded.
    traded = all(prices)
    open_, high, low, close = prices if traded else (None,) * 4
    return HistoryDay(
        data_date=date.fromisoformat(row["date"]),
        open=open_,
        high=high,
        low=low,
        close=close,
        change=change if traded else None,
        trading_shares=int(row["Trading_Volume"]),
        transaction_amount=int(row["Trading_money"]),
        transaction_count=int(row["Trading_turnover"]),
        raw=row,
    )
