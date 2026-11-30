SHARES_PER_LOT = 1000


def shares_to_lots(shares: int) -> int:
    """Convert exchange shares to lots (張), rounding half up as Taiwan quote screens do."""
    if shares < 0:
        raise ValueError(f"shares must not be negative: {shares}")
    return (shares + SHARES_PER_LOT // 2) // SHARES_PER_LOT
