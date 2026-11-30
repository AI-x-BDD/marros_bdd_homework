from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class IndexBar:
    """One index's open, high, low and close for one trading day, as TWSE publishes them."""

    index_code: str
    data_date: date
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    raw: dict[str, str]


@dataclass(frozen=True)
class IndexBatch:
    """Every day TWSE returned in one response (the current month so far), oldest first."""

    bars: tuple[IndexBar, ...]

    @property
    def data_date(self) -> date:
        """The latest day in the response; a run is recorded against it."""
        return self.bars[-1].data_date

    @property
    def row_count(self) -> int:
        return len(self.bars)
