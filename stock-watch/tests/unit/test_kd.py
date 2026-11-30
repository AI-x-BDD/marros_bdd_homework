from decimal import Decimal

import pytest

from stock_watch.indicators.kd import stochastic_kd


def _d(*values):
    return [None if v is None else Decimal(v) for v in values]


HIGHS = _d("100", "102", "104", "106", "110", "108", "105", "103", "107", "109")
LOWS = _d("90", "92", "95", "98", "100", "101", "97", "96", "100", "103")
CLOSES = _d("95", "100", "103", "99", "108", "102", "98", "101", "105", "108")


def _rounded(values):
    return [None if v is None else round(v, 2) for v in values]


def test_starts_from_50_on_the_ninth_day():
    k, d = stochastic_kd(HIGHS, LOWS, CLOSES)

    assert k[:8] == [None] * 8 and d[:8] == [None] * 8
    # RSV on day 9 is (105 - 90) / (110 - 90) * 100 = 75.
    assert _rounded(k[8:]) == _d("58.33", "68.52")
    assert _rounded(d[8:]) == _d("52.78", "58.02")


def test_keeps_full_precision():
    k, _ = stochastic_kd(HIGHS, LOWS, CLOSES)

    assert k[8] == (2 * Decimal(50) + Decimal(75)) / 3


def test_a_flat_range_counts_as_rsv_50():
    flat = _d(*["100"] * 9)

    k, d = stochastic_kd(flat, flat, flat, seed=Decimal(80))

    assert k[8] == (2 * Decimal(80) + 50) / 3
    assert d[8] == (2 * Decimal(80) + k[8]) / 3


def test_skips_a_day_without_a_trade():
    k, d = stochastic_kd(
        HIGHS[:5] + [None] + HIGHS[5:], LOWS[:5] + [None] + LOWS[5:], CLOSES[:5] + [None] + CLOSES[5:]
    )

    assert k[5] is None and d[5] is None
    assert _rounded(k[9:]) == _d("58.33", "68.52")


def test_rejects_series_of_different_lengths_and_bad_periods():
    with pytest.raises(ValueError):
        stochastic_kd(HIGHS, LOWS, CLOSES[:-1])
    with pytest.raises(ValueError):
        stochastic_kd(HIGHS, LOWS, CLOSES, period=0)
    with pytest.raises(ValueError):
        stochastic_kd(HIGHS, LOWS, CLOSES, smoothing=0)
