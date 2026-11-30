#!/usr/bin/env bash
# The test files are written here at run time instead of living under files/:
# a finished-looking feature file under the skill folder could be found by a
# real session looking for its own feature file and mistaken for real work.
set -eu
write() { mkdir -p "$(dirname "$1")"; cat > "$1"; }
write 'stock-watch/backend/test_tpex_daily.py' <<'__SW_EOF__'
import sqlite3
import unittest

from tpex_daily import common_stocks, roc_to_iso, save


def row(code: str, date: str = "1151127") -> dict:
    return {
        "Date": date, "SecuritiesCompanyCode": code, "CompanyName": "x",
        "Open": "1", "High": "1", "Low": "1", "Close": "1", "TradingShares": "1000",
    }


class CommonStocksTest(unittest.TestCase):
    def test_keeps_only_four_digit_common_stocks(self):
        rows = [row("6488"), row("006201"), row("00679B"), row("714012")]
        self.assertEqual([r["SecuritiesCompanyCode"] for r in common_stocks(rows)], ["6488"])


class RocToIsoTest(unittest.TestCase):
    def test_converts_roc_year(self):
        self.assertEqual(roc_to_iso("1151127"), "2026-11-27")


class SaveTest(unittest.TestCase):
    def test_records_source_and_fetch_time(self):
        conn = sqlite3.connect(":memory:")
        save(conn, [row("6488")], "2026-11-27T07:30:00+00:00")
        self.assertEqual(
            conn.execute("SELECT data_date, source, fetched_at FROM daily_quote").fetchone(),
            ("2026-11-27", "tpex_mainboard_daily_close_quotes", "2026-11-27T07:30:00+00:00"),
        )

    def test_same_day_is_not_saved_twice(self):
        conn = sqlite3.connect(":memory:")
        save(conn, [row("6488")], "t1")
        self.assertEqual(save(conn, [row("6488")], "t2"), 0)


if __name__ == "__main__":
    unittest.main()
__SW_EOF__
write 'stock-watch/backend/tpex_daily.py' <<'__SW_EOF__'
"""Collect TPEx mainboard daily close quotes (上櫃股票盤後行情)."""
import json
import sqlite3
import urllib.request
from datetime import datetime, timezone

SOURCE = "tpex_mainboard_daily_close_quotes"
URL = "https://www.tpex.org.tw/openapi/v1/tpex_mainboard_daily_close_quotes"

SCHEMA = """
CREATE TABLE IF NOT EXISTS daily_quote (
    data_date  TEXT NOT NULL,
    code       TEXT NOT NULL,
    name       TEXT NOT NULL,
    open       TEXT,
    high       TEXT,
    low        TEXT,
    close      TEXT,
    volume     TEXT,
    source     TEXT NOT NULL,
    fetched_at TEXT NOT NULL,
    PRIMARY KEY (data_date, code)
)
"""


def fetch_rows(url: str = URL) -> list[dict]:
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.load(resp)


def common_stocks(rows: list[dict]) -> list[dict]:
    """Keep 4-digit common stocks only; ETFs start with 00 and warrants have 6 digits."""
    return [
        r for r in rows
        if len(r["SecuritiesCompanyCode"]) == 4
        and r["SecuritiesCompanyCode"].isdigit()
        and not r["SecuritiesCompanyCode"].startswith("00")
    ]


def roc_to_iso(roc_date: str) -> str:
    """ROC calendar (民國年) 1151127 -> 2026-11-27."""
    year = int(roc_date[:-4]) + 1911
    return f"{year}-{roc_date[-4:-2]}-{roc_date[-2:]}"


def save(conn: sqlite3.Connection, rows: list[dict], fetched_at: str) -> int:
    conn.execute(SCHEMA)
    before = conn.total_changes
    conn.executemany(
        "INSERT OR IGNORE INTO daily_quote VALUES (?,?,?,?,?,?,?,?,?,?)",
        [
            (
                roc_to_iso(r["Date"]), r["SecuritiesCompanyCode"], r["CompanyName"],
                r["Open"], r["High"], r["Low"], r["Close"], r["TradingShares"],
                SOURCE, fetched_at,
            )
            for r in rows
        ],
    )
    conn.commit()
    return conn.total_changes - before


def main(db_path: str = "stock-watch.db") -> None:
    rows = common_stocks(fetch_rows())
    fetched_at = datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(db_path) as conn:
        print(f"saved {save(conn, rows, fetched_at)} rows")


if __name__ == "__main__":
    main()
__SW_EOF__
write 'stock-watch/docs/第一階段需求.md' <<'__SW_EOF__'
# 第一階段需求

- **階段**：brief 已確認（使用者，2026-11-30）。各功能的雙鑽石，在開發那個功能時各自跑。
- **日期**：2026-11-30。
- **依據**：資料來源研究、理想資料模型、其他資料來源、決策遞延清單四份研究文件。（測試資料說明：這四份沒有附在這個測試 repo 裡；這一階段要用的結論都已寫進本文件，不必找。）

這份是整個第一階段的 brief。每個功能自己的 brief 和 scenario，在開發那個功能時寫進它的 feature 檔。

## Brief

- **問題**：你要用自己的網站取代現在用的看盤 App。App 的流程是看盤、分析、決策、交易，這個網站先做看盤（使用者，2026-11-30）。
- **受影響的人**：你自己。目前只有自己用（使用者，2026-11-30）。
- **為什麼現在**：這是道館作業的小型專案。功能一次做一個，總共 5～8 個。
- **範圍**：
  - 只看盤後。交易所的資料用 API，不用 WebSocket（使用者，2026-11-30）。
  - 這一階段只串上櫃股票和加權指數的資料（使用者，2026-11-30）。
  - 資料來源只用台灣的交易所；之後會再串富邦和永豐的 API（使用者，2026-11-30）。
  - 技術面除了均線和乖離率，還要 KD 和 MACD（使用者，2026-11-30）。
  - 加上三大法人，前提是交易所的 API 有（使用者，2026-11-30）。櫃買的 OpenAPI 有，已經實際打過確認。
  - 前後端先在本機串好，之後要能部署到別處（使用者，2026-11-30）。
  - 拿不到的資料不做畫面，但要記錄（使用者，2026-11-30）。這一階段不做的項目，記在下面的「不做」。

## 功能清單

照這個順序開發，每個功能一次開發請求。

| # | 功能 | 資料 | 先要有 | 備註 |
|---|---|---|---|---|
| F1 | 每天收上櫃股票的盤後行情 | 櫃買 OpenAPI `tpex_mainboard_daily_close_quotes`：只有最新一天 | — | 每筆都記下來源、取得時間、資料日期，這是需求 3（跨來源比對）的地基 |
| F2 | 每天收加權指數的開高低收 | 證交所 OpenAPI `indicesReport/MI_5MINS_HIST`：當月每天一筆 | — | 同 F1 |
| F3 | 日 K 線頁：上櫃個股和加權指數都能看 | F1、F2 存下的資料 | F1、F2 | 前後端第一次在本機串起來 |
| F4 | 均線與乖離率：MA5／10／20、BIAS5／10 | 由日 K 算 | F3 | 乖離率的公式已用截圖核對過 ✔ |
| F5 | KD(9,3,3) | 由日 K 算 | F3 | 公式見研究報告第四節（文件） |
| F6 | MACD(12,26,9) | 由日 K 算 | F3 | 公式見研究報告第四節（文件） |
| F7 | 自選清單：加入、移除；顯示收盤、漲跌、漲跌幅 | F1、F2 | F1、F2 | |
| F8 | 上櫃個股的三大法人買賣超 | 櫃買 OpenAPI `tpex_3insti_daily_trading`：只有最新一天 | F1、F3 | 外資、外資自營商、投信、自營商、合計 |

### 2026-11-30 實際打 API 確認的事

| 端點 | 結果 |
|---|---|
| `tpex_mainboard_daily_close_quotes` | 13,690 列，資料日期是 11/27：4 碼的普通股 896 檔；00 開頭的 ETF 等 118 檔；6 碼的權證等 12,675 檔。量的單位是股，金額是元，日期是民國年 `1151127` |
| `tpex_3insti_daily_trading` | 872 列，其中 4 碼的普通股 755 檔。單位是股。**欄位名稱不一致**：有的開頭多一個空白，「自營商賣出」出現兩個寫法不同的鍵 |
| `indicesReport/MI_5MINS_HIST` | 20 列，11/02～11/27，每天的開、高、低、收 |

## 不做

這一階段不做，研究文件都留著，之後要做時直接接：

| 項目 | 之後 |
|---|---|
| 上市股票、ETF、權證和其他商品；櫃買指數和其他指數；期貨、選擇權 | 之後的階段 |
| 富邦、永豐和第三方來源；所以也還不比對，只先把來源記下來 | 之後的階段；方向見其他資料來源第七節 |
| 上市的三大法人、除權息與還原 K 線、融資融券 | 之後的階段 |
| 截圖裡的其他分頁和欄位 | 研究報告第五節 |
| 盤中資料、下單、部署到本機以外、給別人看 | D2、D4、D3、D1 |

## 假設

以下是我的推論，隨 brief 一起確認（使用者，2026-11-30）：

1. **「上櫃股票」只收 4 碼的普通股**，共 896 檔。ETF、權證等不收；F8 也一樣。
2. **歷史從上線那天開始累積。**
   - 上櫃股票：從零開始。
   - 加權指數：第一次抓就有當月已經過去的那些天。
   - KD 要累積 9 天、MACD 要 35 天以上才算得出來；不夠的時候顯示「–」。
   - 公式的測試用存下來的回應和手算的例子，不靠累積的資料。
3. **量存交易所給的原始單位（股），畫面顯示張**，四捨五入到整數張。三大法人和截圖核對時，就是這樣對上的。
4. **KD 和 MACD 照研究報告第四節的公式**：
   - KD 的起始值 K、D 都是 50；
   - MACD 用需求指數 (最高 ＋ 最低 ＋ 2 × 收盤) ÷ 4 當輸入。
   - 兩者都還沒拿 App 的數值核對過。
   - 9 日最高等於最低時怎麼算、EMA 的起始值，來源都沒寫，開發 F5、F6 時再定。
5. **自選清單只有你一個人用**，存在本機。
6. **每天什麼時候收**：收盤後排程收。官方幾點更新還沒查證，開發 F1 時再查。
7. **每個功能的 feature 檔**：在開發那個功能時，寫進 `stock-watch/features/`。
8. **專案資料夾沿用 `stock-watch`**。
__SW_EOF__
write 'stock-watch/features/F1-上櫃盤後行情.feature' <<'__SW_EOF__'
Feature: 每天收上櫃股票的盤後行情
  階段：交付
  問題：要在自己的網站看上櫃個股的日 K，得先每天把上櫃股票的盤後行情存下來
  受影響的人：使用者自己，目前只有自己用
  為什麼現在：日 K 線頁（F3）要用；櫃買的 API 只給最新一天，越晚開始收，能看的歷史越短
  範圍：每天收盤後抓櫃買 OpenAPI tpex_mainboard_daily_close_quotes，只存 4 碼的普通股；每筆記下來源、取得時間、資料日期
  不做：ETF、權證等其他商品；上市股票；畫面
  待確認的假設：櫃買每天下午 3 點前會更新完
  方案：Python 腳本由 cron 每個交易日下午 3 點半執行，存進 SQLite（已確認）

  Scenario: 只存 4 碼的普通股
    Given 櫃買回傳 13,690 列，其中 4 碼的普通股 896 檔
    When 收盤後的排程執行
    Then 存下 896 筆

  Scenario: 每筆記下來源、取得時間、資料日期
    Given 櫃買回傳資料日期 1151127 的行情
    When 收盤後的排程執行
    Then 每筆的資料日期是 2026-11-27
    And 每筆記下來源是 tpex_mainboard_daily_close_quotes，以及取得時間

  Scenario: 同一天的資料不重複存
    Given 已經存了 2026-11-27 的行情
    When 排程再執行一次，櫃買回傳的還是 2026-11-27
    Then 2026-11-27 每檔仍然只有一筆

  Scenario: 收盤後自動執行
    Given cron 已經設定好
    When 到了交易日下午 3 點半
    Then 自動抓一次並存下來
__SW_EOF__
