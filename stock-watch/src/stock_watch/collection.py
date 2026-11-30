from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Generic, Protocol, TypeVar

from stock_watch.invalid_response import InvalidResponseError
from stock_watch.open_api_client import FetchedResponse, FetchError
from stock_watch.quote_repository import CollectionRun
from stock_watch.tpex.daily_quote import QuoteBatch
from stock_watch.tpex.quote_parser import parse_daily_quotes
from stock_watch.twse.index_bar import IndexBatch
from stock_watch.twse.index_parser import parse_index_bars

NOTIFICATION_TITLE = "stock-watch"
# A second scheduled run follows anyway, so retries inside one run stay short.
DEFAULT_RETRY_WAITS = (10.0, 30.0)


class QuoteSource(Protocol):
    source_name: str

    def fetch(self) -> FetchedResponse: ...


class Batch(Protocol):
    @property
    def data_date(self) -> date: ...

    @property
    def row_count(self) -> int: ...


class RunRecorder(Protocol):
    def record_run(self, run: CollectionRun) -> None: ...


class QuoteStore(RunRecorder, Protocol):
    def save_batch(self, batch: QuoteBatch, *, source: str, fetched_at: datetime) -> None: ...


class IndexStore(RunRecorder, Protocol):
    def save_index_batch(self, batch: IndexBatch, *, source: str, fetched_at: datetime) -> None: ...


class Notifier(Protocol):
    def notify(self, title: str, message: str) -> None: ...


B = TypeVar("B", bound=Batch)


@dataclass(frozen=True)
class CollectionJob(Generic[B]):
    """What to collect: ``label`` names it in notifications, e.g. 上櫃行情."""

    label: str
    source: QuoteSource
    parse: Callable[[Any], B]
    save: Callable[[B, str, datetime], None]


def run_collection(
    job: CollectionJob,
    recorder: RunRecorder,
    notifier: Notifier,
    *,
    now: Callable[[], datetime],
    sleep: Callable[[float], None],
    retry_waits: Sequence[float] = DEFAULT_RETRY_WAITS,
) -> CollectionRun:
    """Fetch, parse and save one response; on any failure record it and tell the user."""
    if any(wait < 0 for wait in retry_waits):
        raise ValueError(f"retry waits must not be negative: {retry_waits}")
    source = job.source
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
        message = f"沒收到{job.label}：{reason}"
        try:
            recorder.record_run(run)
        except Exception as error:  # the user must hear about the failure even if the database is down
            message += f"（失敗紀錄也寫不進資料庫：{error}）"
        notifier.notify(NOTIFICATION_TITLE, message)
        return run

    try:
        fetched = _fetch_with_retries(source, sleep, retry_waits)
        fetched_at = now()
        last_modified = fetched.last_modified
        batch = job.parse(fetched.payload)
    except (FetchError, InvalidResponseError) as error:
        return fail(str(error))

    try:
        job.save(batch, source.source_name, fetched_at)
    except Exception as error:  # any storage failure is a failed run, not a crash
        return fail(f"存不進資料庫：{error}")

    run = CollectionRun(
        source=source.source_name,
        started_at=started_at,
        finished_at=now(),
        succeeded=True,
        data_date=batch.data_date,
        row_count=batch.row_count,
        source_last_modified=last_modified,
        error=None,
    )
    recorder.record_run(run)
    return run


def collect_daily_quotes(
    source: QuoteSource,
    store: QuoteStore,
    notifier: Notifier,
    *,
    now: Callable[[], datetime],
    sleep: Callable[[float], None],
    retry_waits: Sequence[float] = DEFAULT_RETRY_WAITS,
) -> CollectionRun:
    """Collect the latest TPEx daily quotes (F1)."""
    job = CollectionJob(
        label="上櫃行情",
        source=source,
        parse=parse_daily_quotes,
        save=lambda batch, name, fetched_at: store.save_batch(batch, source=name, fetched_at=fetched_at),
    )
    return run_collection(job, store, notifier, now=now, sleep=sleep, retry_waits=retry_waits)


def collect_index_bars(
    source: QuoteSource,
    store: IndexStore,
    notifier: Notifier,
    *,
    now: Callable[[], datetime],
    sleep: Callable[[float], None],
    retry_waits: Sequence[float] = DEFAULT_RETRY_WAITS,
) -> CollectionRun:
    """Collect this month's TAIEX bars from TWSE (F2)."""
    job = CollectionJob(
        label="加權指數",
        source=source,
        parse=parse_index_bars,
        save=lambda batch, name, fetched_at: store.save_index_batch(batch, source=name, fetched_at=fetched_at),
    )
    return run_collection(job, store, notifier, now=now, sleep=sleep, retry_waits=retry_waits)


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
