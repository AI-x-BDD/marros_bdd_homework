from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class Instrument:
    """Something with a daily chart: TAIEX or an OTC common stock."""

    code: str
    name: str


@dataclass(frozen=True)
class DailyBar:
    """One day on the chart; prices are ``None`` when there was no board-lot trade.

    ``volume_lots`` is ``None`` for an index, whose source has no volume.
    """

    data_date: date
    open: Decimal | None
    high: Decimal | None
    low: Decimal | None
    close: Decimal | None
    volume_lots: int | None


@dataclass(frozen=True)
class DailyChart:
    instrument: Instrument
    bars: tuple[DailyBar, ...]
