import pytest

from stock_watch.charts.lots import shares_to_lots


@pytest.mark.parametrize(
    ("shares", "lots"),
    [(8976718, 8977), (1500, 2), (1499, 1), (500, 1), (499, 0), (218, 0), (0, 0), (5000000, 5000)],
)
def test_rounds_half_up_to_whole_lots(shares, lots):
    assert shares_to_lots(shares) == lots


def test_rejects_negative_shares():
    with pytest.raises(ValueError):
        shares_to_lots(-1)
