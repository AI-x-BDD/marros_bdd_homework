import psycopg

from stock_watch.charts.bar_queries import INDEX_SOURCE, STOCK_SOURCE, TAIEX_NAME
from stock_watch.twse.index_parser import TAIEX
from stock_watch.watchlist.change import change_percent
from stock_watch.watchlist.watchlist_item import WatchlistItem


class PostgresWatchlist:
    """The personal watchlist, stored next to the collected data."""

    def __init__(self, conninfo: str):
        self._conninfo = conninfo

    def add(self, code: str) -> bool:
        """Add ``code`` at the end unless it is already there; False if nothing is stored for it."""
        with psycopg.connect(self._conninfo) as conn, conn.transaction():
            if not _has_data(conn, code):
                return False
            conn.execute("INSERT INTO watchlist_items (code) VALUES (%s) ON CONFLICT (code) DO NOTHING", (code,))
        return True

    def remove(self, code: str) -> None:
        with psycopg.connect(self._conninfo) as conn:
            conn.execute("DELETE FROM watchlist_items WHERE code = %s", (code,))

    def items(self) -> list[WatchlistItem]:
        """Every item in the order it was added, as of its latest stored day."""
        with psycopg.connect(self._conninfo) as conn:
            codes = [code for (code,) in conn.execute("SELECT code FROM watchlist_items ORDER BY position")]
            items = [_index_item(conn) if code == TAIEX else _stock_item(conn, code) for code in codes]
        return [item for item in items if item is not None]


def _has_data(conn: psycopg.Connection, code: str) -> bool:
    if code == TAIEX:
        query = "SELECT EXISTS (SELECT 1 FROM index_daily_bars WHERE source = %s AND index_code = %s)"
        return conn.execute(query, (INDEX_SOURCE, TAIEX)).fetchone()[0]
    query = "SELECT EXISTS (SELECT 1 FROM stock_daily_quotes WHERE source = %s AND code = %s)"
    return conn.execute(query, (STOCK_SOURCE, code)).fetchone()[0]


def _stock_item(conn: psycopg.Connection, code: str) -> WatchlistItem | None:
    row = conn.execute(
        "SELECT name, data_date, close, change FROM stock_daily_quotes"
        " WHERE source = %s AND code = %s ORDER BY data_date DESC LIMIT 1",
        (STOCK_SOURCE, code),
    ).fetchone()
    if row is None:
        return None
    name, data_date, close, change = row
    # TPEx's change is against the previous close (the reference price on an
    # ex-rights day), so close − change recovers that base.
    previous = None if close is None or change is None else close - change
    return WatchlistItem(code, name, data_date, close, change, change_percent(change, previous))


def _index_item(conn: psycopg.Connection) -> WatchlistItem | None:
    rows = conn.execute(
        "SELECT data_date, close FROM index_daily_bars"
        " WHERE source = %s AND index_code = %s ORDER BY data_date DESC LIMIT 2",
        (INDEX_SOURCE, TAIEX),
    ).fetchall()
    if not rows:
        return None
    (data_date, close), *earlier = rows
    # TWSE gives TAIEX no change, so it comes from the previous stored day.
    previous = earlier[0][1] if earlier else None
    change = None if previous is None else close - previous
    return WatchlistItem(TAIEX, TAIEX_NAME, data_date, close, change, change_percent(change, previous))
