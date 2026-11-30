from importlib import resources

import psycopg

_PACKAGE = "stock_watch.migrations"


def _versions() -> list[str]:
    files = resources.files(_PACKAGE).iterdir()
    return sorted(f.name.removesuffix(".up.sql") for f in files if f.name.endswith(".up.sql"))


def _sql(version: str, direction: str) -> str:
    return resources.files(_PACKAGE).joinpath(f"{version}.{direction}.sql").read_text(encoding="utf-8")


def _ensure_ledger(conn: psycopg.Connection) -> None:
    conn.execute(
        "CREATE TABLE IF NOT EXISTS schema_migrations ("
        " version text PRIMARY KEY, applied_at timestamptz NOT NULL DEFAULT now())"
    )


def _applied(conn: psycopg.Connection) -> list[str]:
    return [v for (v,) in conn.execute("SELECT version FROM schema_migrations ORDER BY version").fetchall()]


def migrate_up(conn: psycopg.Connection) -> list[str]:
    """Apply every pending migration, each in its own transaction; return what was applied."""
    _ensure_ledger(conn)
    done = set(_applied(conn))
    applied = []
    for version in _versions():
        if version in done:
            continue
        with conn.transaction():
            conn.execute(_sql(version, "up"))
            conn.execute("INSERT INTO schema_migrations (version) VALUES (%s)", (version,))
        applied.append(version)
    return applied


def migrate_down(conn: psycopg.Connection) -> str | None:
    """Revert the latest applied migration; return its version, or None if none is applied."""
    _ensure_ledger(conn)
    applied = _applied(conn)
    if not applied:
        return None
    version = applied[-1]
    with conn.transaction():
        conn.execute(_sql(version, "down"))
        conn.execute("DELETE FROM schema_migrations WHERE version = %s", (version,))
    return version
