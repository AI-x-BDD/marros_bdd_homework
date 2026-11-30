from collections.abc import Sequence
from decimal import Decimal


def exponential_moving_average(values: Sequence[Decimal | None], period: int) -> list[Decimal | None]:
    """EMA with smoothing 2 ÷ (period + 1), aligned with ``values``.

    The sources do not say how to seed it; the first value is the simple
    average of the first ``period`` known values, so nothing is shown before
    a full period has passed (assumed in the F6 feature file). Missing values
    are skipped and get no EMA of their own.
    """
    if period < 1:
        raise ValueError(f"period must be at least 1: {period}")
    alpha = Decimal(2) / (period + 1)
    seen: list[Decimal] = []
    ema: Decimal | None = None
    result: list[Decimal | None] = []
    for value in values:
        if value is None:
            result.append(None)
            continue
        if ema is None:
            seen.append(value)
            if len(seen) == period:
                ema = sum(seen, Decimal(0)) / period
            result.append(ema)
            continue
        ema = ema + alpha * (value - ema)
        result.append(ema)
    return result
