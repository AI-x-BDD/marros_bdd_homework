from collections.abc import Sequence
from decimal import Decimal

from stock_watch.charts.daily_chart import DailyBar
from stock_watch.indicators.bias import bias
from stock_watch.indicators.kd import stochastic_kd
from stock_watch.indicators.macd import macd
from stock_watch.indicators.moving_average import simple_moving_average

INDICATOR_NAMES = ("ma5", "ma10", "ma20", "bias5", "bias10", "k", "d", "dif", "macd", "osc")


def daily_indicators(bars: Sequence[DailyBar]) -> list[dict[str, Decimal | None]]:
    """Every indicator the daily chart shows, one row per bar, at full precision."""
    closes = [bar.close for bar in bars]
    averages = {n: simple_moving_average(closes, n) for n in (5, 10, 20)}
    highs = [bar.high for bar in bars]
    lows = [bar.low for bar in bars]
    k, d = stochastic_kd(highs, lows, closes)
    dif, signal, osc = macd(highs, lows, closes)
    series = {
        "ma5": averages[5],
        "ma10": averages[10],
        "ma20": averages[20],
        "bias5": bias(closes, averages[5]),
        "bias10": bias(closes, averages[10]),
        "k": k,
        "d": d,
        "dif": dif,
        "macd": signal,
        "osc": osc,
    }
    return [{name: series[name][i] for name in INDICATOR_NAMES} for i in range(len(bars))]
