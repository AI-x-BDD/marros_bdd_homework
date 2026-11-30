"""F3: daily candles (日 K) for one OTC stock or the TAIEX."""
from dataclasses import dataclass
import sqlite3


@dataclass(frozen=True)
class Bar:
    data_date: str
    open: float | None
    high: float | None
    low: float | None
    close: float | None
    volume: int | None  # shares (股)


def daily_bars(conn: sqlite3.Connection, market: str, code: str) -> list[Bar]:
    """All stored days, oldest first."""
    rows = conn.execute(
        "SELECT data_date, open, high, low, close, volume FROM daily_bar"
        " WHERE market = ? AND code = ? ORDER BY data_date",
        (market, code),
    ).fetchall()
    return [Bar(*r) for r in rows]


def to_lots(shares: int | None) -> int | None:
    """Shares to lots (張) for display, rounded to whole lots."""
    if shares is None:
        return None
    return int(shares / 1000 + 0.5)
