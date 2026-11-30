"""SQLite storage shared by the collectors (F1, F2) and the web API (F3)."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS daily_bar (
    market     TEXT NOT NULL,  -- 'tpex' (上櫃) or 'index'
    code       TEXT NOT NULL,  -- stock code, or 'TAIEX' (加權指數)
    data_date  TEXT NOT NULL,  -- ISO date, e.g. 2026-11-27
    open       REAL,
    high       REAL,
    low        REAL,
    close      REAL,
    volume     INTEGER,        -- shares (股) as the exchange reports them; NULL for the index
    source     TEXT NOT NULL,
    fetched_at TEXT NOT NULL,
    PRIMARY KEY (market, code, data_date)
)
"""

COLUMNS = ("market", "code", "data_date", "open", "high", "low", "close", "volume", "source", "fetched_at")


def connect(path: str = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.execute(SCHEMA)
    return conn


def save_bars(conn: sqlite3.Connection, bars: list[dict]) -> int:
    """Insert bars; a (market, code, data_date) already stored is kept as first saved."""
    before = conn.total_changes
    conn.executemany(
        f"INSERT OR IGNORE INTO daily_bar ({','.join(COLUMNS)}) VALUES ({','.join('?' * len(COLUMNS))})",
        [tuple(b[c] for c in COLUMNS) for b in bars],
    )
    conn.commit()
    return conn.total_changes - before
