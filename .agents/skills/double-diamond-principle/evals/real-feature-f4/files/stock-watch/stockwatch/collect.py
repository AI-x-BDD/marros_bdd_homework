"""Scheduled entry point for F1 and F2: run after the close, safe to run more than once a day."""
import argparse
from datetime import datetime, timezone

from . import store, tpex, twse_index


def run(conn, fetch_tpex=tpex.fetch_rows, fetch_index=twse_index.fetch_rows, now=None) -> dict:
    fetched_at = (now or datetime.now(timezone.utc)).isoformat()
    return {
        "tpex": store.save_bars(conn, tpex.parse(fetch_tpex(), fetched_at)),
        "index": store.save_bars(conn, twse_index.parse(fetch_index(), fetched_at)),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="stock-watch.db")
    args = parser.parse_args()
    print(run(store.connect(args.db)))


if __name__ == "__main__":
    main()
