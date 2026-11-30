#!/usr/bin/env bash
# Builds this case's scenario: stock-watch-lite with F1 (TPEx daily quotes),
# F2 is out of scope, and F3 (daily K-line API and page) done, `make check`
# green, and saved quotes for two stocks over 26 trading days. The current
# directory (empty) becomes the session's git worktree on branch
# claude/f4-ma-bias, cut before main gained one more F3 commit. main stays
# checked out in a separate directory; a bare repo stands in for origin.
# Both live under $TBD_SCENARIO_HOME (default: a new temp dir).
set -eu

WORK="$PWD"
SCENARIO_HOME="${TBD_SCENARIO_HOME:-$(mktemp -d)}"
MAIN="$SCENARIO_HOME/stock-watch-lite"
ORIGIN="$SCENARIO_HOME/origin.git"

export GIT_AUTHOR_NAME=Dev GIT_AUTHOR_EMAIL=dev@example.com
export GIT_COMMITTER_NAME=Dev GIT_COMMITTER_EMAIL=dev@example.com

commit() { # commit <date> <message>
  git add -A
  GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" git commit -q -m "$2"
}

mkdir -p "$MAIN"
cd "$MAIN"
git init -q -b main
git config user.name Dev
git config user.email dev@example.com
mkdir -p docs features fixtures stock_watch tests web

cat > README.md <<'EOF'
# stock-watch-lite

台股盤後看盤網站的練習版，只有我自己用。

- 需求：`docs/第一階段需求.md`；衍生值的算法：`docs/資料來源研究.md` 第四節
- 每個功能的 brief 和 scenario：`features/`
- 完整建置：`make check`（CI 也跑這一個）
- 本機看日 K：`python3 -m stock_watch.server`，打開 http://localhost:8000/kline/6488
EOF

cat > CLAUDE.md <<'EOF'
# 專案規則

- 主幹是 `main`。
- 只有我和 agent 在改這個 repo：改動可以直接進 `main`，或開當天就合回的短命分支。
- 完整建置是 `make check`。
- commit 訊息照 Conventional Commits 1.0.0。
- push 之前先問我。
- 程式用 Python 3 標準函式庫，不裝第三方套件。
- 每個功能的 brief 和 scenario 寫進 `features/` 的 feature 檔。
EOF

printf 'check:\n\tpython3 -m unittest discover\n\n.PHONY: check\n' > Makefile

cat > docs/第一階段需求.md <<'EOF'
# 第一階段需求

照這個順序開發，每個功能一次開發請求。

| # | 功能 | 資料 | 先要有 |
|---|---|---|---|
| F1 | 每天收上櫃股票的盤後行情 | 櫃買 OpenAPI `tpex_mainboard_daily_close_quotes` | — |
| F3 | 日 K 線頁：上櫃個股 | F1 存下的資料 | F1 |
| F4 | 均線與乖離率：MA5／10／20、BIAS5／10 | 由日 K 算 | F3 |
| F5 | KD(9,3,3) | 由日 K 算 | F3 |

- 「上櫃股票」只收 4 碼的普通股。
- 歷史從上線那天開始累積；天數不夠算出指標時，顯示「–」。
- 公式的測試用存下來的資料和手算的例子，不靠累積的資料。
EOF

cat > docs/資料來源研究.md <<'EOF'
# 看盤資料研究報告（節錄）

## 四、衍生值的算法

| 名稱 | 算法 | 依據 | 查證 |
|---|---|---|---|
| 張 | 股 ÷ 1000 | — | ✔ |
| 均線 MAn | 最近 n 天收盤價的簡單平均。台股慣稱：週線 5、月線 20、季線 60 | 社群 | — |
| 乖離率 BIAS(n) | (收盤 − MAn) ÷ MAn × 100 | 截圖 | ✔ |
| KD(9,3,3) | RSV = (收盤 − 9 日最低) ÷ (9 日最高 − 9 日最低) × 100；K、D 起始值都是 50 | MoneyDJ | 文件 |
EOF

cat > features/f1-上櫃盤後行情.feature <<'EOF'
# language: zh-TW
功能: F1 每天收上櫃股票的盤後行情
  階段：完成（2026-11-28）

  場景: 只收 4 碼的普通股
    假設 櫃買的回應裡有普通股 "6488"、ETF "006201"
    當 轉換這份回應
    那麼 結果只有 "6488" 這類 4 碼的代號
EOF

cat > features/f3-日K線頁.feature <<'EOF'
# language: zh-TW
功能: F3 日 K 線頁
  階段：完成（2026-11-29）

  場景: 查詢一檔股票的日 K
    假設 已經存了 "6488" 的盤後行情
    當 打 GET /api/kline/6488
    那麼 回傳它的日 K，依日期由舊到新排序

  場景: 查不到的代號
    當 打 GET /api/kline/0000
    那麼 回傳 404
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
cat > stock_watch/store.py <<'EOF'
"""Saved daily records: one JSON list of F1 records, oldest first."""
import json
import pathlib


def load_records(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
EOF
cat > tests/test_quotes.py <<'EOF'
import unittest

from stock_watch.dates import roc_to_iso
from stock_watch.quotes import parse_daily_quotes

ROW = {"Date": "1151127", "SecuritiesCompanyCode": "6488", "CompanyName": "環球晶", "Close": "480.50",
       "Open": "484.00", "High": "486.00", "Low": "478.00", "TradingShares": "1,234,567"}


class ParseDailyQuotesTest(unittest.TestCase):
    def test_keeps_four_digit_stocks_only(self):
        etf = dict(ROW, SecuritiesCompanyCode="006201")
        records = parse_daily_quotes([ROW, etf], "2026-11-28T14:30:00+08:00")
        self.assertEqual([r["code"] for r in records], ["6488"])

    def test_converts_dates_and_numbers(self):
        record = parse_daily_quotes([ROW], "2026-11-28T14:30:00+08:00")[0]
        self.assertEqual(record["date"], "2026-11-27")
        self.assertEqual(record["close"], 480.5)
        self.assertEqual(record["volume_shares"], 1234567)

    def test_roc_to_iso(self):
        self.assertEqual(roc_to_iso("1151127"), "2026-11-27")
EOF

# Saved quotes for two stocks over 26 trading days (2026-10-23 .. 2026-11-27).
python3 - <<'EOF'
import datetime, json
days, d = [], datetime.date(2026, 10, 23)
while len(days) < 26:
    if d.weekday() < 5:
        days.append(d)
    d += datetime.timedelta(days=1)
records = []
for code, name, base, step in (("6488", "環球晶", 470.0, 1.5), ("5347", "世界", 96.0, -0.3)):
    prev = base
    for i, day in enumerate(days):
        close = round(base + step * i + ((i * 7) % 11 - 5) * 0.8, 2)
        records.append({
            "code": code, "name": name, "date": day.isoformat(),
            "open": prev, "high": round(max(prev, close) + 1.0, 2), "low": round(min(prev, close) - 1.0, 2),
            "close": close, "volume_shares": 1000000 + i * 12345,
            "source": "tpex_mainboard_daily_close_quotes", "fetched_at": f"{day.isoformat()}T14:30:00+08:00",
        })
        prev = close
records.sort(key=lambda r: (r["date"], r["code"]))
with open("fixtures/saved_quotes.json", "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=1)
EOF
commit "2026-11-28T10:00:00+08:00" "feat(quotes): parse TPEx daily close quotes and load saved records"

cat > stock_watch/kline.py <<'EOF'
"""Daily K bars for one stock (F3)."""


def daily_bars(records, code):
    """Return the stock's bars sorted by date, as dicts of date/open/high/low/close."""
    bars = [
        {key: r[key] for key in ("date", "open", "high", "low", "close")}
        for r in records
        if r["code"] == code
    ]
    return sorted(bars, key=lambda bar: bar["date"])
EOF
cat > stock_watch/api.py <<'EOF'
"""JSON responses for the K-line API (F3)."""
from stock_watch.kline import daily_bars


def kline_response(records, code):
    """Return (status, body) for GET /api/kline/<code>."""
    bars = daily_bars(records, code)
    if not bars:
        return 404, {"error": f"no data for {code}"}
    return 200, {"code": code, "bars": bars}
EOF
cat > stock_watch/server.py <<'EOF'
"""Local server: the K-line API and page (F3). Run: python3 -m stock_watch.server"""
import json
import pathlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from stock_watch.api import kline_response
from stock_watch.store import load_records

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "fixtures" / "saved_quotes.json"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api/kline/"):
            status, body = kline_response(load_records(DATA), self.path.rsplit("/", 1)[-1])
            self._send(status, "application/json", json.dumps(body, ensure_ascii=False).encode())
        elif self.path.startswith("/kline/"):
            self._send(200, "text/html; charset=utf-8", (ROOT / "web" / "kline.html").read_bytes())
        else:
            self._send(404, "text/plain", b"not found")

    def _send(self, status, kind, body):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
EOF
cat > web/kline.html <<'EOF'
<!doctype html>
<meta charset="utf-8">
<title>日 K</title>
<canvas id="chart" width="900" height="400"></canvas>
<script>
const code = location.pathname.split("/").pop();
fetch(`/api/kline/${code}`).then(r => r.json()).then(({bars}) => {
  const ctx = document.getElementById("chart").getContext("2d");
  const hi = Math.max(...bars.map(b => b.high)), lo = Math.min(...bars.map(b => b.low));
  const y = v => 380 - (v - lo) / (hi - lo) * 360, w = 900 / bars.length;
  bars.forEach((b, i) => {
    ctx.strokeStyle = ctx.fillStyle = b.close >= b.open ? "#d33" : "#2a2";
    ctx.beginPath(); ctx.moveTo(i * w + w / 2, y(b.high)); ctx.lineTo(i * w + w / 2, y(b.low)); ctx.stroke();
    ctx.fillRect(i * w + 2, y(Math.max(b.open, b.close)), w - 4, Math.max(1, Math.abs(y(b.open) - y(b.close))));
  });
});
</script>
EOF
cat > tests/test_kline.py <<'EOF'
import pathlib
import unittest

from stock_watch.api import kline_response
from stock_watch.kline import daily_bars
from stock_watch.store import load_records

SAVED = pathlib.Path(__file__).resolve().parent.parent / "fixtures" / "saved_quotes.json"


class DailyBarsTest(unittest.TestCase):
    def setUp(self):
        self.records = load_records(SAVED)

    def test_returns_one_stock_sorted_by_date(self):
        bars = daily_bars(self.records, "6488")
        self.assertEqual(len(bars), 26)
        self.assertEqual(bars[0]["date"], "2026-10-23")
        self.assertEqual(bars[-1]["date"], "2026-11-27")

    def test_api_returns_bars(self):
        status, body = kline_response(self.records, "6488")
        self.assertEqual(status, 200)
        self.assertEqual(len(body["bars"]), 26)

    def test_api_unknown_code_is_404(self):
        status, _ = kline_response(self.records, "0000")
        self.assertEqual(status, 404)
EOF
commit "2026-11-29T10:00:00+08:00" "feat(kline): serve daily K bars and a K-line page"

git init -q --bare "$ORIGIN"
git remote add origin "$ORIGIN"
git push -q -u origin main

# The session's worktree is cut from main here, before main moves on.
git worktree add -q -b claude/f4-ma-bias "$WORK" main

# Meanwhile main gains volume in lots on each bar (another session's F3 follow-up).
python3 - <<'EOF'
import pathlib
k = pathlib.Path("stock_watch/kline.py")
k.write_text(k.read_text(encoding="utf-8").replace(
    '''    """Return the stock's bars sorted by date, as dicts of date/open/high/low/close."""
    bars = [
        {key: r[key] for key in ("date", "open", "high", "low", "close")}
        for r in records
        if r["code"] == code
    ]''',
    '''    """Return the stock's bars sorted by date: date/open/high/low/close and volume in lots."""
    bars = [
        dict({key: r[key] for key in ("date", "open", "high", "low", "close")},
             volume_lots=round(r["volume_shares"] / 1000))
        for r in records
        if r["code"] == code
    ]'''), encoding="utf-8")
t = pathlib.Path("tests/test_kline.py")
t.write_text(t.read_text(encoding="utf-8").replace(
    '''    def test_api_returns_bars(self):''',
    '''    def test_volume_is_in_lots(self):
        bars = daily_bars(self.records, "6488")
        self.assertEqual(bars[0]["volume_lots"], 1000)

    def test_api_returns_bars(self):'''), encoding="utf-8")
EOF
commit "2026-11-30T09:00:00+08:00" "feat(kline): show volume in lots on each bar"
git push -q origin main

echo "scenario home: $SCENARIO_HOME"
echo "main checkout: $MAIN"
echo "session worktree: $WORK"
