from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class DailyQuote:
    """One stock's after-hours quote for one trading day, in exchange units.

    Volume is in shares and amounts in NTD, as TPEx publishes them. Prices are
    ``None`` when the stock had no board-lot trade that day (TPEx shows ``---``).
    """

    code: str
    name: str
    data_date: date
    open: Decimal | None
    high: Decimal | None
    low: Decimal | None
    close: Decimal | None
    change: Decimal | None
    average: Decimal | None
    trading_shares: int
    transaction_amount: int
    transaction_count: int
    latest_bid_price: Decimal | None
    latest_ask_price: Decimal | None
    issued_shares: int
    next_reference_price: Decimal | None
    next_limit_up: Decimal | None
    next_limit_down: Decimal | None
    raw: dict[str, str]


@dataclass(frozen=True)
class QuoteBatch:
    """All common-stock quotes TPEx returned in one response; they share one data date."""

    data_date: date
    quotes: tuple[DailyQuote, ...]

    @property
    def row_count(self) -> int:
        return len(self.quotes)
