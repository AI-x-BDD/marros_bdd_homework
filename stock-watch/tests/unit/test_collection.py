from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from stock_watch.collection import collect_daily_quotes, collect_index_bars
from stock_watch.open_api_client import FetchedResponse, FetchError

TAIPEI = ZoneInfo("Asia/Taipei")
START = datetime(2026, 11, 30, 18, 0, tzinfo=TAIPEI)


class FakeSource:
    source_name = "tpex_mainboard_daily_close_quotes"

    def __init__(self, *outcomes):
        self._outcomes = list(outcomes)
        self.calls = 0

    def fetch(self):
        self.calls += 1
        outcome = self._outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


class FakeStore:
    def __init__(self, *, save_error=None, record_error=None):
        self.saved = []
        self.runs = []
        self._save_error = save_error
        self._record_error = record_error

    def save_batch(self, batch, *, source, fetched_at):
        if self._save_error:
            raise self._save_error
        self.saved.append((batch, source, fetched_at))

    def save_index_batch(self, batch, *, source, fetched_at):
        self.saved.append((batch, source, fetched_at))

    def record_run(self, run):
        if self._record_error:
            raise self._record_error
        self.runs.append(run)


class FakeNotifier:
    def __init__(self):
        self.messages = []

    def notify(self, title, message):
        self.messages.append((title, message))


class Clock:
    """Advances one minute every time it is read, so each read is distinguishable."""

    def __init__(self):
        self.reads = 0

    def __call__(self):
        self.reads += 1
        return START + timedelta(minutes=self.reads - 1)


def _collect(source, store=None, notifier=None, sleeps=None):
    store = store or FakeStore()
    notifier = notifier or FakeNotifier()
    sleeps = [] if sleeps is None else sleeps
    run = collect_daily_quotes(source, store, notifier, now=Clock(), sleep=sleeps.append, retry_waits=(10, 30))
    return run, store, notifier


def _ok(rows, last_modified="Mon, 30 Nov 2026 15:30:06 GMT"):
    return FetchedResponse(payload=rows, last_modified=last_modified)


def test_a_successful_run_stores_the_batch_and_records_the_run(tpex_row):
    source = FakeSource(_ok([tpex_row(), tpex_row(SecuritiesCompanyCode="006201")]))

    run, store, notifier = _collect(source)

    (batch, saved_source, fetched_at), = store.saved
    assert [q.code for q in batch.quotes] == ["5483"]
    assert saved_source == "tpex_mainboard_daily_close_quotes"
    assert fetched_at == START + timedelta(minutes=1)  # read right after the fetch
    assert run.succeeded
    assert (run.data_date, run.row_count, run.error) == (date(2026, 11, 30), 1, None)
    assert run.source_last_modified == "Mon, 30 Nov 2026 15:30:06 GMT"
    assert run.started_at == START
    assert store.runs == [run]
    assert notifier.messages == []


def test_transient_errors_are_retried_after_waiting(tpex_row):
    source = FakeSource(
        FetchError("櫃買回應 HTTP 503", transient=True),
        FetchError("櫃買 30 秒內沒有回應", transient=True),
        _ok([tpex_row()]),
    )
    sleeps = []

    run, store, _ = _collect(source, sleeps=sleeps)

    assert run.succeeded
    assert source.calls == 3
    assert sleeps == [10, 30]


def test_gives_up_after_the_last_retry_and_notifies_with_the_reason():
    source = FakeSource(*(FetchError("櫃買回應 HTTP 500", transient=True) for _ in range(3)))

    run, store, notifier = _collect(source)

    assert source.calls == 3
    assert not run.succeeded
    assert run.error == "櫃買回應 HTTP 500"
    assert store.saved == []
    assert store.runs == [run]
    assert notifier.messages == [("stock-watch", "沒收到上櫃行情：櫃買回應 HTTP 500")]


def test_a_permanent_error_is_not_retried():
    source = FakeSource(FetchError("櫃買回應 HTTP 404", transient=False))

    run, _, notifier = _collect(source)

    assert source.calls == 1
    assert run.error == "櫃買回應 HTTP 404"
    assert len(notifier.messages) == 1


def test_an_invalid_response_stores_nothing_and_notifies():
    run, store, notifier = _collect(FakeSource(_ok([])))

    assert run.error == "櫃買回了空的清單"
    assert run.source_last_modified == "Mon, 30 Nov 2026 15:30:06 GMT"
    assert store.saved == []
    assert notifier.messages == [("stock-watch", "沒收到上櫃行情：櫃買回了空的清單")]


def test_a_failed_write_is_reported_as_a_failed_run(tpex_row):
    store = FakeStore(save_error=RuntimeError("connection refused"))

    run, _, notifier = _collect(FakeSource(_ok([tpex_row()])), store=store)

    assert not run.succeeded
    assert run.error == "存不進資料庫：connection refused"
    assert store.runs == [run]
    assert notifier.messages == [("stock-watch", "沒收到上櫃行情：存不進資料庫：connection refused")]


def test_still_notifies_when_the_failure_cannot_be_recorded():
    store = FakeStore(record_error=RuntimeError("database is down"))

    run, _, notifier = _collect(FakeSource(FetchError("櫃買回應 HTTP 404", transient=False)), store=store)

    assert not run.succeeded
    assert notifier.messages == [
        ("stock-watch", "沒收到上櫃行情：櫃買回應 HTTP 404（失敗紀錄也寫不進資料庫：database is down）")
    ]


def test_rejects_a_negative_wait():
    with pytest.raises(ValueError):
        collect_daily_quotes(FakeSource(), FakeStore(), FakeNotifier(), now=Clock(), sleep=print, retry_waits=(-1,))


def test_collects_index_bars_under_their_own_label(twse_index_row):
    source = FakeSource(_ok([twse_index_row(Date="1151126"), twse_index_row()]))
    source.source_name = "indicesReport/MI_5MINS_HIST"
    store = FakeStore()

    run = collect_index_bars(source, store, FakeNotifier(), now=Clock(), sleep=print, retry_waits=())

    (batch, saved_source, _), = store.saved
    assert [b.data_date for b in batch.bars] == [date(2026, 11, 26), date(2026, 11, 27)]
    assert saved_source == "indicesReport/MI_5MINS_HIST"
    assert (run.succeeded, run.data_date, run.row_count) == (True, date(2026, 11, 27), 2)


def test_an_index_failure_names_the_index_in_the_notification():
    notifier = FakeNotifier()

    collect_index_bars(
        FakeSource(FetchError("證交所回應 HTTP 404", transient=False)),
        FakeStore(),
        notifier,
        now=Clock(),
        sleep=print,
        retry_waits=(),
    )

    assert notifier.messages == [("stock-watch", "沒收到加權指數：證交所回應 HTTP 404")]
