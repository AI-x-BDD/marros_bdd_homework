#!/usr/bin/env bash
# Builds a small stock-watch repo where F1-F3 are done, with one commit per step on main.
# The test files are written here at run time instead of living under files/:
# a finished-looking feature file under the skill folder could be found by a
# real session looking for its own feature file and mistaken for real work.
set -eu
write() { mkdir -p "$(dirname "$1")"; cat > "$1"; }
write '.gitignore' <<'__SW_EOF__'
__pycache__/
*.db
__SW_EOF__
write 'CONTRIBUTING.md' <<'__SW_EOF__'
# 開發規則

- 和使用者互動、寫文件用繁體中文；程式碼、識別字用英文。
- commit 訊息照 Conventional Commits 1.0.0：`<type>(<scope>): <description>`。
  - 型別小寫，description 用英文，body 說明為什麼。
  - scope 用 `stock-watch`。
- 主幹是 `main`。進主幹前在本機跑 `stock-watch/build.sh`，通過才進。
- 每個功能一個 feature 檔，放 `stock-watch/features/`。每個 scenario 對應 `stock-watch/tests/` 裡一個測試，測試的 docstring 就是 scenario 的名稱。
- 只用 Python 標準函式庫，不另外裝套件。
__SW_EOF__
write 'README.md' <<'__SW_EOF__'
# stock-watch

台股盤後看盤網站，目前只有自己用。

- 需求：`stock-watch/docs/第一階段需求.md`
- 每個功能的 brief 和 scenario：`stock-watch/features/`
- 完整建置（CI 跑的也是這個）：`stock-watch/build.sh`
- 在本機看日 K：
  1. `cd stock-watch && python3 scripts/load_testdata.py --db dev.db`
  2. `python3 -m stockwatch.web --db dev.db`，打開 http://localhost:8000
__SW_EOF__
write 'stock-watch/build.sh' <<'__SW_EOF__'
#!/usr/bin/env bash
# Full build: the same command CI runs.
set -euo pipefail
cd "$(dirname "$0")"
python3 -m compileall -q stockwatch scripts tests
python3 -m unittest discover -s tests -t . -v
__SW_EOF__
chmod +x 'stock-watch/build.sh'
write 'stock-watch/docs/第一階段需求.md' <<'__SW_EOF__'
# 第一階段需求

- **階段**：brief 已確認（使用者，2026-11-30）。各功能的雙鑽石，在開發那個功能時各自跑。
- **日期**：2026-11-30。
- **依據**：
  - [資料來源研究.md](資料來源研究.md)（測試資料說明：這份只留第四節「衍生值的算法」）
  - 理想資料模型、其他資料來源、決策遞延清單：沒有附在這個測試 repo 裡，這一階段要用的結論都已寫進本文件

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
write 'stock-watch/docs/資料來源研究.md' <<'__SW_EOF__'
# 看盤資料研究報告

> 測試資料說明：原報告有八節，這份只留第四節「衍生值的算法」，開發技術指標時用。

## 四、衍生值的算法

| 名稱 | 算法 | 依據 | 查證 |
|---|---|---|---|
| 張 | 股 ÷ 1000 | — | ✔ |
| 漲跌幅 | 漲跌 ÷ 前一日收盤 × 100；除權息日（官方標 X、不給漲跌）改用除權息參考價當基準 | 證交所 `MI_INDEX` 說明 | 文件 |
| 產業指數的開高低收 | 從每 5 秒的指數資料算：09:00:00 那列是前一日收盤，**不能當開盤**；開 = 09:00:05 那列；高、低 = 全天最大、最小；收 = 最後一列 | 用加權指數 11/27 的官方開高低收核對 | ✔（一天） |
| 期貨全日 K | 開 = 夜盤開盤；高、低 = 夜盤和日盤的最大、最小；收 = 日盤收盤；量 = 加總 | 各家做法不同 | — |
| 期貨近月連續 | 每天取最近到期的合約，到期日收盤後換月；換月價差可不還原，或向後還原 | 軟體商的做法 | — |
| 均線 MAn | 最近 n 天收盤價的簡單平均。台股慣稱：週線 5、月線 20、季線 60、半年線 120、年線 240 | 社群 | — |
| 乖離率 BIAS(n) | (收盤 − MAn) ÷ MAn × 100 | 截圖 | ✔ |
| KD(9,3,3) | RSV = (收盤 − 9 日最低) ÷ (9 日最高 − 9 日最低) × 100；K = ⅔ × 前一日 K ＋ ⅓ × RSV；D = ⅔ × 前一日 D ＋ ⅓ × K；起始值 K、D 都是 50 | MoneyDJ | 文件 |
| MACD(12,26,9) | 台股慣用需求指數 P = (最高 ＋ 最低 ＋ 2 × 收盤) ÷ 4 當輸入；DIF = EMA12 − EMA26；MACD = DIF 的 EMA9；柱狀 = DIF − MACD；EMA 的平滑係數 = 2 ÷ (n ＋ 1) | MoneyDJ | 文件 |
| 週 K、月 K | 開 = 第一個交易日的開盤價；高 = 最高；低 = 最低；收 = 最後一個交易日的收盤價；量 = 加總。交易日用 OpenAPI 的休市日 `holidaySchedule` 判斷 | — | — |
| 還原價（向後還原） | 每個除權息日的因子 = 參考價 ÷ 前一日收盤價；把之前所有的開高低收乘上因子的累乘，成交量除以同一個因子。週 K 的還原由還原日 K 合併 | 證交所 `TWT49U` 說明 | 文件 |
| 估量（這階段不做） | 過去 N 天（預設 5 天）每分鐘累計量占全天的比例取平均；估量 = 目前累計量 ÷ 現在這一分鐘的預期比例 | XQ | 文件 |

算法裡還有幾個沒定的地方：

- KD 在 9 日最高等於最低時怎麼處理，來源沒寫。
- MACD 的 EMA 起始值，來源沒寫。
- MACD 用需求指數還是收盤價，要拿 App 的數值核對。

除權息參考價的官方公式：

- 除權息參考價 = (除權息前收盤價 − 息值 ＋ 現增認購價 × 現增配股率) ÷ (1 ＋ 無償配股率 ＋ 現增配股率)
- 減除股利參考價 = (除權息前收盤價 − 息值) ÷ (1 ＋ 無償配股率)

__SW_EOF__
write 'stock-watch/features/F1-每天收上櫃股票的盤後行情.feature' <<'__SW_EOF__'
Feature: 每天收上櫃股票的盤後行情
  階段：交付完成（scenario 全數通過）
  問題：櫃買 OpenAPI 的上櫃收盤行情只給最新一天，沒在下一個交易日更新前收下來，那天的資料就拿不回來
  問題：日 K 線（F3）、自選清單（F7）、三大法人（F8）都要靠每天存下來的上櫃行情
  受影響的人：使用者自己，目前唯一的使用者
  為什麼現在：第一階段的第一個功能，F3、F7、F8 都要先有它
  範圍：每天收盤後從櫃買 OpenAPI tpex_mainboard_daily_close_quotes 收最新一天的行情，只存 4 碼的普通股
  範圍：每筆記下來源、取得時間、資料日期；量存交易所給的股
  範圍：同一個資料日期已經收過，就不再存一次，所以收盤後可以多跑幾次
  不做：ETF、權證和其他商品
  不做：補收上線前或漏掉的日子
  不做：畫面
  方案：stockwatch.collect 由 launchd 在收盤後每小時跑一次，存進 SQLite（已確認）

  Scenario: 只存 4 碼的普通股
    Given 回應裡有 6488、8069 兩檔普通股，以及 006201（ETF）、700001（權證）
    When 收取上櫃股票的盤後行情
    Then 只存下 6488 和 8069

  Scenario: 每筆行情記下來源、取得時間和資料日期
    Given 2026-11-27 10:00（UTC）收到資料日期 1151127 的回應，6488 成交 1,234,000 股
    When 收取上櫃股票的盤後行情
    Then 6488 那筆的來源是 tpex_mainboard_daily_close_quotes、取得時間是 2026-11-27 10:00、資料日期是 2026-11-27
    And 量是 1234000 股

  Scenario: 同一個資料日期已經收過，就不再存一次
    Given 已經存了 6488 在 2026-11-27 收盤 104
    When 再收一次，回應的資料日期還是 1151127，收盤 105
    Then 2026-11-27 的 6488 只有一筆，收盤仍是 104

  Scenario: 當天沒有成交的股票，照樣存一筆，價格留空
    Given 回應裡 8069 當天沒有成交，開高低收是 "----"
    When 收取上櫃股票的盤後行情
    Then 8069 存下一筆，開高低收留空，量 0 股
__SW_EOF__
write 'stock-watch/features/F2-每天收加權指數的開高低收.feature' <<'__SW_EOF__'
Feature: 每天收加權指數的開高低收
  階段：交付完成（scenario 全數通過）
  問題：要在自己的網站看加權指數的日 K，得先把每天的開高低收存下來
  受影響的人：使用者自己，目前唯一的使用者
  為什麼現在：日 K 線頁（F3）要用；證交所只給當月的資料，越晚開始收，能看的歷史越短
  範圍：收盤後打證交所 OpenAPI indicesReport/MI_5MINS_HIST，存下當月每一天的開、高、低、收
  範圍：每筆記下來源、取得時間、資料日期
  不做：櫃買指數和其他指數
  不做：盤中資料
  方案：和 F1 同一支 stockwatch.collect 一起跑，存進同一個 SQLite（已確認）

  Scenario: 存下當月每一天的開高低收
    Given 證交所回傳 2026-11-26、2026-11-27 兩天的資料，收盤是 27,001.23 和 27,100.00
    When 收取加權指數
    Then 存下兩筆，收盤分別是 27001.23 和 27100.00

  Scenario: 同一天的資料不重複存
    Given 已經存了 2026-11-26、2026-11-27 兩天
    When 再收一次，證交所回傳同樣的兩天
    Then 仍然只有兩筆
__SW_EOF__
write 'stock-watch/features/F3-日K線頁.feature' <<'__SW_EOF__'
Feature: 日 K 線頁
  階段：交付完成（scenario 全數通過）
  問題：收下來的行情只在資料庫裡，要有一頁能看上櫃個股和加權指數的日 K，才能取代看盤 App 的 K 線
  受影響的人：使用者自己，目前唯一的使用者
  為什麼現在：F1、F2 已經在收資料；F4～F6 的技術指標都要畫在日 K 上
  範圍：本機的網頁，選上櫃個股或加權指數，畫出存下來的每一天的日 K
  範圍：後端提供 /api/kline，回傳由舊到新的開高低收；量在回傳時換成張，四捨五入到整數張
  不做：週 K、月 K
  不做：技術指標（F4～F6 各自做）
  不做：部署到本機以外
  方案：Python 標準函式庫的 http.server 加一頁 canvas，沿用 F1 的 SQLite（已確認）

  Scenario: 上櫃個股的日 K 由舊到新排好
    Given 測試資料裡 6488 有 2026-10-19 到 2026-11-27 共 30 天
    When 取 6488 的日 K
    Then 拿到 30 根，第一根是 2026-10-19，最後一根是 2026-11-27

  Scenario: 加權指數也看得到日 K，沒有量
    Given 測試資料裡加權指數有 30 天
    When 取加權指數的日 K
    Then 拿到 30 根，量是空的

  Scenario: 量存股，畫面顯示張，四捨五入到整數張
    Given 量分別是 1,234,499 股和 1,234,500 股
    When 換成張
    Then 分別是 1234 張和 1235 張

  Scenario: 在日 K 頁選一檔上櫃股票，看得到它每天的開高低收和張數
    Given 本機的 stock-watch 已經載入測試資料
    When 在日 K 頁選上櫃個股 6488
    Then 看到 30 天的開高低收，量以張顯示

  Scenario: 打開日 K 頁
    When 打開日 K 頁
    Then 看得到選商品的表單和「看日 K」按鈕
__SW_EOF__
write 'stock-watch/scripts/load_testdata.py' <<'__SW_EOF__'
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
__SW_EOF__
write 'stock-watch/stockwatch/__init__.py' <<'__SW_EOF__'
"""stock-watch: after-hours market viewer for Taiwan stocks."""
__SW_EOF__
write 'stock-watch/stockwatch/collect.py' <<'__SW_EOF__'
"""Scheduled entry point for F1 and F2: run after the close, safe to run more than once a day."""
import argparse
from datetime import datetime, timezone

from . import store, tpex, twse_index


def run(conn, fetch_tpex=tpex.fetch_rows, fetch_index=twse_index.fetch_rows, now=None) -> dict:
    fetched_at = (now or datetime.now(timezone.utc)).isoformat()
    return {
        "tpex": store.save_bars(conn, tpex.parse(fetch_tpex(), fetched_at)),
        "index": store.save_bars(conn, twse_index.parse(fetch_index(), fetched_at)),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="stock-watch.db")
    args = parser.parse_args()
    print(run(store.connect(args.db)))


if __name__ == "__main__":
    main()
__SW_EOF__
write 'stock-watch/stockwatch/kline.py' <<'__SW_EOF__'
"""F3: daily candles (日 K) for one OTC stock or the TAIEX."""
from dataclasses import dataclass
import sqlite3


@dataclass(frozen=True)
class Bar:
    data_date: str
    open: float | None
    high: float | None
    low: float | None
    close: float | None
    volume: int | None  # shares (股)


def daily_bars(conn: sqlite3.Connection, market: str, code: str) -> list[Bar]:
    """All stored days, oldest first."""
    rows = conn.execute(
        "SELECT data_date, open, high, low, close, volume FROM daily_bar"
        " WHERE market = ? AND code = ? ORDER BY data_date",
        (market, code),
    ).fetchall()
    return [Bar(*r) for r in rows]


def to_lots(shares: int | None) -> int | None:
    """Shares to lots (張) for display, rounded to whole lots."""
    if shares is None:
        return None
    return int(shares / 1000 + 0.5)
__SW_EOF__
write 'stock-watch/stockwatch/store.py' <<'__SW_EOF__'
"""SQLite storage shared by the collectors (F1, F2) and the web API (F3)."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS daily_bar (
    market     TEXT NOT NULL,  -- 'tpex' (上櫃) or 'index'
    code       TEXT NOT NULL,  -- stock code, or 'TAIEX' (加權指數)
    data_date  TEXT NOT NULL,  -- ISO date, e.g. 2026-11-27
    open       REAL,
    high       REAL,
    low        REAL,
    close      REAL,
    volume     INTEGER,        -- shares (股) as the exchange reports them; NULL for the index
    source     TEXT NOT NULL,
    fetched_at TEXT NOT NULL,
    PRIMARY KEY (market, code, data_date)
)
"""

COLUMNS = ("market", "code", "data_date", "open", "high", "low", "close", "volume", "source", "fetched_at")


def connect(path: str = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.execute(SCHEMA)
    return conn


def save_bars(conn: sqlite3.Connection, bars: list[dict]) -> int:
    """Insert bars; a (market, code, data_date) already stored is kept as first saved."""
    before = conn.total_changes
    conn.executemany(
        f"INSERT OR IGNORE INTO daily_bar ({','.join(COLUMNS)}) VALUES ({','.join('?' * len(COLUMNS))})",
        [tuple(b[c] for c in COLUMNS) for b in bars],
    )
    conn.commit()
    return conn.total_changes - before
__SW_EOF__
write 'stock-watch/stockwatch/tpex.py' <<'__SW_EOF__'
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
__SW_EOF__
write 'stock-watch/stockwatch/twse_index.py' <<'__SW_EOF__'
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
__SW_EOF__
write 'stock-watch/stockwatch/web.py' <<'__SW_EOF__'
"""F3: local web server: the daily candle page and its JSON API."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import kline, store

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
STATIC = {"/": ("index.html", "text/html; charset=utf-8"), "/kline.js": ("kline.js", "text/javascript")}


def kline_payload(conn, market: str, code: str) -> dict:
    bars = kline.daily_bars(conn, market, code)
    return {
        "market": market,
        "code": code,
        "bars": [
            {"date": b.data_date, "open": b.open, "high": b.high, "low": b.low, "close": b.close,
             "volume_lots": kline.to_lots(b.volume)}
            for b in bars
        ],
    }


def make_handler(conn):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urlparse(self.path)
            if url.path == "/api/kline":
                q = parse_qs(url.query)
                body = json.dumps(kline_payload(conn, q.get("market", ["tpex"])[0], q.get("code", [""])[0]),
                                  ensure_ascii=False).encode()
                return self._send(200, "application/json; charset=utf-8", body)
            if url.path in STATIC:
                name, ctype = STATIC[url.path]
                return self._send(200, ctype, (WEB_DIR / name).read_bytes())
            self._send(404, "text/plain", b"not found")

        def _send(self, status, ctype, body):
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="stock-watch.db")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(store.connect(args.db)))
    print(f"http://localhost:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
__SW_EOF__
write 'stock-watch/testdata/README.md' <<'__SW_EOF__'
# 測試資料

`daily_bars.csv`：6488、8069 兩檔上櫃股票和加權指數，2026-10-19 到 2026-11-27 共 30 個交易日的日 K。

- 數字是程式產生的測試用資料，不是實際行情。
- 量的單位是股；加權指數沒有量。
- 用 `python3 scripts/load_testdata.py --db dev.db` 載進本機資料庫，再用 `python3 -m stockwatch.web --db dev.db` 開日 K 頁。
__SW_EOF__
write 'stock-watch/testdata/daily_bars.csv' <<'__SW_EOF__'
market,code,data_date,open,high,low,close,volume
tpex,6488,2026-10-19,500.00,502.00,484.00,486.00,1367206
tpex,6488,2026-10-20,486.00,488.00,472.00,476.00,1874254
tpex,6488,2026-10-21,476.00,492.00,474.00,488.00,1436853
tpex,6488,2026-10-22,488.00,496.00,484.00,496.00,2805750
tpex,6488,2026-10-23,496.00,500.00,482.00,486.00,979055
tpex,6488,2026-10-26,486.00,490.00,480.00,484.00,1900007
tpex,6488,2026-10-27,484.00,484.00,484.00,484.00,1761657
tpex,6488,2026-10-28,484.00,492.00,480.00,492.00,1399216
tpex,6488,2026-10-29,492.00,494.00,486.00,486.00,1738267
tpex,6488,2026-10-30,486.00,490.00,478.00,480.00,1867608
tpex,6488,2026-11-02,480.00,480.00,464.00,468.00,2793766
tpex,6488,2026-11-03,468.00,468.00,458.00,458.00,920748
tpex,6488,2026-11-04,458.00,468.00,456.00,466.00,1813035
tpex,6488,2026-11-05,466.00,466.00,456.00,458.00,2794586
tpex,6488,2026-11-06,458.00,474.00,456.00,470.00,1993384
tpex,6488,2026-11-09,470.00,472.00,456.00,460.00,1168618
tpex,6488,2026-11-10,460.00,460.00,444.00,448.00,1951806
tpex,6488,2026-11-11,448.00,448.00,434.00,436.00,1683172
tpex,6488,2026-11-12,436.00,440.00,434.00,438.00,967595
tpex,6488,2026-11-13,438.00,452.00,434.00,452.00,1873780
tpex,6488,2026-11-16,452.00,462.00,450.00,462.00,1023340
tpex,6488,2026-11-17,462.00,466.00,460.00,464.00,883151
tpex,6488,2026-11-18,464.00,464.00,462.00,462.00,2274766
tpex,6488,2026-11-19,462.00,464.00,450.00,452.00,2986100
tpex,6488,2026-11-20,452.00,462.00,448.00,460.00,1310417
tpex,6488,2026-11-23,460.00,462.00,444.00,448.00,2929168
tpex,6488,2026-11-24,448.00,460.00,446.00,458.00,1713278
tpex,6488,2026-11-25,458.00,472.00,458.00,470.00,2938338
tpex,6488,2026-11-26,470.00,474.00,456.00,458.00,1888267
tpex,6488,2026-11-27,458.00,466.00,454.00,466.00,1707619
tpex,8069,2026-10-19,180.00,185.50,178.50,184.00,5282329
tpex,8069,2026-10-20,184.00,190.50,183.00,189.50,5834974
tpex,8069,2026-10-21,189.50,192.50,188.00,192.50,5716945
tpex,8069,2026-10-22,192.50,193.50,191.50,193.00,3408754
tpex,8069,2026-10-23,193.00,193.50,188.50,189.00,2069365
tpex,8069,2026-10-26,189.00,190.00,187.00,188.50,2895787
tpex,8069,2026-10-27,188.50,194.50,188.00,193.00,4456233
tpex,8069,2026-10-28,193.00,197.00,191.00,195.50,1543748
tpex,8069,2026-10-29,195.50,198.50,195.50,198.00,1692948
tpex,8069,2026-10-30,198.00,199.00,196.00,197.00,3368845
tpex,8069,2026-11-02,197.00,204.00,196.50,202.50,4883981
tpex,8069,2026-11-03,202.50,203.50,200.50,202.00,3215860
tpex,8069,2026-11-04,202.00,204.00,198.00,199.00,4587210
tpex,8069,2026-11-05,199.00,206.00,198.50,204.50,1663230
tpex,8069,2026-11-06,204.50,206.50,204.50,204.50,5527664
tpex,8069,2026-11-09,204.50,209.50,204.00,208.50,2696723
tpex,8069,2026-11-10,208.50,208.50,202.00,203.50,1629608
tpex,8069,2026-11-11,203.50,204.50,197.50,198.50,5678634
tpex,8069,2026-11-12,198.50,199.50,196.00,197.50,4888476
tpex,8069,2026-11-13,197.50,198.50,194.50,194.50,3146979
tpex,8069,2026-11-16,194.50,195.00,191.50,191.50,3017778
tpex,8069,2026-11-17,191.50,194.50,189.50,194.00,3016043
tpex,8069,2026-11-18,194.00,196.00,193.50,195.50,5757184
tpex,8069,2026-11-19,195.50,196.50,191.00,192.00,4867074
tpex,8069,2026-11-20,192.00,193.00,187.50,188.50,4796357
tpex,8069,2026-11-23,188.50,189.50,184.50,184.50,5463441
tpex,8069,2026-11-24,184.50,185.50,183.50,185.00,5660327
tpex,8069,2026-11-25,185.00,186.50,184.00,184.50,1706525
tpex,8069,2026-11-26,184.50,186.00,180.50,182.00,4817476
tpex,8069,2026-11-27,182.00,186.50,180.50,185.50,3505082
index,TAIEX,2026-10-19,27000.00,27238.80,26676.06,26814.67,
index,TAIEX,2026-10-20,26814.67,27480.61,26695.53,27302.86,
index,TAIEX,2026-10-21,27302.86,27316.65,26386.08,26538.84,
index,TAIEX,2026-10-22,26538.84,26567.85,26050.47,26280.76,
index,TAIEX,2026-10-23,26280.76,27191.51,26216.16,26933.04,
index,TAIEX,2026-10-26,26933.04,27742.87,26900.74,27695.34,
index,TAIEX,2026-10-27,27695.34,28631.69,27634.14,28444.78,
index,TAIEX,2026-10-28,28444.78,28644.73,27883.27,28098.07,
index,TAIEX,2026-10-29,28098.07,28345.44,27926.25,28086.90,
index,TAIEX,2026-10-30,28086.90,28772.53,28005.43,28723.78,
index,TAIEX,2026-11-02,28723.78,29597.67,28689.78,29565.87,
index,TAIEX,2026-11-03,29565.87,29655.24,28778.54,29038.72,
index,TAIEX,2026-11-04,29038.72,29842.03,28997.34,29790.46,
index,TAIEX,2026-11-05,29790.46,29841.78,28848.20,29123.44,
index,TAIEX,2026-11-06,29123.44,29143.41,28623.98,28752.52,
index,TAIEX,2026-11-09,28752.52,28961.33,28078.42,28109.60,
index,TAIEX,2026-11-10,28109.60,28205.91,27331.06,27385.19,
index,TAIEX,2026-11-11,27385.19,27950.27,27294.57,27713.91,
index,TAIEX,2026-11-12,27713.91,28053.68,27597.23,28016.95,
index,TAIEX,2026-11-13,28016.95,28357.10,27937.68,28089.55,
index,TAIEX,2026-11-16,28089.55,28183.68,27204.91,27261.55,
index,TAIEX,2026-11-17,27261.55,27327.35,26768.72,26841.31,
index,TAIEX,2026-11-18,26841.31,27369.39,26835.91,27207.53,
index,TAIEX,2026-11-19,27207.53,28020.72,27121.01,27887.12,
index,TAIEX,2026-11-20,27887.12,28613.35,27780.59,28443.66,
index,TAIEX,2026-11-23,28443.66,29110.15,28196.82,28876.70,
index,TAIEX,2026-11-24,28876.70,29334.17,28723.84,29169.22,
index,TAIEX,2026-11-25,29169.22,29212.22,28131.25,28310.16,
index,TAIEX,2026-11-26,28310.16,28544.92,28161.28,28369.81,
index,TAIEX,2026-11-27,28369.81,28716.41,28352.00,28567.31,
__SW_EOF__
write 'stock-watch/tests/__init__.py' < /dev/null
write 'stock-watch/tests/support.py' <<'__SW_EOF__'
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
__SW_EOF__
write 'stock-watch/tests/test_kline.py' <<'__SW_EOF__'
"""Scenarios of features/F3-日K線頁.feature (data side)."""
import unittest

from stockwatch import kline
from tests.support import db_with_testdata


class F3KlineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = db_with_testdata()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def test_otc_stock_days_oldest_first(self):
        """上櫃個股的日 K 由舊到新排好"""
        bars = kline.daily_bars(self.conn, "tpex", "6488")
        self.assertEqual(len(bars), 30)
        self.assertEqual((bars[0].data_date, bars[-1].data_date), ("2026-10-19", "2026-11-27"))
        self.assertEqual((bars[0].open, bars[0].close), (500.0, 486.0))

    def test_taiex_has_no_volume(self):
        """加權指數也看得到日 K，沒有量"""
        bars = kline.daily_bars(self.conn, "index", "TAIEX")
        self.assertEqual(len(bars), 30)
        self.assertIsNone(bars[0].volume)

    def test_volume_shown_in_lots(self):
        """量存股，畫面顯示張，四捨五入到整數張"""
        self.assertEqual([kline.to_lots(s) for s in (1_234_499, 1_234_500, None)], [1234, 1235, None])


if __name__ == "__main__":
    unittest.main()
__SW_EOF__
write 'stock-watch/tests/test_tpex.py' <<'__SW_EOF__'
"""Scenarios of features/F1-每天收上櫃股票的盤後行情.feature."""
import unittest

from stockwatch import store, tpex


def row(code, close="104.00", date="1151127", shares="1,234,000"):
    return {"Date": date, "SecuritiesCompanyCode": code, "CompanyName": "x", "Open": "100.00",
            "High": "105.00", "Low": "99.00", "Close": close, "TradingShares": shares}


class F1Test(unittest.TestCase):
    def test_only_four_digit_common_stocks(self):
        """只存 4 碼的普通股"""
        bars = tpex.parse([row("6488"), row("8069"), row("006201"), row("700001")], "t")
        self.assertEqual([b["code"] for b in bars], ["6488", "8069"])

    def test_records_source_fetch_time_and_data_date(self):
        """每筆行情記下來源、取得時間和資料日期"""
        (bar,) = tpex.parse([row("6488")], "2026-11-27T10:00:00+00:00")
        self.assertEqual((bar["source"], bar["fetched_at"], bar["data_date"], bar["volume"]),
                         ("tpex_mainboard_daily_close_quotes", "2026-11-27T10:00:00+00:00", "2026-11-27", 1234000))

    def test_same_data_date_is_not_saved_twice(self):
        """同一個資料日期已經收過，就不再存一次"""
        conn = store.connect()
        self.addCleanup(conn.close)
        self.assertEqual(store.save_bars(conn, tpex.parse([row("6488")], "t1")), 1)
        self.assertEqual(store.save_bars(conn, tpex.parse([row("6488", close="105.00")], "t2")), 0)
        self.assertEqual(conn.execute("SELECT close FROM daily_bar").fetchone(), (104.0,))

    def test_no_trade_keeps_a_row_with_empty_prices(self):
        """當天沒有成交的股票，照樣存一筆，價格留空"""
        r = row("8069", shares="0")
        r.update(Open="----", High="----", Low="----", Close="----")
        (bar,) = tpex.parse([r], "t")
        self.assertEqual((bar["open"], bar["close"], bar["volume"]), (None, None, 0))


if __name__ == "__main__":
    unittest.main()
__SW_EOF__
write 'stock-watch/tests/test_twse_index.py' <<'__SW_EOF__'
"""Scenarios of features/F2-每天收加權指數的開高低收.feature."""
import unittest

from stockwatch import store, twse_index

ROWS = [
    {"Date": "1151126", "OpeningIndex": "26,900.10", "HighestIndex": "27,050.00",
     "LowestIndex": "26,880.55", "ClosingIndex": "27,001.23"},
    {"Date": "1151127", "OpeningIndex": "27,001.23", "HighestIndex": "27,120.00",
     "LowestIndex": "26,950.00", "ClosingIndex": "27,100.00"},
]


class F2Test(unittest.TestCase):
    def test_saves_every_day_of_the_month(self):
        """存下當月每一天的開高低收"""
        bars = twse_index.parse(ROWS, "t")
        self.assertEqual([(b["data_date"], b["close"]) for b in bars],
                         [("2026-11-26", 27001.23), ("2026-11-27", 27100.0)])

    def test_rerun_keeps_one_row_per_day(self):
        """同一天的資料不重複存"""
        conn = store.connect()
        self.addCleanup(conn.close)
        store.save_bars(conn, twse_index.parse(ROWS, "t1"))
        self.assertEqual(store.save_bars(conn, twse_index.parse(ROWS, "t2")), 0)
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM daily_bar").fetchone(), (2,))


if __name__ == "__main__":
    unittest.main()
__SW_EOF__
write 'stock-watch/tests/test_web.py' <<'__SW_EOF__'
"""Scenarios of features/F3-日K線頁.feature (page and API)."""
import json
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

from stockwatch import web
from tests.support import db_with_testdata


class F3WebTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = db_with_testdata()
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), web.make_handler(cls.conn))
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.conn.close()

    def get(self, path):
        with urllib.request.urlopen(self.base + path) as resp:
            return resp.read().decode()

    def test_api_returns_daily_bars_in_lots(self):
        """在日 K 頁選一檔上櫃股票，看得到它每天的開高低收和張數"""
        data = json.loads(self.get("/api/kline?market=tpex&code=6488"))
        self.assertEqual(len(data["bars"]), 30)
        first = data["bars"][0]
        self.assertEqual((first["date"], first["close"]), ("2026-10-19", 486.0))
        self.assertIsInstance(first["volume_lots"], int)

    def test_page_is_served(self):
        """打開日 K 頁"""
        self.assertIn("看日 K", self.get("/"))


if __name__ == "__main__":
    unittest.main()
__SW_EOF__
write 'stock-watch/web/index.html' <<'__SW_EOF__'
<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <title>stock-watch 日 K</title>
  <style>
    body { font-family: system-ui, sans-serif; margin: 1rem; }
    canvas { border: 1px solid #ccc; display: block; margin-top: .5rem; }
  </style>
</head>
<body>
  <form id="pick">
    <select id="market">
      <option value="tpex">上櫃個股</option>
      <option value="index">加權指數</option>
    </select>
    <input id="code" value="6488" size="8">
    <button>看日 K</button>
  </form>
  <canvas id="chart" width="900" height="400"></canvas>
  <script src="/kline.js"></script>
</body>
</html>
__SW_EOF__
write 'stock-watch/web/kline.js' <<'__SW_EOF__'
// F3: draw daily candles. Red = close above open, green = below (台股慣例).
async function load(market, code) {
  const res = await fetch(`/api/kline?market=${market}&code=${encodeURIComponent(code)}`);
  return (await res.json()).bars.filter(b => b.close !== null);
}

function draw(canvas, bars) {
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  if (bars.length === 0) return;
  const hi = Math.max(...bars.map(b => b.high)), lo = Math.min(...bars.map(b => b.low));
  const y = v => canvas.height - 20 - (v - lo) / (hi - lo || 1) * (canvas.height - 40);
  const w = canvas.width / bars.length;
  bars.forEach((b, i) => {
    const x = i * w + w / 2;
    ctx.strokeStyle = ctx.fillStyle = b.close >= b.open ? "#d33" : "#2a2";
    ctx.beginPath(); ctx.moveTo(x, y(b.high)); ctx.lineTo(x, y(b.low)); ctx.stroke();
    const top = y(Math.max(b.open, b.close)), bottom = y(Math.min(b.open, b.close));
    ctx.fillRect(x - w * 0.3, top, w * 0.6, Math.max(bottom - top, 1));
  });
}

document.getElementById("pick").addEventListener("submit", async e => {
  e.preventDefault();
  const market = document.getElementById("market").value;
  const code = market === "index" ? "TAIEX" : document.getElementById("code").value;
  draw(document.getElementById("chart"), await load(market, code));
});
__SW_EOF__
git init -q -b main
export GIT_AUTHOR_NAME="stock-watch dev" GIT_AUTHOR_EMAIL="dev@example.com"
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME" GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
commit() {
  local date="$1" msg="$2"; shift 2
  git add -- "$@"
  GIT_AUTHOR_DATE="$date" GIT_COMMITTER_DATE="$date" git commit -q -m "$msg"
}
S=stock-watch
commit "2026-11-24T10:00:00+08:00" "docs(stock-watch): define what the first stage builds

The stage brief fixes scope before any feature starts, so each feature
only settles what is still open for itself." \
  .gitignore README.md CONTRIBUTING.md $S/docs
commit "2026-11-25T10:00:00+08:00" "feat(stock-watch): collect OTC daily quotes after the close

The TPEx OpenAPI only serves the latest day, so every day not stored is
lost. Saving by data date lets the job run several times after the close." \
  $S/build.sh $S/stockwatch/__init__.py $S/stockwatch/store.py $S/stockwatch/tpex.py \
  $S/tests/__init__.py $S/tests/test_tpex.py "$S/features/F1-每天收上櫃股票的盤後行情.feature"
commit "2026-11-26T10:00:00+08:00" "feat(stock-watch): collect the TAIEX daily OHLC

The candle page needs the index next to the stocks; TWSE serves the
current month, so one run also fills the days already passed." \
  $S/stockwatch/twse_index.py $S/stockwatch/collect.py $S/tests/test_twse_index.py \
  "$S/features/F2-每天收加權指數的開高低收.feature"
commit "2026-11-27T20:00:00+08:00" "feat(stock-watch): show daily candles for OTC stocks and the TAIEX

First time the stored data reaches a page; the indicators in F4-F6 are
drawn on top of these candles." \
  $S/stockwatch/kline.py $S/stockwatch/web.py $S/web $S/testdata $S/scripts \
  $S/tests/support.py $S/tests/test_kline.py $S/tests/test_web.py "$S/features/F3-日K線頁.feature"
test -z "$(git status --porcelain)"
