"""Load testdata/daily_bars.csv into a local database, for trying the pages without network."""
import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from stockwatch import store  # noqa: E402

CSV = Path(__file__).resolve().parent.parent / "testdata" / "daily_bars.csv"


def load(conn, path: Path = CSV) -> int:
    with open(path, newline="") as f:
        bars = [
            {**r, **{k: float(r[k]) for k in ("open", "high", "low", "close")},
             "volume": int(r["volume"]) if r["volume"] else None,
             "source": "testdata", "fetched_at": "testdata"}
            for r in csv.DictReader(f)
        ]
    return store.save_bars(conn, bars)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="dev.db")
    print(f"loaded {load(store.connect(parser.parse_args().db))} bars")
