"""Stocks for the cases real history does not offer; the same input always gives the same days."""

from collections.abc import Sequence
from datetime import date
from decimal import Decimal

from stock_watch.sample_data.history_day import HistoryDay

_SHARES = 1_000_000
_SUSPENDED_MONTH = 10
_SUSPENDED_DAY = date(2026, 12, 8)


def newly_listed(trading_days: Sequence[date]) -> list[HistoryDay]:
    """Too few days for a 20-day average."""
    return _with_closes(trading_days[-12:], [Decimal(50 + i) for i in range(12)])


def flat_price(trading_days: Sequence[date]) -> list[HistoryDay]:
    """High equals low on every day, so RSV would divide by zero."""
    return _with_closes(trading_days[-60:], [Decimal(20)] * 60, spread=Decimal(0))


def suspended(trading_days: Sequence[date]) -> list[HistoryDay]:
    """No trade for the whole of October and on one Tuesday in December."""
    days = trading_days[-120:]
    closes = [
        None if day.month == _SUSPENDED_MONTH or day == _SUSPENDED_DAY else Decimal(30 + i % 7)
        for i, day in enumerate(days)
    ]
    return _with_closes(days, closes)


def _with_closes(
    days: Sequence[date], closes: Sequence[Decimal | None], *, spread: Decimal = Decimal("0.5")
) -> list[HistoryDay]:
    history = []
    previous = None
    for day, close in zip(days, closes, strict=True):
        traded = close is not None
        shares = _SHARES if traded else 0
        history.append(
            HistoryDay(
                data_date=day,
                open=close - spread if traded else None,
                high=close + spread if traded else None,
                low=close - 2 * spread if traded else None,
                close=close,
                change=close - previous if traded and previous is not None else None,
                trading_shares=shares,
                transaction_amount=int(close * shares) if traded else 0,
                transaction_count=100 if traded else 0,
                raw={"made_up": True},
            )
        )
        previous = close if traded else previous
    return history
