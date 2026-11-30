"""F1: collect TPEx mainboard daily close quotes (上櫃股票盤後行情)."""
import json
import urllib.request

SOURCE = "tpex_mainboard_daily_close_quotes"
URL = "https://www.tpex.org.tw/openapi/v1/tpex_mainboard_daily_close_quotes"


def roc_to_iso(roc_date: str) -> str:
    """ROC calendar (民國年) 1151127 -> 2026-11-27."""
    year = int(roc_date[:-4]) + 1911
    return f"{year}-{roc_date[-4:-2]}-{roc_date[-2:]}"


def is_common_stock(code: str) -> bool:
    """4-digit common stocks only; ETFs start with 00, warrants have 6 digits."""
    return len(code) == 4 and code.isdigit() and not code.startswith("00")


def _price(text: str):
    text = text.strip().replace(",", "")
    try:
        return float(text)
    except ValueError:
        return None  # no trade that day: the exchange sends a placeholder such as "----"


def parse(rows: list[dict], fetched_at: str) -> list[dict]:
    bars = []
    for r in rows:
        code = r["SecuritiesCompanyCode"].strip()
        if not is_common_stock(code):
            continue
        bars.append({
            "market": "tpex", "code": code, "data_date": roc_to_iso(r["Date"]),
            "open": _price(r["Open"]), "high": _price(r["High"]),
            "low": _price(r["Low"]), "close": _price(r["Close"]),
            "volume": int(r["TradingShares"].replace(",", "")),
            "source": SOURCE, "fetched_at": fetched_at,
        })
    return bars


def fetch_rows(url: str = URL) -> list[dict]:
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.load(resp)
