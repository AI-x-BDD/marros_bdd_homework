"""Shared test helpers."""
import importlib.util
from pathlib import Path

from stockwatch import store

_LOADER = Path(__file__).resolve().parent.parent / "scripts" / "load_testdata.py"


def db_with_testdata():
    """An in-memory database holding testdata/daily_bars.csv."""
    spec = importlib.util.spec_from_file_location("load_testdata", _LOADER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    conn = store.connect()
    module.load(conn)
    return conn
