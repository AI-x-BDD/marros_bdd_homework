from collections.abc import Callable, Sequence
from datetime import datetime
from typing import Protocol

from stock_watch.quote_repository import CollectionRun
from stock_watch.tpex.daily_quote import QuoteBatch
from stock_watch.tpex.quote_client import FetchedResponse, FetchError
from stock_watch.tpex.quote_parser import InvalidQuotesError, parse_daily_quotes

NOTIFICATION_TITLE = "stock-watch"
# A second scheduled run follows anyway, so retries inside one run stay short.
DEFAULT_RETRY_WAITS = (10.0, 30.0)


class QuoteSource(Protocol):
    source_name: str

    def fetch(self) -> FetchedResponse: ...


class QuoteStore(Protocol):
    def save_batch(self, batch: QuoteBatch, *, source: str, fetched_at: datetime) -> None: ...

    def record_run(self, run: CollectionRun) -> None: ...


class Notifier(Protocol):
    def notify(self, title: str, message: str) -> None: ...


def collect_daily_quotes(
    source: QuoteSource,
    store: QuoteStore,
    notifier: Notifier,
    *,
    now: Callable[[], datetime],
    sleep: Callable[[float], None],
    retry_waits: Sequence[float] = DEFAULT_RETRY_WAITS,
) -> CollectionRun:
    """Fetch, parse and store one response; on any failure record it and tell the user."""
    if any(wait < 0 for wait in retry_waits):
        raise ValueError(f"retry waits must not be negative: {retry_waits}")
    started_at = now()
    last_modified = None

    def fail(reason: str) -> CollectionRun:
        run = CollectionRun(
            source=source.source_name,
            started_at=started_at,
            finished_at=now(),
            succeeded=False,
            data_date=None,
            row_count=None,
            source_last_modified=last_modified,
            error=reason,
        )
        message = f"沒收到上櫃行情：{reason}"
        try:
            store.record_run(run)
        except Exception as error:  # the user must hear about the failure even if the database is down
            message += f"（失敗紀錄也寫不進資料庫：{error}）"
        notifier.notify(NOTIFICATION_TITLE, message)
        return run

    try:
        fetched = _fetch_with_retries(source, sleep, retry_waits)
        fetched_at = now()
        last_modified = fetched.last_modified
        batch = parse_daily_quotes(fetched.payload)
    except (FetchError, InvalidQuotesError) as error:
        return fail(str(error))

    try:
        store.save_batch(batch, source=source.source_name, fetched_at=fetched_at)
    except Exception as error:  # any storage failure is a failed run, not a crash
        return fail(f"存不進資料庫：{error}")

    run = CollectionRun(
        source=source.source_name,
        started_at=started_at,
        finished_at=now(),
        succeeded=True,
        data_date=batch.data_date,
        row_count=len(batch.quotes),
        source_last_modified=last_modified,
        error=None,
    )
    store.record_run(run)
    return run


def _fetch_with_retries(
    source: QuoteSource, sleep: Callable[[float], None], retry_waits: Sequence[float]
) -> FetchedResponse:
    for wait in retry_waits:
        try:
            return source.fetch()
        except FetchError as error:
            if not error.transient:
                raise
        sleep(wait)
    return source.fetch()
