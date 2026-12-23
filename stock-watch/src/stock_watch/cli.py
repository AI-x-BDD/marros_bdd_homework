import argparse
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import psycopg

from stock_watch.collection import (
    DEFAULT_RETRY_WAITS,
    NOTIFICATION_TITLE,
    Notifier,
    collect_daily_quotes,
    collect_index_bars,
)
from stock_watch.invalid_response import InvalidResponseError
from stock_watch.notifier import MacNotifier
from stock_watch.open_api_client import FetchError
from stock_watch.quote_repository import CollectionRun, PostgresQuoteRepository
from stock_watch.sample_data.finmind_history import fetch_history
from stock_watch.sample_data.loader import load_sample
from stock_watch.schedule import install_launch_agent, render_launch_agent
from stock_watch.schema_migrations import migrate_up
from stock_watch.tpex import quote_client
from stock_watch.tpex.quote_client import TpexQuoteClient
from stock_watch.twse import index_client
from stock_watch.twse.index_client import TwseIndexClient

TAIPEI = ZoneInfo("Asia/Taipei")
DEFAULT_DATABASE_URL = "postgresql:///stock_watch"
# Not configurable: load-sample must never write into the real quotes.
SAMPLE_DATABASE_URL = "postgresql:///stock_watch_sample"
_PROJECT_DIRECTORY = Path(__file__).resolve().parents[2]
_LOG_DIRECTORY = Path.home() / "Library" / "Logs" / "stock-watch"
_WEB_DIST = _PROJECT_DIRECTORY / "web" / "dist"
LOCALHOST = "127.0.0.1"


def main(argv: list[str] | None = None, *, notifier: Notifier | None = None) -> int:
    parser = argparse.ArgumentParser(prog="stock_watch")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("collect", help="collect the latest TPEx daily quotes and TAIEX bars once")
    commands.add_parser("migrate", help="apply pending database migrations")
    commands.add_parser("load-sample", help="fill the stock_watch_sample database for development")
    commands.add_parser("schedule-plist", help="print the launchd agent that runs collect")
    commands.add_parser("install-schedule", help="install and load the launchd agent")
    serve = commands.add_parser("serve", help="serve the website on 127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)

    database_url = os.environ.get("STOCK_WATCH_DATABASE_URL", DEFAULT_DATABASE_URL)
    if args.command == "collect":
        return _collect(database_url, notifier or MacNotifier())
    if args.command == "load-sample":
        return _load_sample()
    if args.command == "serve":
        return _serve(database_url, args.port)
    if args.command == "migrate":
        with psycopg.connect(database_url, autocommit=True) as conn:
            applied = migrate_up(conn)
        print("applied: " + (", ".join(applied) if applied else "nothing pending"))
        return 0
    plist = render_launch_agent(
        python=Path(sys.executable),
        working_directory=_PROJECT_DIRECTORY,
        log_directory=_LOG_DIRECTORY,
        database_url=os.environ.get("STOCK_WATCH_DATABASE_URL"),
    )
    if args.command == "schedule-plist":
        sys.stdout.write(plist.decode("utf-8"))
        return 0
    path = install_launch_agent(
        plist,
        agents_directory=Path.home() / "Library" / "LaunchAgents",
        log_directory=_LOG_DIRECTORY,
        uid=os.getuid(),
    )
    print(f"installed {path}")
    return 0


def _collect(database_url: str, notifier: Notifier) -> int:
    now = lambda: datetime.now(TAIPEI)  # noqa: E731
    try:
        with psycopg.connect(database_url, autocommit=True) as conn:
            migrate_up(conn)
    except psycopg.Error as error:
        notifier.notify(NOTIFICATION_TITLE, f"沒收到上櫃行情、加權指數：連不上資料庫：{error}".strip())
        print(f"{now():%Y-%m-%d %H:%M} failed: cannot reach the database: {error}", file=sys.stderr)
        return 1

    repository = PostgresQuoteRepository(database_url)
    options = {"now": now, "sleep": time.sleep, "retry_waits": DEFAULT_RETRY_WAITS}
    # Each source runs regardless of the other, so one exchange being down
    # never costs the other's data.
    quotes = collect_daily_quotes(
        TpexQuoteClient(url=os.environ.get("STOCK_WATCH_TPEX_URL", quote_client.DEFAULT_URL)),
        repository,
        notifier,
        **options,
    )
    _report(quotes, f"{quotes.row_count} quotes for {quotes.data_date}")
    index = collect_index_bars(
        TwseIndexClient(url=os.environ.get("STOCK_WATCH_TWSE_INDEX_URL", index_client.DEFAULT_URL)),
        repository,
        notifier,
        **options,
    )
    _report(index, f"{index.row_count} TAIEX days up to {index.data_date}")
    return 0 if quotes.succeeded and index.succeeded else 1


def _load_sample() -> int:
    try:
        with psycopg.connect(SAMPLE_DATABASE_URL, autocommit=True) as conn:
            migrate_up(conn)
        counts = load_sample(
            PostgresQuoteRepository(SAMPLE_DATABASE_URL), fetch_history, fetched_at=datetime.now(TAIPEI)
        )
    except (psycopg.Error, FetchError, InvalidResponseError) as error:
        print(f"failed: {error}", file=sys.stderr)
        return 1
    for code, count in counts.items():
        print(f"{code} {count}")
    return 0


def _report(run: CollectionRun, stored: str) -> None:
    if run.succeeded:
        print(f"{run.finished_at:%Y-%m-%d %H:%M} stored {stored}")
    else:
        print(f"{run.finished_at:%Y-%m-%d %H:%M} failed: {run.error}", file=sys.stderr)


def _serve(database_url: str, port: int) -> int:
    # Imported here so the scheduled collect never depends on the web stack.
    import uvicorn

    from stock_watch.charts.bar_queries import PostgresBarQueries
    from stock_watch.watchlist.postgres_watchlist import PostgresWatchlist
    from stock_watch.web.app import create_app

    with psycopg.connect(database_url, autocommit=True) as conn:
        migrate_up(conn)
    static = _WEB_DIST if _WEB_DIST.is_dir() else None
    if static is None:
        print(f"no built frontend at {_WEB_DIST}; serving the API only", file=sys.stderr)
    # Local only until deployment is decided (OUT-019).
    app = create_app(
        PostgresBarQueries(database_url), watchlist=PostgresWatchlist(database_url), static_directory=static
    )
    uvicorn.run(app, host=LOCALHOST, port=port)
    return 0
