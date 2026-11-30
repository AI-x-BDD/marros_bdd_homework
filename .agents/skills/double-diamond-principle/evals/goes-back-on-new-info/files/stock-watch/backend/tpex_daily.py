"""Collect TPEx mainboard daily close quotes (上櫃股票盤後行情)."""
import json
import sqlite3
import urllib.request
from datetime import datetime, timezone

SOURCE = "tpex_mainboard_daily_close_quotes"
URL = "https://www.tpex.org.tw/openapi/v1/tpex_mainboard_daily_close_quotes"

SCHEMA = """
CREATE TABLE IF NOT EXISTS daily_quote (
    data_date  TEXT NOT NULL,
    code       TEXT NOT NULL,
    name       TEXT NOT NULL,
    open       TEXT,
    high       TEXT,
    low        TEXT,
    close      TEXT,
    volume     TEXT,
    source     TEXT NOT NULL,
    fetched_at TEXT NOT NULL,
    PRIMARY KEY (data_date, code)
)
"""


def fetch_rows(url: str = URL) -> list[dict]:
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.load(resp)


def common_stocks(rows: list[dict]) -> list[dict]:
    """Keep 4-digit common stocks only; ETFs start with 00 and warrants have 6 digits."""
    return [
        r for r in rows
        if len(r["SecuritiesCompanyCode"]) == 4
        and r["SecuritiesCompanyCode"].isdigit()
        and not r["SecuritiesCompanyCode"].startswith("00")
    ]


def roc_to_iso(roc_date: str) -> str:
    """ROC calendar (民國年) 1151127 -> 2026-11-27."""
    year = int(roc_date[:-4]) + 1911
    return f"{year}-{roc_date[-4:-2]}-{roc_date[-2:]}"


def save(conn: sqlite3.Connection, rows: list[dict], fetched_at: str) -> int:
    conn.execute(SCHEMA)
    before = conn.total_changes
    conn.executemany(
        "INSERT OR IGNORE INTO daily_quote VALUES (?,?,?,?,?,?,?,?,?,?)",
        [
            (
                roc_to_iso(r["Date"]), r["SecuritiesCompanyCode"], r["CompanyName"],
                r["Open"], r["High"], r["Low"], r["Close"], r["TradingShares"],
                SOURCE, fetched_at,
            )
            for r in rows
        ],
    )
    conn.commit()
    return conn.total_changes - before


def main(db_path: str = "stock-watch.db") -> None:
    rows = common_stocks(fetch_rows())
    fetched_at = datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(db_path) as conn:
        print(f"saved {save(conn, rows, fetched_at)} rows")


if __name__ == "__main__":
    main()
