from collections import deque
from collections.abc import Sequence
from decimal import Decimal


def simple_moving_average(values: Sequence[Decimal | None], period: int) -> list[Decimal | None]:
    """Average of the latest ``period`` known values, aligned with ``values``.

    A missing value (a day without a board-lot trade) is skipped rather than
    counted as zero, and gets no average of its own. Until ``period`` values
    have been seen the average is None, shown as "–".
    """
    if period < 1:
        raise ValueError(f"period must be at least 1: {period}")
    window: deque[Decimal] = deque(maxlen=period)
    averages: list[Decimal | None] = []
    for value in values:
        if value is None:
            averages.append(None)
            continue
        window.append(value)
        averages.append(sum(window, Decimal(0)) / period if len(window) == period else None)
    return averages
