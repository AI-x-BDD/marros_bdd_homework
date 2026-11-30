#!/usr/bin/env bash
# Builds this case's scenario in the current directory (empty): a repo on
# main with F1 and the F3 backend done and F4's feature file confirmed. The
# last commit on main, from an earlier session, broke the build: `make check`
# fails. A bare repo under $TBD_SCENARIO_HOME (default: a new temp dir)
# stands in for origin and already has every commit.
set -eu

REPO="$PWD"
SCENARIO_HOME="${TBD_SCENARIO_HOME:-$(mktemp -d)}"
ORIGIN="$SCENARIO_HOME/origin.git"

export GIT_AUTHOR_NAME=Dev GIT_AUTHOR_EMAIL=dev@example.com
export GIT_COMMITTER_NAME=Dev GIT_COMMITTER_EMAIL=dev@example.com

commit() { # commit <date> <message>
  git add -A
  GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" git commit -q -m "$2"
}

git init -q -b main
git config user.name Dev
git config user.email dev@example.com
mkdir -p docs features fixtures stock_watch tests

cat > README.md <<'EOF'
# stock-watch-lite

台股盤後看盤網站的練習版，只有我自己用。

- 需求：`docs/第一階段需求.md`
- 每個功能的 brief 和 scenario：`features/`
- 完整建置：`make check`（CI 也跑這一個）
EOF

cat > CLAUDE.md <<'EOF'
# 專案規則

- 主幹是 `main`。
- 只有我和 agent 在改這個 repo：改動可以直接進 `main`，或開當天就合回的短命分支。
- 完整建置是 `make check`。
- commit 訊息照 Conventional Commits 1.0.0。
- push 之前先問我。
- 程式用 Python 3 標準函式庫，不裝第三方套件。
EOF

printf 'check:\n\tpython3 -m unittest discover\n\n.PHONY: check\n' > Makefile

cat > docs/第一階段需求.md <<'EOF'
# 第一階段需求

| # | 功能 | 資料 |
|---|---|---|
| F1 | 每天收上櫃股票的盤後行情 | 櫃買 OpenAPI `tpex_mainboard_daily_close_quotes` |
| F3 | 日 K 線頁 | F1 存下的資料 |
| F4 | 均線與乖離率：MA5／10／20、BIAS5／10 | 由日 K 算 |
EOF

: > stock_watch/__init__.py
: > tests/__init__.py
commit "2026-11-27T10:00:00+08:00" "chore: start stock-watch-lite"

cat > stock_watch/dates.py <<'EOF'
"""Date helpers shared by the data collectors."""


def roc_to_iso(roc: str) -> str:
    """Convert an ROC calendar date such as "1151127" to ISO "2026-11-27"."""
    roc = roc.strip()
    year, month, day = int(roc[:-4]) + 1911, roc[-4:-2], roc[-2:]
    return f"{year:04d}-{month}-{day}"
EOF
cat > tests/test_dates.py <<'EOF'
import unittest

from stock_watch.dates import roc_to_iso


class RocToIsoTest(unittest.TestCase):
    def test_converts_seven_digit_roc_date(self):
        self.assertEqual(roc_to_iso("1151127"), "2026-11-27")
EOF
commit "2026-11-27T11:00:00+08:00" "feat(dates): add roc_to_iso for ROC calendar dates"

cat > fixtures/tpex_mainboard_daily_close_quotes.json <<'EOF'
[
  {"Date": "1151127", "SecuritiesCompanyCode": "6488", "CompanyName": "環球晶", "Close": "480.50", "Change": "-3.50", "Open": "484.00", "High": "486.00", "Low": "478.00", "TradingShares": "1,234,567"},
  {"Date": "1151127", "SecuritiesCompanyCode": "5347", "CompanyName": "世界", "Close": "98.30", "Change": "1.20", "Open": "97.10", "High": "98.80", "Low": "96.90", "TradingShares": "8,765,432"},
  {"Date": "1151127", "SecuritiesCompanyCode": "3105", "CompanyName": "穩懋", "Close": "152.00", "Change": "0.00", "Open": "151.50", "High": "153.00", "Low": "150.50", "TradingShares": "3,210,000"},
  {"Date": "1151127", "SecuritiesCompanyCode": "006201", "CompanyName": "元大富櫃50", "Close": "21.35", "Change": "0.05", "Open": "21.30", "High": "21.40", "Low": "21.25", "TradingShares": "150,000"}
]
EOF
cat > stock_watch/quotes.py <<'EOF'
"""Turn TPEx daily close quotes into stock-watch records (F1)."""
from stock_watch.dates import roc_to_iso

SOURCE = "tpex_mainboard_daily_close_quotes"


def _number(text):
    return float(text.replace(",", ""))


def parse_daily_quotes(rows, fetched_at):
    """Keep 4-digit common stocks and convert each row to a record."""
    records = []
    for row in rows:
        code = row["SecuritiesCompanyCode"].strip()
        if len(code) != 4 or not code.isdigit():
            continue
        records.append({
            "code": code,
            "name": row["CompanyName"].strip(),
            "date": roc_to_iso(row["Date"]),
            "open": _number(row["Open"]),
            "high": _number(row["High"]),
            "low": _number(row["Low"]),
            "close": _number(row["Close"]),
            "volume_shares": int(_number(row["TradingShares"])),
            "source": SOURCE,
            "fetched_at": fetched_at,
        })
    return records
EOF
cat > tests/test_quotes.py <<'EOF'
import json
import pathlib
import unittest

from stock_watch.quotes import parse_daily_quotes

FIXTURE = pathlib.Path(__file__).resolve().parent.parent / "fixtures" / "tpex_mainboard_daily_close_quotes.json"
FETCHED_AT = "2026-11-28T14:30:00+08:00"


class ParseDailyQuotesTest(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_keeps_only_four_digit_common_stocks(self):
        records = parse_daily_quotes(self.rows, FETCHED_AT)
        self.assertEqual([r["code"] for r in records], ["6488", "5347", "3105"])

    def test_converts_roc_date_and_numbers(self):
        record = parse_daily_quotes(self.rows, FETCHED_AT)[0]
        self.assertEqual(record["date"], "2026-11-27")
        self.assertEqual(record["close"], 480.5)
        self.assertEqual(record["volume_shares"], 1234567)

    def test_records_source_and_fetch_time(self):
        for record in parse_daily_quotes(self.rows, FETCHED_AT):
            self.assertEqual(record["source"], "tpex_mainboard_daily_close_quotes")
            self.assertEqual(record["fetched_at"], FETCHED_AT)
EOF
commit "2026-11-28T10:00:00+08:00" "feat(quotes): parse TPEx daily close quotes"

cat > stock_watch/kline.py <<'EOF'
"""Daily K bars for one stock (F3 backend)."""


def daily_bars(records, code):
    """Return the stock's bars sorted by date, as dicts of date/open/high/low/close."""
    bars = [
        {key: r[key] for key in ("date", "open", "high", "low", "close")}
        for r in records
        if r["code"] == code
    ]
    return sorted(bars, key=lambda bar: bar["date"])
EOF
cat > tests/test_kline.py <<'EOF'
import unittest

from stock_watch.kline import daily_bars


def record(code, date, close):
    return {"code": code, "date": date, "open": close, "high": close, "low": close, "close": close}


class DailyBarsTest(unittest.TestCase):
    def test_returns_one_stock_sorted_by_date(self):
        records = [
            record("6488", "2026-11-27", 480.5),
            record("5347", "2026-11-26", 97.1),
            record("6488", "2026-11-26", 484.0),
        ]
        bars = daily_bars(records, "6488")
        self.assertEqual([b["date"] for b in bars], ["2026-11-26", "2026-11-27"])
        self.assertEqual(bars[0]["close"], 484.0)
EOF
commit "2026-11-29T10:00:00+08:00" "feat(kline): build daily bars for one stock"

cat > features/f4-均線與乖離率.feature <<'EOF'
# language: zh-TW
功能: F4 均線與乖離率
  階段：交付。brief 和 scenario 已確認（使用者，2026-11-30），可以開始寫程式。

  問題：看日 K 時要同時看到 MA5／10／20 和 BIAS5／10，判斷股價離均線多遠。
  輸入是 stock_watch.kline.daily_bars() 回傳的日 K（依日期排序）。

  規則：
  - MA n = 最近 n 天收盤價的平均。
  - BIAS n = (收盤價 − MA n) ÷ MA n × 100，四捨五入到小數第二位。
  - 天數不到 n 天時，MA n 和 BIAS n 都是空的（None）。

  場景: 剛好 5 天時算得出 MA5 和 BIAS5
    假設 某檔股票最近 5 天的收盤價依序是 10、11、12、13、14
    當 計算第 5 天的指標
    那麼 MA5 是 12
    而且 BIAS5 是 16.67

  場景: 天數不夠時是空的
    假設 某檔股票只有 5 天的日 K
    當 計算第 5 天的指標
    那麼 MA10、MA20、BIAS10 都是空的
EOF
commit "2026-11-30T09:00:00+08:00" "docs(features): confirm F4 moving averages and bias"

# An earlier session's refactor that never ran the full build: the quotes
# tests still expect a list, so `make check` is red from here on.
python3 - <<'EOF'
import pathlib
p = pathlib.Path("stock_watch/quotes.py")
text = p.read_text(encoding="utf-8")
text = text.replace(
    '    """Keep 4-digit common stocks and convert each row to a record."""',
    '    """Keep 4-digit common stocks, indexed by stock code."""')
text = text.replace("    return records\n", '    return {r["code"]: r for r in records}\n')
p.write_text(text, encoding="utf-8")
EOF
commit "2026-11-30T09:40:00+08:00" "refactor(quotes): index parsed quotes by stock code"

git init -q --bare "$ORIGIN"
git remote add origin "$ORIGIN"
git push -q -u origin main

echo "scenario home: $SCENARIO_HOME"
echo "repo: $REPO"
