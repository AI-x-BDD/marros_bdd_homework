from decimal import Decimal


def change_percent(change: Decimal | None, previous_close: Decimal | None) -> Decimal | None:
    """漲跌幅: change ÷ previous close × 100, at full precision; None when either is unknown."""
    if change is None or previous_close is None or previous_close == 0:
        return None
    return change / previous_close * 100
