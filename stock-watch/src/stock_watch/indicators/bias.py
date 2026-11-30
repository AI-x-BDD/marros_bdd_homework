from collections.abc import Sequence
from decimal import Decimal


def bias(closes: Sequence[Decimal | None], averages: Sequence[Decimal | None]) -> list[Decimal | None]:
    """BIAS(n) = (close − MAn) ÷ MAn × 100, day by day; None where either side is missing."""
    if len(closes) != len(averages):
        raise ValueError(f"{len(closes)} closes but {len(averages)} averages")
    return [
        None if close is None or average is None or average == 0 else (close - average) / average * 100
        for close, average in zip(closes, averages, strict=True)
    ]
