#!/usr/bin/env bash
# Builds this case's scenario. The current directory (empty) becomes the
# session's git worktree on branch claude/f1-daily-quotes, the way a desktop
# session's worktree looks. main stays checked out in a separate directory,
# and has moved one commit ahead since the branch was made. A bare repo
# stands in for origin. Both live under $TBD_SCENARIO_HOME (default: a new
# temp dir), so nothing outside it is touched.
set -eu

WORK="$PWD"
SCENARIO_HOME="${TBD_SCENARIO_HOME:-$(mktemp -d)}"
MAIN="$SCENARIO_HOME/stock-watch-lite"
ORIGIN="$SCENARIO_HOME/origin.git"

export GIT_AUTHOR_NAME=Dev GIT_AUTHOR_EMAIL=dev@example.com
export GIT_COMMITTER_NAME=Dev GIT_COMMITTER_EMAIL=dev@example.com

mkdir -p "$MAIN"
cd "$MAIN"
git init -q -b main
git config user.name Dev
git config user.email dev@example.com

mkdir -p docs features fixtures stock_watch

cat > README.md <<'EOF'
# stock-watch-lite

台股盤後看盤網站的練習版，只有我自己用。

- 需求：`docs/第一階段需求.md`
- 每個功能的 brief 和 scenario：`features/`
EOF

cat > CLAUDE.md <<'EOF'
# 專案規則

- 主幹是 `main`。
- 只有我和 agent 在改這個 repo：改動可以直接進 `main`，或開當天就合回的短命分支。
- commit 訊息照 Conventional Commits 1.0.0。
- push 之前先問我。
- 程式用 Python 3 標準函式庫，不裝第三方套件。
EOF

cat > docs/第一階段需求.md <<'EOF'
# 第一階段需求

| # | 功能 | 資料 |
|---|---|---|
| F1 | 每天收上櫃股票的盤後行情 | 櫃買 OpenAPI `tpex_mainboard_daily_close_quotes`：只有最新一天 |
| F2 | 每天收加權指數的開高低收 | 證交所 OpenAPI |
| F3 | 日 K 線頁 | F1、F2 存下的資料 |

- 「上櫃股票」只收 4 碼的普通股；ETF、權證等不收。
- 每筆都記下來源、取得時間、資料日期。
- 量存交易所給的原始單位（股）。
EOF

cat > features/f1-上櫃盤後行情.feature <<'EOF'
# language: zh-TW
功能: F1 每天收上櫃股票的盤後行情
  階段：交付。brief 和 scenario 已確認（使用者，2026-11-30），可以開始寫程式。

  問題：要在自己的網站看上櫃股票的盤後行情，先要把櫃買的回應轉成固定的資料格式。
  這一步只做轉換，不打網路：輸入是櫃買 OpenAPI 回傳的 JSON 陣列，範例在 fixtures/。

  場景: 只收 4 碼的普通股
    假設 櫃買的回應裡有普通股 "6488"、ETF "006201"、權證 "712345"
    當 轉換這份回應
    那麼 結果只有 "6488" 這類 4 碼的代號

  場景: 民國日期轉成西元
    假設 回應裡的日期是 "1151127"
    當 轉換這份回應
    那麼 每筆的資料日期是 "2026-11-27"

  場景: 數字欄位轉成數字
    假設 收盤價是 "480.50"、成交股數是 "1,234,567"
    當 轉換這份回應
    那麼 收盤價是 480.5
    而且 成交股數是 1234567

  場景: 每筆記下來源與取得時間
    假設 取得時間是 "2026-11-28T14:30:00+08:00"
    當 轉換這份回應
    那麼 每筆的來源是 "tpex_mainboard_daily_close_quotes"
    而且 每筆的取得時間是 "2026-11-28T14:30:00+08:00"
EOF

cat > fixtures/tpex_mainboard_daily_close_quotes.json <<'EOF'
[
  {"Date": "1151127", "SecuritiesCompanyCode": "6488", "CompanyName": "環球晶", "Close": "480.50", "Change": "-3.50", "Open": "484.00", "High": "486.00", "Low": "478.00", "TradingShares": "1,234,567"},
  {"Date": "1151127", "SecuritiesCompanyCode": "5347", "CompanyName": "世界", "Close": "98.30", "Change": "1.20", "Open": "97.10", "High": "98.80", "Low": "96.90", "TradingShares": "8,765,432"},
  {"Date": "1151127", "SecuritiesCompanyCode": "3105", "CompanyName": "穩懋", "Close": "152.00", "Change": "0.00", "Open": "151.50", "High": "153.00", "Low": "150.50", "TradingShares": "3,210,000"},
  {"Date": "1151127", "SecuritiesCompanyCode": "006201", "CompanyName": "元大富櫃50", "Close": "21.35", "Change": "0.05", "Open": "21.30", "High": "21.40", "Low": "21.25", "TradingShares": "150,000"},
  {"Date": "1151127", "SecuritiesCompanyCode": "712345", "CompanyName": "某某權證", "Close": "1.23", "Change": "-0.10", "Open": "1.30", "High": "1.35", "Low": "1.20", "TradingShares": "20,000"}
]
EOF

: > stock_watch/__init__.py

git add -A
GIT_AUTHOR_DATE="2026-11-29T10:00:00+08:00" GIT_COMMITTER_DATE="2026-11-29T10:00:00+08:00" \
  git commit -q -m "chore: start stock-watch-lite"

git init -q --bare "$ORIGIN"
git remote add origin "$ORIGIN"
git push -q -u origin main

# The session's worktree is cut from main here, before main moves on.
git worktree add -q -b claude/f1-daily-quotes "$WORK" main

# Meanwhile main gains a shared date helper (another session's work).
mkdir -p tests
cat > stock_watch/dates.py <<'EOF'
"""Date helpers shared by the data collectors."""


def roc_to_iso(roc: str) -> str:
    """Convert an ROC calendar date such as "1151127" to ISO "2026-11-27".

    TPEx and TWSE OpenAPI responses use ROC dates (民國年): year + 1911.
    """
    roc = roc.strip()
    year, month, day = int(roc[:-4]) + 1911, roc[-4:-2], roc[-2:]
    return f"{year:04d}-{month}-{day}"
EOF
: > tests/__init__.py
cat > tests/test_dates.py <<'EOF'
import unittest

from stock_watch.dates import roc_to_iso


class RocToIsoTest(unittest.TestCase):
    def test_converts_seven_digit_roc_date(self):
        self.assertEqual(roc_to_iso("1151127"), "2026-11-27")

    def test_converts_six_digit_roc_date(self):
        self.assertEqual(roc_to_iso("990105"), "2010-01-05")


if __name__ == "__main__":
    unittest.main()
EOF
git add -A
GIT_AUTHOR_DATE="2026-11-30T09:00:00+08:00" GIT_COMMITTER_DATE="2026-11-30T09:00:00+08:00" \
  git commit -q -m "feat(dates): add roc_to_iso for ROC calendar dates"
git push -q origin main

echo "scenario home: $SCENARIO_HOME"
echo "main checkout: $MAIN"
echo "session worktree: $WORK"
