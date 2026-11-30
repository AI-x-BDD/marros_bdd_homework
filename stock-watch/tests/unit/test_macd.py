from decimal import Decimal

import pytest

from stock_watch.indicators.macd import demand_index, macd

CLOSES = [Decimal(100 + t) for t in range(1, 36)]
HIGHS = [c + 2 for c in CLOSES]
LOWS = [c - 4 for c in CLOSES]


def _rounded(values):
    return [None if v is None else round(v, 2) for v in values]


def test_demand_index_weighs_the_close_twice():
    assert demand_index(Decimal("110"), Decimal("100"), Decimal("105")) == Decimal("105")
    assert demand_index(Decimal("122"), Decimal("98"), Decimal("102")) == Decimal("106")
    assert demand_index(None, Decimal("98"), Decimal("102")) is None


def test_dif_from_day_26_and_macd_from_day_34():
    dif, signal, osc = macd(HIGHS, LOWS, CLOSES)

    assert dif[24] is None and dif[25] == Decimal("7")
    assert signal[32] is None and osc[32] is None
    assert (signal[33], osc[33]) == (Decimal("7"), Decimal("0"))


def test_reads_the_demand_index_rather_than_the_close():
    highs = HIGHS[:-1] + [CLOSES[-1] + 20]

    dif, signal, osc = macd(highs, LOWS, CLOSES)

    assert _rounded([dif[34], signal[34], osc[34]]) == [Decimal("7.36"), Decimal("7.07"), Decimal("0.29")]


def test_a_day_without_a_trade_has_no_values_and_is_skipped():
    gap = 30
    dif, signal, osc = macd(
        HIGHS[:gap] + [None] + HIGHS[gap:], LOWS[:gap] + [None] + LOWS[gap:], CLOSES[:gap] + [None] + CLOSES[gap:]
    )

    assert (dif[gap], signal[gap], osc[gap]) == (None, None, None)
    assert (signal[34], osc[34]) == (Decimal("7"), Decimal("0"))


def test_rejects_series_of_different_lengths():
    with pytest.raises(ValueError):
        macd(HIGHS, LOWS, CLOSES[:-1])
