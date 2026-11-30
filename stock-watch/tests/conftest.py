import os

import psycopg
import pytest

from stock_watch.quote_repository import PostgresQuoteRepository
from stock_watch.schema_migrations import migrate_up

# A row as TPEx returned it for 5483 on 2026-11-30; tests override fields.
_BASE_ROW = {
    "Date": "1151130",
    "SecuritiesCompanyCode": "5483",
    "CompanyName": "中美晶",
    "Close": "149.00",
    "Change": "+7.50",
    "Open": "145.50",
    "High": "151.00",
    "Low": "143.50",
    "Average": "148.04",
    "TradingShares": "8976718",
    "TransactionAmount": "1328896176",
    "TransactionNumber": "8392",
    "LatestBidPrice": "149.00",
    "LatesAskPrice": "150.00",
    "Capitals": "641221651",
    "NextReferencePrice": "149.00",
    "NextLimitUp": "163.50",
    "NextLimitDown": "134.50",
}


@pytest.fixture
def tpex_row():
    """Build a TPEx daily-quote row; keyword arguments replace fields."""

    def build(**fields: str) -> dict[str, str]:
        return {**_BASE_ROW, **fields}

    return build


TEST_DATABASE_URL = os.environ.get("STOCK_WATCH_TEST_DATABASE_URL", "postgresql:///stock_watch_test")


@pytest.fixture
def empty_database() -> str:
    """A test database with an empty public schema; returns its connection string."""
    try:
        conn = psycopg.connect(TEST_DATABASE_URL, autocommit=True)
    except psycopg.OperationalError as error:
        pytest.fail(
            f"cannot reach the test database {TEST_DATABASE_URL}: {error}\n"
            "Start PostgreSQL (brew services start postgresql@17) and run: createdb stock_watch_test"
        )
    with conn:
        conn.execute("DROP SCHEMA public CASCADE")
        conn.execute("CREATE SCHEMA public")
    return TEST_DATABASE_URL


@pytest.fixture
def repository(empty_database):
    with psycopg.connect(empty_database, autocommit=True) as conn:
        migrate_up(conn)
    return PostgresQuoteRepository(empty_database)


@pytest.fixture
def twse_index_row():
    """Build a TWSE MI_5MINS_HIST row (TAIEX on 2026-11-27); keyword arguments replace fields."""

    def build(**fields: str) -> dict[str, str]:
        base = {
            "Date": "1151127",
            "OpeningIndex": "39168.57",
            "HighestIndex": "39495.41",
            "LowestIndex": "38890.53",
            "ClosingIndex": "39308.08",
        }
        return {**base, **fields}

    return build
