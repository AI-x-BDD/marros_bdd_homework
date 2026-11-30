#!/usr/bin/env bash
# Builds a small stock-watch repo with a Conventional Commits history in the
# current directory. The test runs commit on top of it.
set -eu

git init -q -b main
git config user.name "Student"
git config user.email "student@example.com"
git config commit.gpgsign false

day=1
commit() {
  local when
  when=$(printf '2026-11-%02dT20:00:00+08:00' "$day")
  GIT_AUTHOR_DATE="$when" GIT_COMMITTER_DATE="$when" git commit -q -F -
  day=$((day + 1))
}

# --- 1. repo rules -----------------------------------------------------------
cat > CLAUDE.md <<'EOF'
# CLAUDE.md

這個 repo 放水球「AI x BDD」課程的道館作業：三個 skill，和小型專案 `stock-watch`。

## 語言

- 與學員互動、文件內容一律使用繁體中文。
- 程式碼、識別字、指令、技術術語維持原文，不翻譯。

## 學員的工作規則

- **Commit 格式照 Conventional Commits 1.0.0**：`<type>(<scope>): <description>`（使用者）。這是學員全域規則 `<type> [<scope>]:` 的例外，只在這個 repo，因為作業練的就是這套規範。
- **小型專案**：`stock-watch`，台股盤後看盤網站。第一階段的需求在 `stock-watch/docs/第一階段需求.md`。

## 測試

在 `stock-watch/` 底下跑 `python3 -m unittest`。
EOF
printf '__pycache__/\ndata/\n' > .gitignore
cat > README.md <<'EOF'
# AI x BDD 道館作業

- `stock-watch/`：台股盤後看盤網站。
EOF
git add -A
commit <<'EOF'
docs: record where the homework's notes, skills and project live

Each session starts from CLAUDE.md, so the repo's rules and the place
of the small project are written there once.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
EOF

# --- 2. requirements ---------------------------------------------------------
mkdir -p stock-watch/docs
cat > stock-watch/docs/第一階段需求.md <<'EOF'
# 第一階段需求

只看盤後；這一階段只串上櫃股票和加權指數。

| # | 功能 | 先要有 |
|---|---|---|
| F1 | 每天收上櫃股票的盤後行情（只收 4 碼的普通股） | — |
| F2 | 每天收加權指數的開高低收 | — |
| F3 | 日 K 線：上櫃個股和加權指數都能看 | F1、F2 |
| F4 | 均線與乖離率：MA5／10／20、BIAS5／10 | F3 |
| F5 | KD(9,3,3) | F3 |
| F6 | MACD(12,26,9) | F3 |
| F7 | 自選清單 | F1、F2 |
| F8 | 上櫃個股的三大法人買賣超 | F1、F3 |

- 量存交易所給的原始單位（股），畫面顯示張，四捨五入到整數張。
- 資料不夠算的指標顯示「–」。
EOF
git add -A
commit <<'EOF'
docs(stock-watch): define what the first stage builds

The features are built one per session, so the order and what each
one needs first are fixed before any code is written.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
EOF

# --- 3. F1: collect quotes ---------------------------------------------------
mkdir -p stock-watch/stock_watch stock-watch/tests
: > stock-watch/stock_watch/__init__.py
: > stock-watch/tests/__init__.py
cat > stock-watch/README.md <<'EOF'
# stock-watch

台股盤後看盤網站。第一階段只有上櫃股票和加權指數。

## 設定

| 環境變數 | 用途 | 預設 |
|---|---|---|
| `STOCK_WATCH_DATA_DIR` | 存行情資料的資料夾 | `data` |

## 測試

```
cd stock-watch
python3 -m unittest
```
EOF
cat > stock-watch/stock_watch/tpex.py <<'EOF'
"""Parse TPEx OpenAPI daily close quotes (tpex_mainboard_daily_close_quotes)."""

from datetime import date


def parse_roc_date(text):
    """Convert a ROC date such as '1151127' to a date: ROC year + 1911."""
    year = int(text[:-4]) + 1911
    return date(year, int(text[-4:-2]), int(text[-2:]))


def is_common_stock(code):
    """Phase one keeps only 4-digit common stocks; 00xx are ETFs."""
    return len(code) == 4 and code.isdigit() and not code.startswith("00")


def parse_quotes(rows):
    """Turn API rows into quote records, common stocks only."""
    quotes = []
    for row in rows:
        code = row["SecuritiesCompanyCode"].strip()
        if not is_common_stock(code):
            continue
        quotes.append({
            "code": code,
            "name": row["CompanyName"].strip(),
            "date": parse_roc_date(row["Date"]).isoformat(),
            "open": float(row["Open"]),
            "high": float(row["High"]),
            "low": float(row["Low"]),
            "close": float(row["Close"]),
            "volume": int(row["TradingShares"]),
        })
    return quotes
EOF
cat > stock-watch/stock_watch/store.py <<'EOF'
"""Store quote records as one CSV file per stock under the data directory."""

import csv
import os
from pathlib import Path

FIELDS = ["date", "open", "high", "low", "close", "volume"]


def data_dir():
    return Path(os.environ.get("STOCK_WATCH_DATA_DIR", "data"))


def save_quotes(quotes):
    """Append each record to its stock's CSV file."""
    folder = data_dir()
    folder.mkdir(parents=True, exist_ok=True)
    for quote in quotes:
        path = folder / f"{quote['code']}.csv"
        is_new = not path.exists()
        with path.open("a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
            if is_new:
                writer.writeheader()
            writer.writerow(quote)


def load_quotes(code):
    """Read a stock's records in the order they were saved."""
    path = data_dir() / f"{code}.csv"
    if not path.exists():
        return []
    with path.open(newline="") as f:
        return [
            {
                "date": row["date"],
                "open": float(row["open"]),
                "high": float(row["high"]),
                "low": float(row["low"]),
                "close": float(row["close"]),
                "volume": int(row["volume"]),
            }
            for row in csv.DictReader(f)
        ]
EOF
cat > stock-watch/tests/test_tpex.py <<'EOF'
import unittest
from datetime import date

from stock_watch.tpex import is_common_stock, parse_quotes, parse_roc_date


def row(code, close="45.50"):
    return {
        "Date": "1151127", "SecuritiesCompanyCode": code, "CompanyName": " 測試 ",
        "Open": "45.00", "High": "46.00", "Low": "44.80", "Close": close,
        "TradingShares": "1234000",
    }


class ParseRocDateTest(unittest.TestCase):
    def test_adds_1911_to_the_roc_year(self):
        self.assertEqual(parse_roc_date("1151127"), date(2026, 11, 27))


class IsCommonStockTest(unittest.TestCase):
    def test_keeps_four_digit_codes(self):
        self.assertTrue(is_common_stock("6488"))

    def test_drops_etfs_and_warrants(self):
        self.assertFalse(is_common_stock("006201"))
        self.assertFalse(is_common_stock("0050"))
        self.assertFalse(is_common_stock("70123P"))


class ParseQuotesTest(unittest.TestCase):
    def test_parses_a_common_stock(self):
        [quote] = parse_quotes([row("6488"), row("006201")])
        self.assertEqual(quote["code"], "6488")
        self.assertEqual(quote["name"], "測試")
        self.assertEqual(quote["date"], "2026-11-27")
        self.assertEqual(quote["close"], 45.5)
        self.assertEqual(quote["volume"], 1234000)


if __name__ == "__main__":
    unittest.main()
EOF
cat > stock-watch/tests/test_store.py <<'EOF'
import tempfile
import unittest
from unittest import mock

from stock_watch.store import load_quotes, save_quotes


def quote(day, close):
    return {"code": "6488", "date": f"2026-11-{day:02d}", "open": close,
            "high": close, "low": close, "close": close, "volume": 1000}


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        patcher = mock.patch.dict("os.environ", {"STOCK_WATCH_DATA_DIR": self.tmp.name})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.tmp.cleanup)

    def test_loads_what_was_saved(self):
        save_quotes([quote(26, 45.0)])
        save_quotes([quote(27, 45.5)])
        self.assertEqual([q["close"] for q in load_quotes("6488")], [45.0, 45.5])

    def test_unknown_stock_has_no_quotes(self):
        self.assertEqual(load_quotes("9999"), [])


if __name__ == "__main__":
    unittest.main()
EOF
git add -A
commit <<'EOF'
feat(stock-watch): collect TPEx daily close quotes

The OpenAPI only serves the latest day, so each day's quotes are saved
as they come; history builds up from the first run. Only 4-digit
common stocks are kept, as the first stage decided.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
EOF

# --- 4. F3: daily candlesticks -----------------------------------------------
cat > stock-watch/stock_watch/kline.py <<'EOF'
"""Daily candlesticks of a stock, built from the stored quotes."""

from stock_watch.store import load_quotes


def daily_kline(code):
    """Return one candle per trading day, oldest first."""
    quotes = sorted(load_quotes(code), key=lambda q: q["date"])
    return [
        {
            "date": q["date"],
            "open": q["open"],
            "high": q["high"],
            "low": q["low"],
            "close": q["close"],
            # Stored in shares; shown in lots of 1000, rounded half up.
            "volume_lots": (q["volume"] + 500) // 1000,
        }
        for q in quotes
    ]
EOF
cat > stock-watch/tests/test_kline.py <<'EOF'
import tempfile
import unittest
from unittest import mock

from stock_watch.kline import daily_kline
from stock_watch.store import save_quotes


def quote(day, close, volume=1000):
    return {"code": "6488", "date": f"2026-11-{day:02d}", "open": close,
            "high": close, "low": close, "close": close, "volume": volume}


class DailyKlineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        patcher = mock.patch.dict("os.environ", {"STOCK_WATCH_DATA_DIR": self.tmp.name})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.tmp.cleanup)

    def test_candles_are_oldest_first(self):
        save_quotes([quote(27, 45.5)])
        save_quotes([quote(26, 45.0)])
        self.assertEqual([c["date"] for c in daily_kline("6488")],
                         ["2026-11-26", "2026-11-27"])

    def test_volume_is_shown_in_lots_rounded_half_up(self):
        save_quotes([quote(26, 45.0, volume=2500)])
        self.assertEqual(daily_kline("6488")[0]["volume_lots"], 3)


if __name__ == "__main__":
    unittest.main()
EOF
git add -A
commit <<'EOF'
feat(stock-watch): build the daily candlesticks of a stock

The chart reads candles oldest first and shows volume in lots, while
the store keeps the exchange's shares, so the conversion happens here.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
EOF
