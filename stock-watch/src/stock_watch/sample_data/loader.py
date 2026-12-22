from collections.abc import Callable
from datetime import date, datetime

from stock_watch.charts.bar_queries import INDEX_SOURCE, STOCK_SOURCE
from stock_watch.quote_repository import PostgresQuoteRepository
from stock_watch.sample_data.history_day import HistoryDay
from stock_watch.sample_data.made_up_stocks import flat_price, newly_listed, suspended
from stock_watch.tpex.daily_quote import DailyQuote, QuoteBatch
from stock_watch.twse.index_bar import IndexBar, IndexBatch
from stock_watch.twse.index_parser import TAIEX

FetchHistory = Callable[[str, date, date], list[HistoryDay]]

# Fixed, so every load gives the same data.
LAST_DAY = date(2026, 12, 18)
_EARLIEST = date(1990, 1, 1)
# 1259's 2011 prices mix in opens outside the day's range, so it starts after them.
REAL_STOCKS = (
    ("2330", "台積電", _EARLIEST),
    ("0050", "元大台灣50", _EARLIEST),
    ("1259", "安心", date(2012, 1, 1)),
)
MADE_UP_STOCKS = (
    ("0001", "測試剛上市", newly_listed),
    ("0002", "測試平盤", flat_price),
    ("0003", "測試停牌", suspended),
)


def load_sample(
    repository: PostgresQuoteRepository, fetch: FetchHistory, *, fetched_at: datetime
) -> dict[str, int]:
    """Store real history plus a few made-up stocks; returns how many days each code got.

    Everything is fetched before anything is stored, so a failed download leaves no partial set.
    """
    index = fetch(TAIEX, _EARLIEST, LAST_DAY)
    trading_days = [day.data_date for day in index]
    stocks = [(code, name, fetch(code, start, LAST_DAY)) for code, name, start in REAL_STOCKS]
    stocks += [(code, name, make(trading_days)) for code, name, make in MADE_UP_STOCKS]

    repository.save_index_batch(
        IndexBatch(tuple(_index_bar(day) for day in index)), source=INDEX_SOURCE, fetched_at=fetched_at
    )
    for code, name, days in stocks:
        # The site only reads STOCK_SOURCE, so sample stocks are filed under it.
        batch = QuoteBatch(LAST_DAY, tuple(_quote(code, name, day) for day in days))
        repository.save_batch(batch, source=STOCK_SOURCE, fetched_at=fetched_at)
    return {TAIEX: len(index), **{code: len(days) for code, _, days in stocks}}


def _index_bar(day: HistoryDay) -> IndexBar:
    return IndexBar(TAIEX, day.data_date, day.open, day.high, day.low, day.close, raw=day.raw)


def _quote(code: str, name: str, day: HistoryDay) -> DailyQuote:
    return DailyQuote(
        code=code,
        name=name,
        data_date=day.data_date,
        open=day.open,
        high=day.high,
        low=day.low,
        close=day.close,
        change=day.change,
        average=None,
        trading_shares=day.trading_shares,
        transaction_amount=day.transaction_amount,
        transaction_count=day.transaction_count,
        latest_bid_price=None,
        latest_ask_price=None,
        issued_shares=0,  # The history has no share count and the site does not show it.
        next_reference_price=None,
        next_limit_up=None,
        next_limit_down=None,
        raw=day.raw,
    )
