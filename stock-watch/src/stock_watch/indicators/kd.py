from collections import deque
from collections.abc import Sequence
from decimal import Decimal

# The sources do not say what RSV is when the nine-day high equals the low;
# 50 (the middle) is assumed until the requester confirms (F5 feature file).
FLAT_RANGE_RSV = Decimal(50)


def stochastic_kd(
    highs: Sequence[Decimal | None],
    lows: Sequence[Decimal | None],
    closes: Sequence[Decimal | None],
    *,
    period: int = 9,
    smoothing: int = 3,
    seed: Decimal = Decimal(50),
) -> tuple[list[Decimal | None], list[Decimal | None]]:
    """KD as Taiwan quote screens draw it: K and D start from ``seed`` and are smoothed by 1/``smoothing``.

    RSV = (close − lowest low) ÷ (highest high − lowest low) × 100 over the
    last ``period`` traded days. A day without a trade is skipped and gets
    no value; the next traded day carries on from the previous one.
    """
    if not len(highs) == len(lows) == len(closes):
        raise ValueError(f"{len(highs)} highs, {len(lows)} lows and {len(closes)} closes")
    if period < 1 or smoothing < 1:
        raise ValueError(f"period and smoothing must be at least 1: {period}, {smoothing}")
    window: deque[tuple[Decimal, Decimal]] = deque(maxlen=period)
    k = d = seed
    ks: list[Decimal | None] = []
    ds: list[Decimal | None] = []
    for high, low, close in zip(highs, lows, closes, strict=True):
        if high is None or low is None or close is None:
            ks.append(None)
            ds.append(None)
            continue
        window.append((high, low))
        if len(window) < period:
            ks.append(None)
            ds.append(None)
            continue
        highest = max(h for h, _ in window)
        lowest = min(low_ for _, low_ in window)
        rsv = FLAT_RANGE_RSV if highest == lowest else (close - lowest) / (highest - lowest) * 100
        k = ((smoothing - 1) * k + rsv) / smoothing
        d = ((smoothing - 1) * d + k) / smoothing
        ks.append(k)
        ds.append(d)
    return ks, ds
