import psycopg

from stock_watch.charts.daily_chart import DailyBar, DailyChart, Instrument
from stock_watch.charts.lots import shares_to_lots
from stock_watch.twse.index_parser import TAIEX

# Only exchange data so far; a broker source will sit next to these later.
STOCK_SOURCE = "tpex_mainboard_daily_close_quotes"
INDEX_SOURCE = "indicesReport/MI_5MINS_HIST"
TAIEX_NAME = "加權指數"


class PostgresBarQueries:
    """Reads what the collectors stored, shaped for the chart page."""

    def __init__(self, conninfo: str):
        self._conninfo = conninfo

    def list_instruments(self) -> list[Instrument]:
        """TAIEX first (once collected), then stocks by code under their latest name."""
        with psycopg.connect(self._conninfo) as conn:
            has_taiex = conn.execute(
                "SELECT EXISTS (SELECT 1 FROM index_daily_bars WHERE source = %s AND index_code = %s)",
                (INDEX_SOURCE, TAIEX),
            ).fetchone()[0]
            stocks = conn.execute(
                "SELECT DISTINCT ON (code) code, name FROM stock_daily_quotes"
                " WHERE source = %s ORDER BY code, data_date DESC",
                (STOCK_SOURCE,),
            ).fetchall()
        taiex = [Instrument(TAIEX, TAIEX_NAME)] if has_taiex else []
        return taiex + [Instrument(code, name) for code, name in stocks]

    def find_daily_chart(self, code: str) -> DailyChart | None:
        """Every stored day of one instrument, oldest first; None if nothing is stored."""
        if code == TAIEX:
            return self._index_chart()
        with psycopg.connect(self._conninfo) as conn:
            rows = conn.execute(
                "SELECT data_date, open, high, low, close, trading_shares, name FROM stock_daily_quotes"
                " WHERE source = %s AND code = %s ORDER BY data_date",
                (STOCK_SOURCE, code),
            ).fetchall()
        if not rows:
            return None
        bars = tuple(DailyBar(d, o, h, low, c, shares_to_lots(shares)) for d, o, h, low, c, shares, _ in rows)
        return DailyChart(Instrument(code, rows[-1][-1]), bars)

    def _index_chart(self) -> DailyChart | None:
        with psycopg.connect(self._conninfo) as conn:
            rows = conn.execute(
                "SELECT data_date, open, high, low, close FROM index_daily_bars"
                " WHERE source = %s AND index_code = %s ORDER BY data_date",
                (INDEX_SOURCE, TAIEX),
            ).fetchall()
        if not rows:
            return None
        return DailyChart(Instrument(TAIEX, TAIEX_NAME), tuple(DailyBar(*row, None) for row in rows))
