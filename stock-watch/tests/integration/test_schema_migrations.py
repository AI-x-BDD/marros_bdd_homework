import psycopg

from stock_watch.schema_migrations import migrate_down, migrate_up

ALL = ["0001_create_quote_tables", "0002_create_index_daily_bars", "0003_create_watchlist_items"]


def _tables(conn) -> set[str]:
    rows = conn.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'public'").fetchall()
    return {name for (name,) in rows}


def test_migrating_up_creates_the_tables_once(empty_database):
    with psycopg.connect(empty_database, autocommit=True) as conn:
        assert migrate_up(conn) == ALL
        assert migrate_up(conn) == []
        assert {
            "stock_daily_quotes",
            "index_daily_bars",
            "collection_runs",
            "watchlist_items",
            "schema_migrations",
        } <= _tables(conn)


def test_migrating_down_reverts_the_latest_migration_and_up_reapplies_it(empty_database):
    with psycopg.connect(empty_database, autocommit=True) as conn:
        migrate_up(conn)

        assert migrate_down(conn) == "0003_create_watchlist_items"
        assert "watchlist_items" not in _tables(conn)
        assert migrate_down(conn) == "0002_create_index_daily_bars"
        assert "index_daily_bars" not in _tables(conn)
        assert migrate_down(conn) == "0001_create_quote_tables"
        assert _tables(conn) == {"schema_migrations"}
        assert migrate_down(conn) is None

        assert migrate_up(conn) == ALL
