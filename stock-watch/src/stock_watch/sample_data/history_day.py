from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class HistoryDay:
    """One past trading day of the sample data; prices are ``None`` when nothing traded."""

    data_date: date
    open: Decimal | None
    high: Decimal | None
    low: Decimal | None
    close: Decimal | None
    change: Decimal | None
    trading_shares: int
    transaction_amount: int
    transaction_count: int
    raw: dict
