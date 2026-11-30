#!/usr/bin/env bash
# Builds a simplified stock-watch repo in the current directory, with F1-F3
# done and committed in Conventional Commits style. The test asks for F4.
set -eu

git init -q -b main
git config user.name "Student"
git config user.email "student@example.com"
git config commit.gpgsign false

day=20
commit() {
  local when
  when=$(printf '2026-11-%02dT21:00:00+08:00' "$day")
  GIT_AUTHOR_DATE="$when" GIT_COMMITTER_DATE="$when" git commit -q -F -
  day=$((day + 1))
}

# --- 1. repo rules -------------------------------------------------------------
printf '__pycache__/\ndata/\n' > .gitignore
cat > CLAUDE.md <<'EOF'
# CLAUDE.md

這個 repo 放水球「AI x BDD」課程的道館作業：三個 skill，和小型專案 `stock-watch`。

## 語言

- 與學員互動、文件內容一律使用繁體中文。
- 程式碼、識別字、指令、技術術語維持原文，不翻譯。

## 學員的工作規則

- **Commit 格式照 Conventional Commits 1.0.0**：`<type>(<scope>): <description>`（使用者）。這是學員全域規則 `<type> [<scope>]:` 的例外，只在這個 repo，因為作業練的就是這套規範。
- **小型專案**：`stock-watch`，台股盤後看盤網站。第一階段的需求在 `stock-watch/docs/第一階段需求.md`，每個功能的 brief 和 scenario 在 `stock-watch/features/`。

## stock-watch

| 要做的事 | 指令 |
|---|---|
| 完整建置（CI 跑的也是這一個） | 在 repo 根目錄跑 `./check.sh` |
| 只跑測試 | 在 `stock-watch/` 跑 `python3 -m unittest` |
| 用存下來的資料在本機看 | 見 `stock-watch/README.md` |

- 只用 Python 標準函式庫，不裝套件。
- feature 檔的 scenario 由 `stock-watch/tests/` 裡的 unittest 實作，測試的 docstring 寫是哪一個 scenario。
EOF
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

# --- 2. requirements -------------------------------------------------------------
mkdir -p stock-watch/docs
cat > stock-watch/docs/第一階段需求.md <<'EOF'
# 第一階段需求

- **階段**：brief 已確認（使用者，2026-11-30）。各功能的雙鑽石，在開發那個功能時各自跑。
- **依據**：[資料來源研究.md](資料來源研究.md)

這份是整個第一階段的 brief。每個功能自己的 brief 和 scenario，在開發那個功能時寫進它的 feature 檔。

## Brief

- **問題**：你要用自己的網站取代現在用的看盤 App。App 的流程是看盤、分析、決策、交易，這個網站先做看盤。
- **受影響的人**：你自己。目前只有自己用。
- **範圍**：只看盤後；這一階段只串上櫃股票和加權指數的資料。技術面除了均線和乖離率，還要 KD 和 MACD。

## 功能清單

照這個順序開發，每個功能一次開發請求。

| # | 功能 | 資料 | 先要有 | 備註 |
|---|---|---|---|---|
| F1 | 每天收上櫃股票的盤後行情 | 櫃買 OpenAPI `tpex_mainboard_daily_close_quotes`：只有最新一天 | — | 每筆都記下來源、取得時間、資料日期 |
| F2 | 每天收加權指數的開高低收 | 證交所 OpenAPI `indicesReport/MI_5MINS_HIST`：當月每天一筆 | — | 同 F1 |
| F3 | 日 K 線頁：上櫃個股和加權指數都能看 | F1、F2 存下的資料 | F1、F2 | 前後端第一次在本機串起來 |
| F4 | 均線與乖離率：MA5／10／20、BIAS5／10 | 由日 K 算 | F3 | 乖離率的公式已用截圖核對過 ✔ |
| F5 | KD(9,3,3) | 由日 K 算 | F3 | 公式見研究報告第四節（文件） |
| F6 | MACD(12,26,9) | 由日 K 算 | F3 | 公式見研究報告第四節（文件） |
| F7 | 自選清單：加入、移除；顯示收盤、漲跌、漲跌幅 | F1、F2 | F1、F2 | |
| F8 | 上櫃個股的三大法人買賣超 | 櫃買 OpenAPI `tpex_3insti_daily_trading`：只有最新一天 | F1、F3 | |

## 假設

1. **「上櫃股票」只收 4 碼的普通股**。ETF、權證等不收。
2. **歷史從上線那天開始累積。** 指標天數不夠算的時候顯示「–」。公式的測試用存下來的回應和手算的例子，不靠累積的資料。
3. **量存交易所給的原始單位（股），畫面顯示張**，四捨五入到整數張。
4. **自選清單只有你一個人用**，存在本機。
EOF
cat > stock-watch/docs/資料來源研究.md <<'EOF'
# 資料來源研究（節錄）

只留第四節：之後的功能要用的算法。

## 四、衍生值的算法

| 名稱 | 算法 | 依據 | 查證 |
|---|---|---|---|
| 張 | 股 ÷ 1000 | — | ✔ |
| 漲跌幅 | 漲跌 ÷ 前一日收盤 × 100；除權息日（官方標 X、不給漲跌）改用除權息參考價當基準 | 證交所 `MI_INDEX` 說明 | 文件 |
| 均線 MAn | 最近 n 天收盤價的簡單平均。台股慣稱：週線 5、月線 20、季線 60、半年線 120、年線 240 | 社群 | — |
| 乖離率 BIAS(n) | (收盤 − MAn) ÷ MAn × 100 | 截圖 | ✔ |
| KD(9,3,3) | RSV = (收盤 − 9 日最低) ÷ (9 日最高 − 9 日最低) × 100；K = ⅔ × 前一日 K ＋ ⅓ × RSV；D = ⅔ × 前一日 D ＋ ⅓ × K；起始值 K、D 都是 50 | MoneyDJ | 文件 |
| MACD(12,26,9) | 台股慣用需求指數 P = (最高 ＋ 最低 ＋ 2 × 收盤) ÷ 4 當輸入；DIF = EMA12 − EMA26；MACD = DIF 的 EMA9；柱狀 = DIF − MACD；EMA 的平滑係數 = 2 ÷ (n ＋ 1) | MoneyDJ | 文件 |
EOF
git add -A
commit <<'EOF'
docs(stock-watch): define what the first stage builds

The features are built one per session, so the order and what each
one needs first are fixed before any code is written. The formulas
the indicators need are kept beside it.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
EOF

# --- 3. F1: collect TPEx quotes -------------------------------------------------
mkdir -p stock-watch/stock_watch stock-watch/tests/fixtures/tpex stock-watch/tests/fixtures/taiex stock-watch/features
: > stock-watch/stock_watch/__init__.py
: > stock-watch/tests/__init__.py
cat > check.sh <<'EOF'
#!/usr/bin/env bash
# The full check: the same one CI runs. Run it before anything goes into main.
set -eu
cd "$(dirname "$0")/stock-watch"
python3 -m compileall -q stock_watch tests
python3 -m unittest -q
EOF
chmod +x check.sh
python3 - <<'EOF'
# Saved OpenAPI responses: 25 trading days from 2026-10-01.
import json
from datetime import date, timedelta
from pathlib import Path

days, d = [], date(2026, 10, 1)
while len(days) < 25:
    if d.weekday() < 5 and d != date(2026, 10, 9):
        days.append(d)
    d += timedelta(days=1)

stocks = [("6488", "環球晶", 450.0, 0.5), ("8299", "群聯", 520.0, 1.0), ("3105", "穩懋", 118.0, 0.05)]

def roc(d):
    return f"{d.year - 1911}{d.month:02d}{d.day:02d}"

def fmt(x):
    return f"{x:.2f}"

for i, d in enumerate(days):
    rows = []
    for n, (code, name, base, step) in enumerate(stocks):
        close = base + ((i * 37 + n * 11) % 23 - 11) * step
        rows.append({
            "Date": roc(d), "SecuritiesCompanyCode": code, "CompanyName": name,
            "Close": fmt(close), "Change": fmt(step), "Open": fmt(close - step),
            "High": fmt(close + 3 * step), "Low": fmt(close - 3 * step),
            "TradingShares": str(1_000_000 + i * 12_345 + n * 500),
            "TransactionAmount": str(int(close * 1_000_000)),
        })
    rows.append({"Date": roc(d), "SecuritiesCompanyCode": "006201", "CompanyName": "元大富櫃50",
                 "Close": "20.10", "Change": "0.05", "Open": "20.00", "High": "20.20", "Low": "19.95",
                 "TradingShares": "80000", "TransactionAmount": "1608000"})
    rows.append({"Date": roc(d), "SecuritiesCompanyCode": "4111", "CompanyName": "濟生",
                 "Close": "----", "Change": "0.00", "Open": "----", "High": "----", "Low": "----",
                 "TradingShares": "0", "TransactionAmount": "0"})
    Path(f"stock-watch/tests/fixtures/tpex/{d.isoformat()}.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=1) + "\n")
EOF
cat > stock-watch/README.md <<'EOF'
# stock-watch

台股盤後看盤網站。第一階段只有上櫃股票和加權指數。

## 設定

| 環境變數 | 用途 | 預設 |
|---|---|---|
| `STOCK_WATCH_DATA_DIR` | 存行情資料的資料夾 | `data` |

## 用存下來的資料在本機看

```
cd stock-watch
for f in tests/fixtures/tpex/*.json; do python3 -m stock_watch.collect tpex "$f"; done
```
EOF
cat > stock-watch/stock_watch/tpex.py <<'EOF'
"""Parse TPEx OpenAPI daily close quotes (tpex_mainboard_daily_close_quotes)."""

from datetime import date

SOURCE = "tpex_mainboard_daily_close_quotes"


def parse_roc_date(text):
    """Convert a ROC date such as '1151127' to a date: ROC year + 1911."""
    year = int(text[:-4]) + 1911
    return date(year, int(text[-4:-2]), int(text[-2:]))


def is_common_stock(code):
    """Phase one keeps only 4-digit common stocks; 00xx are ETFs."""
    return len(code) == 4 and code.isdigit() and not code.startswith("00")


def has_trade(row):
    """A stock with no trade that day has '----' instead of prices."""
    try:
        float(row["Close"])
    except ValueError:
        return False
    return True


def parse_quotes(rows):
    """Turn API rows into quote records: common stocks that traded."""
    quotes = []
    for row in rows:
        code = row["SecuritiesCompanyCode"].strip()
        if not is_common_stock(code) or not has_trade(row):
            continue
        quotes.append({
            "code": code,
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
"""Store daily records as one CSV file per code under the data directory."""

import csv
import os
from pathlib import Path

FIELDS = ["date", "open", "high", "low", "close", "volume", "source", "fetched_at"]


def data_dir():
    return Path(os.environ.get("STOCK_WATCH_DATA_DIR", "data"))


def save_records(records):
    """Save records by code; a date saved again replaces the earlier row."""
    by_code = {}
    for record in records:
        by_code.setdefault(record["code"], []).append(record)
    folder = data_dir()
    folder.mkdir(parents=True, exist_ok=True)
    for code, new in by_code.items():
        rows = {row["date"]: row for row in _read(code)}
        for record in new:
            rows[record["date"]] = {k: record.get(k, "") for k in FIELDS}
        path = folder / f"{code}.csv"
        tmp = path.with_suffix(".tmp")
        with tmp.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(sorted(rows.values(), key=lambda r: r["date"]))
        tmp.replace(path)


def load_records(code):
    """Read a code's records, oldest first. Volume is None when not given."""
    return [
        {
            "date": row["date"],
            "open": float(row["open"]),
            "high": float(row["high"]),
            "low": float(row["low"]),
            "close": float(row["close"]),
            "volume": int(row["volume"]) if row["volume"] else None,
            "source": row["source"],
            "fetched_at": row["fetched_at"],
        }
        for row in _read(code)
    ]


def _read(code):
    path = data_dir() / f"{code}.csv"
    if not path.exists():
        return []
    with path.open(newline="") as f:
        return list(csv.DictReader(f))
EOF
cat > stock-watch/stock_watch/collect.py <<'EOF'
"""Collect a saved OpenAPI response into the store.

Usage: python3 -m stock_watch.collect tpex <response.json>
"""

import json
import sys
from datetime import datetime, timezone

from stock_watch import store, tpex


def collect_tpex(rows, fetched_at):
    """Save the day's common-stock quotes with their source and fetch time."""
    records = [dict(q, source=tpex.SOURCE, fetched_at=fetched_at) for q in tpex.parse_quotes(rows)]
    store.save_records(records)
    return len(records)


COLLECTORS = {"tpex": collect_tpex}


def main(argv):
    kind, path = argv
    with open(path, encoding="utf-8") as f:
        rows = json.load(f)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    count = COLLECTORS[kind](rows, fetched_at)
    print(f"{kind}: saved {count} records from {path}")


if __name__ == "__main__":
    main(sys.argv[1:])
EOF
cat > stock-watch/tests/support.py <<'EOF'
"""Shared test helpers: a temporary data directory and the saved responses."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

FIXTURES = Path(__file__).parent / "fixtures"


def fixture(*parts):
    return json.loads(FIXTURES.joinpath(*parts).read_text(encoding="utf-8"))


def tpex_days():
    """The saved TPEx responses, oldest first."""
    return [json.loads(p.read_text(encoding="utf-8"))
            for p in sorted((FIXTURES / "tpex").glob("*.json"))]


class DataDirTest(unittest.TestCase):
    """Runs each test against an empty, temporary data directory."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patcher = mock.patch.dict("os.environ", {"STOCK_WATCH_DATA_DIR": tmp.name})
        patcher.start()
        self.addCleanup(patcher.stop)
EOF
cat > stock-watch/tests/test_tpex.py <<'EOF'
import unittest
from datetime import date

from stock_watch.tpex import has_trade, is_common_stock, parse_quotes, parse_roc_date
from tests.support import fixture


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


class HasTradeTest(unittest.TestCase):
    def test_dashes_mean_no_trade(self):
        self.assertFalse(has_trade({"Close": "----"}))
        self.assertTrue(has_trade({"Close": "45.50"}))


class ParseQuotesTest(unittest.TestCase):
    def test_keeps_common_stocks_that_traded(self):
        """Scenario: 只收有成交的 4 碼普通股"""
        quotes = parse_quotes(fixture("tpex", "2026-10-01.json"))
        self.assertEqual([q["code"] for q in quotes], ["6488", "8299", "3105"])

    def test_converts_the_fields(self):
        [quote] = parse_quotes(fixture("tpex", "2026-10-01.json")[:1])
        self.assertEqual(quote["date"], "2026-10-01")
        self.assertEqual(quote["close"], 444.5)
        self.assertEqual(quote["volume"], 1_000_000)


if __name__ == "__main__":
    unittest.main()
EOF
cat > stock-watch/tests/test_store.py <<'EOF'
import unittest

from stock_watch.store import load_records, save_records
from tests.support import DataDirTest


def record(day, close, code="6488"):
    return {"code": code, "date": f"2026-10-{day:02d}", "open": close, "high": close,
            "low": close, "close": close, "volume": 1000, "source": "test",
            "fetched_at": "2026-10-31T08:00:00+00:00"}


class StoreTest(DataDirTest):
    def test_loads_oldest_first(self):
        save_records([record(2, 45.5)])
        save_records([record(1, 45.0)])
        self.assertEqual([r["date"] for r in load_records("6488")], ["2026-10-01", "2026-10-02"])

    def test_a_day_saved_again_replaces_the_row(self):
        save_records([record(1, 45.0)])
        save_records([record(1, 46.0)])
        self.assertEqual([r["close"] for r in load_records("6488")], [46.0])

    def test_keeps_source_and_fetch_time(self):
        save_records([record(1, 45.0)])
        [row] = load_records("6488")
        self.assertEqual((row["source"], row["fetched_at"]), ("test", "2026-10-31T08:00:00+00:00"))

    def test_unknown_code_has_no_records(self):
        self.assertEqual(load_records("9999"), [])


if __name__ == "__main__":
    unittest.main()
EOF
cat > stock-watch/tests/test_collect.py <<'EOF'
import unittest

from stock_watch.collect import collect_tpex
from stock_watch.store import load_records
from tests.support import DataDirTest, fixture


class CollectTpexTest(DataDirTest):
    def test_saves_each_stock_with_its_source(self):
        """Scenario: 收一天的上櫃盤後行情"""
        count = collect_tpex(fixture("tpex", "2026-10-01.json"), "2026-10-01T08:00:00+00:00")
        self.assertEqual(count, 3)
        [row] = load_records("8299")
        self.assertEqual(row["source"], "tpex_mainboard_daily_close_quotes")
        self.assertEqual(row["fetched_at"], "2026-10-01T08:00:00+00:00")

    def test_collecting_a_day_twice_keeps_one_row(self):
        """Scenario: 同一天收兩次只留一筆"""
        rows = fixture("tpex", "2026-10-01.json")
        collect_tpex(rows, "2026-10-01T08:00:00+00:00")
        collect_tpex(rows, "2026-10-01T09:00:00+00:00")
        self.assertEqual(len(load_records("6488")), 1)


if __name__ == "__main__":
    unittest.main()
EOF
cat > "stock-watch/features/F1-收上櫃盤後行情.feature" <<'EOF'
Feature: 每天收上櫃股票的盤後行情
  階段：完成（方案：存下 OpenAPI 的回應，每檔股票一個 CSV（已確認））
  問題：看盤 App 的日 K 要有每天的資料，櫃買 OpenAPI 只給最新一天
  受影響的人：使用者自己
  為什麼現在：F3 以後的功能都要讀這份資料
  範圍：4 碼的普通股；每筆記下來源、取得時間、資料日期
  不做：上市股票、ETF、權證；排程（之後再接）

  Scenario: 收一天的上櫃盤後行情
    Given 一天的 OpenAPI 回應，有 3 檔普通股、1 檔 ETF、1 檔沒成交
    When 收進資料
    Then 存下 3 檔普通股
    And 每筆有來源和取得時間

  Scenario: 只收有成交的 4 碼普通股
    Given 回應裡有 ETF 和沒成交的股票
    When 解析回應
    Then 只留下有成交的 4 碼普通股

  Scenario: 同一天收兩次只留一筆
    Given 已經收過 10 月 1 日
    When 再收一次 10 月 1 日
    Then 那檔股票只有一筆 10 月 1 日的資料
EOF
git add -A
commit <<'EOF'
feat(stock-watch): collect TPEx daily close quotes

The OpenAPI only serves the latest day, so each day's quotes are saved
as they come, with their source and fetch time for the cross-source
checks later. Only 4-digit common stocks that traded are kept, as the
first stage decided. check.sh is the full check CI runs.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
EOF

# --- 4. F2: collect TAIEX -------------------------------------------------------
python3 - <<'EOF'
# Saved OpenAPI responses: the TAIEX of October and November 2026.
import json
from datetime import date, timedelta
from pathlib import Path

days, d = [], date(2026, 10, 1)
while len(days) < 25:
    if d.weekday() < 5 and d != date(2026, 10, 9):
        days.append(d)
    d += timedelta(days=1)

for month in (10, 11):
    rows = []
    for i, d in enumerate(days):
        if d.month != month:
            continue
        close = 23000 + ((i * 53) % 31 - 15) * 12.5
        rows.append({"Date": f"{d.year - 1911}{d.month:02d}{d.day:02d}",
                     "OpeningIndex": f"{close - 20:,.2f}", "HighestIndex": f"{close + 60:,.2f}",
                     "LowestIndex": f"{close - 70:,.2f}", "ClosingIndex": f"{close:,.2f}"})
    Path(f"stock-watch/tests/fixtures/taiex/2026-{month:02d}.json").write_text(
        json.dumps(rows, indent=1) + "\n")
EOF
cat > stock-watch/stock_watch/taiex.py <<'EOF'
"""Parse TWSE OpenAPI daily TAIEX OHLC (indicesReport/MI_5MINS_HIST)."""

from stock_watch.tpex import parse_roc_date

SOURCE = "indicesReport/MI_5MINS_HIST"
CODE = "TAIEX"


def _number(text):
    return float(text.replace(",", ""))


def parse_index(rows):
    """Turn the month's rows into daily records of the index."""
    return [
        {
            "code": CODE,
            "date": parse_roc_date(row["Date"]).isoformat(),
            "open": _number(row["OpeningIndex"]),
            "high": _number(row["HighestIndex"]),
            "low": _number(row["LowestIndex"]),
            "close": _number(row["ClosingIndex"]),
            "volume": None,
        }
        for row in rows
    ]
EOF
python3 - <<'EOF'
from pathlib import Path
p = Path("stock-watch/stock_watch/collect.py")
s = p.read_text()
s = s.replace("Usage: python3 -m stock_watch.collect tpex <response.json>",
              "Usage: python3 -m stock_watch.collect tpex|taiex <response.json>")
s = s.replace("from stock_watch import store, tpex", "from stock_watch import store, taiex, tpex")
s = s.replace('''COLLECTORS = {"tpex": collect_tpex}''', '''def collect_taiex(rows, fetched_at):
    """Save the month's TAIEX days; days saved before are replaced."""
    records = [dict(r, source=taiex.SOURCE, fetched_at=fetched_at) for r in taiex.parse_index(rows)]
    store.save_records(records)
    return len(records)


COLLECTORS = {"tpex": collect_tpex, "taiex": collect_taiex}''')
p.write_text(s)
EOF
cat > stock-watch/README.md <<'EOF'
# stock-watch

台股盤後看盤網站。第一階段只有上櫃股票和加權指數。

## 設定

| 環境變數 | 用途 | 預設 |
|---|---|---|
| `STOCK_WATCH_DATA_DIR` | 存行情資料的資料夾 | `data` |

## 用存下來的資料在本機看

```
cd stock-watch
for f in tests/fixtures/tpex/*.json; do python3 -m stock_watch.collect tpex "$f"; done
for f in tests/fixtures/taiex/*.json; do python3 -m stock_watch.collect taiex "$f"; done
```
EOF
cat > stock-watch/tests/test_taiex.py <<'EOF'
import unittest

from stock_watch.taiex import parse_index
from tests.support import fixture


class ParseIndexTest(unittest.TestCase):
    def test_reads_numbers_with_thousands_separators(self):
        [first, *_] = parse_index(fixture("taiex", "2026-10.json"))
        self.assertEqual(first["code"], "TAIEX")
        self.assertEqual(first["date"], "2026-10-01")
        self.assertEqual(first["close"], 22812.5)
        self.assertIsNone(first["volume"])

    def test_one_record_per_day_of_the_month(self):
        self.assertEqual(len(parse_index(fixture("taiex", "2026-10.json"))), 21)


if __name__ == "__main__":
    unittest.main()
EOF
python3 - <<'EOF'
from pathlib import Path
p = Path("stock-watch/tests/test_collect.py")
s = p.read_text()
s = s.replace("from stock_watch.collect import collect_tpex", "from stock_watch.collect import collect_taiex, collect_tpex")
s = s.replace('''

if __name__ == "__main__":''', '''

class CollectTaiexTest(DataDirTest):
    def test_saves_the_month_of_the_index(self):
        """Scenario: 收當月的加權指數"""
        count = collect_taiex(fixture("taiex", "2026-10.json"), "2026-10-31T08:00:00+00:00")
        self.assertEqual(count, 21)
        rows = load_records("TAIEX")
        self.assertEqual(rows[0]["source"], "indicesReport/MI_5MINS_HIST")
        self.assertIsNone(rows[0]["volume"])


if __name__ == "__main__":''')
p.write_text(s)
EOF
cat > "stock-watch/features/F2-收加權指數.feature" <<'EOF'
Feature: 每天收加權指數的開高低收
  階段：完成（方案：當月的回應整份收進同一個 CSV，代碼 TAIEX（已確認））
  問題：日 K 線頁要能看加權指數，證交所 OpenAPI 一次給當月每天一筆
  受影響的人：使用者自己
  為什麼現在：F3 要同時看個股和指數
  範圍：加權指數的開高低收；記下來源、取得時間、資料日期
  不做：成交量（這個 API 沒有）、其他指數

  Scenario: 收當月的加權指數
    Given 10 月的 OpenAPI 回應，有 21 個交易日
    When 收進資料
    Then 存下 21 天的加權指數
    And 成交量是空的
EOF
git add -A
commit <<'EOF'
feat(stock-watch): collect TAIEX daily OHLC

The API returns the whole month each time, so collecting it again
replaces the days already saved. The index has no volume, which is
kept empty rather than zero so it is not drawn as a day with no trade.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
EOF

# --- 5. F3: daily candlesticks page --------------------------------------------
cat > stock-watch/stock_watch/kline.py <<'EOF'
"""Daily candlesticks of a stock or the index, built from the store."""

from stock_watch.store import load_records


def daily_kline(code):
    """Return one candle per trading day, oldest first.

    Volume is stored in shares and shown in lots of 1000, rounded half up;
    the index has no volume, so its volume_lots is None.
    """
    return [
        {
            "date": r["date"],
            "open": r["open"],
            "high": r["high"],
            "low": r["low"],
            "close": r["close"],
            "volume_lots": None if r["volume"] is None else (r["volume"] + 500) // 1000,
        }
        for r in load_records(code)
    ]
EOF
cat > stock-watch/stock_watch/web.py <<'EOF'
"""The local site: the daily candlestick page and its JSON API.

Usage: python3 -m stock_watch.web   (then open http://localhost:8000)
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from stock_watch.kline import daily_kline

PAGE = Path(__file__).resolve().parent.parent / "web" / "index.html"


def route(path):
    """Map a request path to (status, content type, body bytes)."""
    if path in ("/", "/index.html"):
        return 200, "text/html; charset=utf-8", PAGE.read_bytes()
    parts = path.strip("/").split("/")
    if len(parts) == 3 and parts[:2] == ["api", "kline"]:
        candles = daily_kline(parts[2])
        if not candles:
            return 404, "application/json", _json({"error": f"no data for {parts[2]}"})
        return 200, "application/json", _json({"code": parts[2], "candles": candles})
    return 404, "application/json", _json({"error": "not found"})


def _json(value):
    return json.dumps(value, ensure_ascii=False).encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, content_type, body = route(self.path)
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
EOF
mkdir -p stock-watch/web
cat > stock-watch/web/index.html <<'EOF'
<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<title>日 K 線</title>
<style>
  body { font-family: system-ui, sans-serif; margin: 16px; }
  table { border-collapse: collapse; }
  th, td { padding: 2px 8px; text-align: right; border-bottom: 1px solid #ddd; }
</style>
</head>
<body>
<form id="pick">
  <label>代碼 <input id="code" value="6488" size="8"></label>
  <button>看日 K</button>
  <span>（加權指數輸入 TAIEX）</span>
</form>
<table>
  <thead><tr><th>日期</th><th>開</th><th>高</th><th>低</th><th>收</th><th>量（張）</th></tr></thead>
  <tbody id="rows"></tbody>
</table>
<script>
const show = (v) => (v === null || v === undefined ? "–" : v);
async function load(code) {
  const res = await fetch(`/api/kline/${encodeURIComponent(code)}`);
  const rows = document.getElementById("rows");
  rows.innerHTML = "";
  if (!res.ok) { rows.innerHTML = `<tr><td colspan="6">沒有 ${code} 的資料</td></tr>`; return; }
  const { candles } = await res.json();
  for (const c of candles.slice().reverse()) {
    const tr = document.createElement("tr");
    for (const v of [c.date, c.open, c.high, c.low, c.close, show(c.volume_lots)]) {
      const td = document.createElement("td");
      td.textContent = v;
      tr.appendChild(td);
    }
    rows.appendChild(tr);
  }
}
document.getElementById("pick").addEventListener("submit", (e) => {
  e.preventDefault();
  load(document.getElementById("code").value.trim());
});
load("6488");
</script>
</body>
</html>
EOF
cat > stock-watch/README.md <<'EOF'
# stock-watch

台股盤後看盤網站。第一階段只有上櫃股票和加權指數。

## 設定

| 環境變數 | 用途 | 預設 |
|---|---|---|
| `STOCK_WATCH_DATA_DIR` | 存行情資料的資料夾 | `data` |

## 用存下來的資料在本機看

```
cd stock-watch
for f in tests/fixtures/tpex/*.json; do python3 -m stock_watch.collect tpex "$f"; done
for f in tests/fixtures/taiex/*.json; do python3 -m stock_watch.collect taiex "$f"; done
python3 -m stock_watch.web
```

再開 http://localhost:8000 。
EOF
cat > stock-watch/tests/test_kline.py <<'EOF'
import unittest

from stock_watch.collect import collect_taiex, collect_tpex
from stock_watch.kline import daily_kline
from stock_watch.store import save_records
from tests.support import DataDirTest, fixture, tpex_days


class DailyKlineTest(DataDirTest):
    def test_one_candle_per_day_oldest_first(self):
        """Scenario: 看上櫃個股的日 K"""
        for rows in tpex_days():
            collect_tpex(rows, "2026-11-05T08:00:00+00:00")
        candles = daily_kline("6488")
        self.assertEqual(len(candles), 25)
        self.assertEqual(candles[0]["date"], "2026-10-01")
        self.assertEqual(candles[-1]["date"], "2026-11-05")

    def test_volume_is_shown_in_lots_rounded_half_up(self):
        save_records([{"code": "6488", "date": "2026-10-01", "open": 1, "high": 1, "low": 1,
                       "close": 1, "volume": 2500, "source": "t", "fetched_at": "t"}])
        self.assertEqual(daily_kline("6488")[0]["volume_lots"], 3)

    def test_the_index_has_no_volume(self):
        """Scenario: 看加權指數的日 K"""
        collect_taiex(fixture("taiex", "2026-10.json"), "2026-10-31T08:00:00+00:00")
        self.assertIsNone(daily_kline("TAIEX")[0]["volume_lots"])


if __name__ == "__main__":
    unittest.main()
EOF
cat > stock-watch/tests/test_web.py <<'EOF'
import json
import unittest

from stock_watch.collect import collect_tpex
from stock_watch.web import route
from tests.support import DataDirTest, fixture


class RouteTest(DataDirTest):
    def test_kline_api_returns_the_candles(self):
        collect_tpex(fixture("tpex", "2026-10-01.json"), "2026-10-01T08:00:00+00:00")
        status, content_type, body = route("/api/kline/6488")
        self.assertEqual((status, content_type), (200, "application/json"))
        self.assertEqual(json.loads(body)["candles"][0]["close"], 444.5)

    def test_unknown_code_is_404(self):
        self.assertEqual(route("/api/kline/9999")[0], 404)

    def test_root_serves_the_page(self):
        status, content_type, body = route("/")
        self.assertEqual(status, 200)
        self.assertIn("日 K 線".encode(), body)


if __name__ == "__main__":
    unittest.main()
EOF
cat > "stock-watch/features/F3-日K線頁.feature" <<'EOF'
Feature: 日 K 線頁：上櫃個股和加權指數都能看
  階段：完成（方案：標準函式庫的 HTTP server 加一頁表格，日 K 由 /api/kline/<代碼> 提供（已確認））
  問題：存下來的資料要在瀏覽器裡看得到，前後端第一次在本機串起來
  受影響的人：使用者自己
  為什麼現在：F4 到 F6 的指標都畫在日 K 上
  範圍：輸入代碼看日 K；量顯示張；加權指數沒有量，顯示「–」
  不做：畫成蠟燭圖（先用表格）、部署到本機以外

  Scenario: 看上櫃個股的日 K
    Given 收了 25 天的上櫃行情
    When 看 6488 的日 K
    Then 有 25 根，最舊的在前面

  Scenario: 看加權指數的日 K
    Given 收了 10 月的加權指數
    When 看 TAIEX 的日 K
    Then 量顯示「–」
EOF
git add -A
commit <<'EOF'
feat(stock-watch): show the daily candlesticks of a stock or the index

The first time front and back end meet, so the page stays a table
served by the standard library and reads one JSON endpoint; the
indicators of F4 to F6 will be added to the same candles. Volume is
converted to lots here because the store keeps the exchange's shares.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
EOF
