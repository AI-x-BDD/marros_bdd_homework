from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class WatchlistItem:
    """One watched instrument as of its latest stored day.

    The prices are None when that day had no board-lot trade, and the change
    is None for TAIEX until a previous day is stored.
    """

    code: str
    name: str
    data_date: date
    close: Decimal | None
    change: Decimal | None
    change_percent: Decimal | None
