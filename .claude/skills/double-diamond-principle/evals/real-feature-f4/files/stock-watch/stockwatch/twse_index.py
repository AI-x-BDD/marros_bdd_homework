"""F2: collect the TAIEX daily OHLC (加權指數開高低收) from TWSE OpenAPI."""
import json
import urllib.request

from .tpex import roc_to_iso

SOURCE = "indicesReport/MI_5MINS_HIST"
URL = "https://openapi.twse.com.tw/v1/indicesReport/MI_5MINS_HIST"


def _num(text: str) -> float:
    return float(text.replace(",", ""))


def parse(rows: list[dict], fetched_at: str) -> list[dict]:
    """One row per trading day of the current month."""
    return [
        {
            "market": "index", "code": "TAIEX", "data_date": roc_to_iso(r["Date"]),
            "open": _num(r["OpeningIndex"]), "high": _num(r["HighestIndex"]),
            "low": _num(r["LowestIndex"]), "close": _num(r["ClosingIndex"]),
            "volume": None, "source": SOURCE, "fetched_at": fetched_at,
        }
        for r in rows
    ]


def fetch_rows(url: str = URL) -> list[dict]:
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.load(resp)
