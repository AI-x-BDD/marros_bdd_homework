from datetime import date, timedelta
from decimal import Decimal

from stock_watch.charts.daily_chart import DailyBar
from stock_watch.indicators.daily_indicators import daily_indicators


def _bars(*closes):
    start = date(2026, 11, 2)
    return [
        DailyBar(start + timedelta(days=i), c, c, c, c, None)
        for i, c in enumerate(None if c is None else Decimal(c) for c in closes)
    ]


def test_gives_every_bar_its_moving_averages_and_bias():
    rows = daily_indicators(_bars(*(str(100 + i) for i in range(20))))

    assert len(rows) == 20
    assert rows[19]["ma5"] == Decimal("117")
    assert rows[19]["ma10"] == Decimal("114.5")
    assert rows[19]["ma20"] == Decimal("109.5")
    assert round(rows[19]["bias5"], 2) == Decimal("1.71")
    assert round(rows[19]["bias10"], 2) == Decimal("3.93")
    assert rows[18]["ma20"] is None


def test_a_day_without_a_close_has_no_values():
    rows = daily_indicators(_bars("10", None))

    assert set(rows[1].values()) == {None}


def test_gives_every_bar_its_kd():
    rows = daily_indicators(_bars(*(str(100 + i) for i in range(9))))

    assert rows[7]["k"] is None
    # Every close is the 9-day high, so RSV is 100 on day 9.
    assert round(rows[8]["k"], 2) == Decimal("66.67")
    assert round(rows[8]["d"], 2) == Decimal("55.56")


def test_gives_every_bar_its_macd():
    rows = daily_indicators(_bars(*(str(100 + i) for i in range(34))))

    assert rows[24]["dif"] is None
    assert rows[25]["dif"] == Decimal("7")
    assert (rows[33]["macd"], rows[33]["osc"]) == (Decimal("7"), Decimal("0"))
