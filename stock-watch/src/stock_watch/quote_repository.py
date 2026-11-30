from dataclasses import dataclass
from datetime import date, datetime

import psycopg
from psycopg.types.json import Jsonb

from stock_watch.tpex.daily_quote import DailyQuote, QuoteBatch
from stock_watch.twse.index_bar import IndexBar, IndexBatch

_QUOTE_COLUMNS = (
    "code",
    "name",
    "data_date",
    "open",
    "high",
    "low",
    "close",
    "change",
    "average",
    "trading_shares",
    "transaction_amount",
    "transaction_count",
    "latest_bid_price",
    "latest_ask_price",
    "issued_shares",
    "next_reference_price",
    "next_limit_up",
    "next_limit_down",
    "raw",
)

_UPDATABLE = [c for c in _QUOTE_COLUMNS if c not in ("code", "data_date")] + ["fetched_at"]

# Same (source, code, day) collected again: only a changed raw row counts as a
# correction, so an unchanged row keeps the time it was first fetched.
_UPSERT = (
    f"INSERT INTO stock_daily_quotes (source, {', '.join(_QUOTE_COLUMNS)}, fetched_at)"
    f" VALUES (%s, {', '.join(['%s'] * len(_QUOTE_COLUMNS))}, %s)"
    " ON CONFLICT (source, code, data_date) DO UPDATE SET "
    + ", ".join(f"{c} = EXCLUDED.{c}" for c in _UPDATABLE)
    + " WHERE stock_daily_quotes.raw IS DISTINCT FROM EXCLUDED.raw"
)

_BAR_COLUMNS = ("index_code", "data_date", "open", "high", "low", "close", "raw")

_UPSERT_BAR = (
    f"INSERT INTO index_daily_bars (source, {', '.join(_BAR_COLUMNS)}, fetched_at)"
    f" VALUES (%s, {', '.join(['%s'] * len(_BAR_COLUMNS))}, %s)"
    " ON CONFLICT (source, index_code, data_date) DO UPDATE SET "
    + ", ".join(f"{c} = EXCLUDED.{c}" for c in ("open", "high", "low", "close", "raw", "fetched_at"))
    + " WHERE index_daily_bars.raw IS DISTINCT FROM EXCLUDED.raw"
)

_RUN_COLUMNS = (
    "source",
    "started_at",
    "finished_at",
    "succeeded",
    "data_date",
    "row_count",
    "source_last_modified",
    "error",
)


@dataclass(frozen=True)
class StoredQuote:
    source: str
    quote: DailyQuote
    fetched_at: datetime


@dataclass(frozen=True)
class StoredIndexBar:
    source: str
    bar: IndexBar
    fetched_at: datetime


@dataclass(frozen=True)
class CollectionRun:
    """One attempt to collect a source: what came back, or why it failed."""

    source: str
    started_at: datetime
    finished_at: datetime
    succeeded: bool
    data_date: date | None
    row_count: int | None
    source_last_modified: str | None
    error: str | None


class PostgresQuoteRepository:
    """Stores daily quotes, index bars and collection runs in PostgreSQL."""

    def __init__(self, conninfo: str):
        self._conninfo = conninfo

    def save_batch(self, batch: QuoteBatch, *, source: str, fetched_at: datetime) -> None:
        """Upsert the whole batch in one transaction, so a day is never half stored."""
        params = [
            (source, *(_column_value(q, c) for c in _QUOTE_COLUMNS), fetched_at) for q in batch.quotes
        ]
        with psycopg.connect(self._conninfo) as conn, conn.transaction():
            conn.cursor().executemany(_UPSERT, params)

    def find_quote(self, source: str, code: str, data_date: date) -> StoredQuote | None:
        with psycopg.connect(self._conninfo) as conn:
            row = conn.execute(
                f"SELECT {', '.join(_QUOTE_COLUMNS)}, fetched_at FROM stock_daily_quotes"
                " WHERE source = %s AND code = %s AND data_date = %s",
                (source, code, data_date),
            ).fetchone()
        if row is None:
            return None
        values = dict(zip(_QUOTE_COLUMNS, row[:-1], strict=True))
        return StoredQuote(source=source, quote=DailyQuote(**values), fetched_at=row[-1])

    def count_quotes(self, source: str, data_date: date) -> int:
        with psycopg.connect(self._conninfo) as conn:
            (count,) = conn.execute(
                "SELECT count(*) FROM stock_daily_quotes WHERE source = %s AND data_date = %s",
                (source, data_date),
            ).fetchone()
        return count

    def save_index_batch(self, batch: IndexBatch, *, source: str, fetched_at: datetime) -> None:
        """Upsert every day of the batch in one transaction; unchanged days keep their first fetch time."""
        params = [(source, *(_column_value(b, c) for c in _BAR_COLUMNS), fetched_at) for b in batch.bars]
        with psycopg.connect(self._conninfo) as conn, conn.transaction():
            conn.cursor().executemany(_UPSERT_BAR, params)

    def find_index_bar(self, source: str, index_code: str, data_date: date) -> StoredIndexBar | None:
        with psycopg.connect(self._conninfo) as conn:
            row = conn.execute(
                f"SELECT {', '.join(_BAR_COLUMNS)}, fetched_at FROM index_daily_bars"
                " WHERE source = %s AND index_code = %s AND data_date = %s",
                (source, index_code, data_date),
            ).fetchone()
        if row is None:
            return None
        values = dict(zip(_BAR_COLUMNS, row[:-1], strict=True))
        return StoredIndexBar(source=source, bar=IndexBar(**values), fetched_at=row[-1])

    def count_index_bars(self, source: str, index_code: str) -> int:
        with psycopg.connect(self._conninfo) as conn:
            (count,) = conn.execute(
                "SELECT count(*) FROM index_daily_bars WHERE source = %s AND index_code = %s",
                (source, index_code),
            ).fetchone()
        return count

    def record_run(self, run: CollectionRun) -> None:
        with psycopg.connect(self._conninfo) as conn:
            conn.execute(
                f"INSERT INTO collection_runs ({', '.join(_RUN_COLUMNS)})"
                f" VALUES ({', '.join(['%s'] * len(_RUN_COLUMNS))})",
                tuple(getattr(run, c) for c in _RUN_COLUMNS),
            )

    def list_runs(self) -> list[CollectionRun]:
        with psycopg.connect(self._conninfo) as conn:
            rows = conn.execute(f"SELECT {', '.join(_RUN_COLUMNS)} FROM collection_runs ORDER BY id").fetchall()
        return [CollectionRun(*row) for row in rows]


def _column_value(record: DailyQuote | IndexBar, column: str):
    value = getattr(record, column)
    return Jsonb(value) if column == "raw" else value
