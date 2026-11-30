from collections.abc import Sequence
from decimal import Decimal

from stock_watch.indicators.exponential_moving_average import exponential_moving_average


def demand_index(high: Decimal | None, low: Decimal | None, close: Decimal | None) -> Decimal | None:
    """P = (high + low + 2 × close) ÷ 4, the input Taiwan quote screens use for MACD."""
    if high is None or low is None or close is None:
        return None
    return (high + low + 2 * close) / 4


def macd(
    highs: Sequence[Decimal | None],
    lows: Sequence[Decimal | None],
    closes: Sequence[Decimal | None],
    *,
    fast: int = 12,
    slow: int = 26,
    signal: int = 9,
) -> tuple[list[Decimal | None], list[Decimal | None], list[Decimal | None]]:
    """DIF, MACD (the signal line) and OSC, aligned with the input days.

    DIF = EMA(fast) − EMA(slow) of the demand index; MACD = EMA(signal) of
    DIF; OSC = DIF − MACD. A day without a trade gets no values.
    """
    if not len(highs) == len(lows) == len(closes):
        raise ValueError(f"{len(highs)} highs, {len(lows)} lows and {len(closes)} closes")
    demand = [demand_index(h, low, c) for h, low, c in zip(highs, lows, closes, strict=True)]
    fast_ema = exponential_moving_average(demand, fast)
    slow_ema = exponential_moving_average(demand, slow)
    dif = [None if f is None or s is None else f - s for f, s in zip(fast_ema, slow_ema, strict=True)]
    signal_line = exponential_moving_average(dif, signal)
    osc = [None if d is None or s is None else d - s for d, s in zip(dif, signal_line, strict=True)]
    return dif, signal_line, osc
