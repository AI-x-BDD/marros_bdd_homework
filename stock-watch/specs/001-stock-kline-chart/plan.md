# Implementation Plan: 個股 K 線圖與技術指標

**Branch**: `001-stock-kline-chart` | **Date**: 2026-12-22 | **Spec**: [spec.md](./spec.md)

## Summary

`stock-watch` 已經能看日 K、均線、乖離率、KD 與 MACD。這次在現有的程式上補四件事：

1. **切換週期**：由日資料合併出週 K 與月 K，指標跟著重新計算。
2. **調整參數**：三個週期各存一組指標參數，存在資料庫。
3. **成交量放進 K 線圖**：現在是獨立的一格，改成與 K 線同一格。
4. **補齊資料**：開始收上市股票與 ETF，並用 FinMind 補回全部歷史。

作法：合併週期與指標計算都放在後端，前端只負責畫圖與操作。理由見 [research.md](./research.md)。

## 現況與規格的差距

| 規格 | 現況 | 這次要做 |
|---|---|---|
| FR-001 選股票 | 可以用代號或名稱搜尋；只有上櫃的 4 碼股票與加權指數 | 加入上市股票與 ETF、上櫃 ETF |
| FR-002 每日更新 | 遇到除權息日，整批上櫃資料都不存 | 修正；加收上市 |
| FR-003 資料截至哪一天 | 沒有 | 新增 |
| FR-004 全部歷史 | 個股 7 天、加權指數 35 天 | 用 FinMind 補 |
| FR-005 漲跌顏色 | 已符合 | 不改 |
| FR-006 成交量同一張圖 | 獨立的一格 | 改成同一格 |
| FR-007 均線 | 固定 5、10、20 | 改成可調 |
| FR-008 單根數值 | 滑鼠可以，鍵盤不行 | 加鍵盤 |
| FR-009 移動與縮放 | 已同步；一打開就顯示全部 K 棒 | 改成先顯示最近的 K 棒 |
| FR-010～013 週期 | 沒有 | 新增 |
| FR-014～018 附圖 | 公式都符合；參數固定 | 改成可調；根數不足時說明原因 |
| FR-019～025 調整參數 | 沒有 | 新增 |
| FR-026 三種狀態 | 沒有載入中；錯誤沒有重試 | 補齊 |
| FR-027 只顯示最後一次選擇 | 切換股票已符合 | 週期與參數沿用同樣的做法 |
| FR-028 鍵盤 | 搜尋可以，圖不行 | 新增 |
| FR-029 螢幕 1,280 像素 | 沒有驗證 | 驗證 |

**會改到現有行為的地方**

- 沒有成交的那一天，現在會留一格空位並顯示成交量。規格要求前後兩根 K 棒相鄰，所以改成不留空位。
  - `features/F3-日K線頁.feature` 的「沒有整股成交的那天不畫 K 棒，量照畫」要一起修改。
- `GET /api/instruments/{code}/daily-bars` 由新的 `chart` 端點取代。

## Technical Context

**Language/Version**: Python 3.14、TypeScript 7.0.2

**Primary Dependencies**: FastAPI 0.165.0、psycopg 3、React 19.3.1、Lightweight Charts 5.3.0、Vite 8.4.0

**Storage**: PostgreSQL 17（本機的 `stock_watch` 資料庫）

**Testing**: pytest、pytest-bdd、Vitest、Testing Library

**Target Platform**: macOS 本機；電腦瀏覽器，寬度 1,280 像素以上

**Project Type**: web application（一個 Python 後端與一個 React 前端）

**Performance Goals**（與規格的 SC-001～SC-004 相同）:

- 打開網站到看到指定股票的圖：30 秒內、3 個步驟以內。
- 選定股票：95% 在 2 秒內顯示完整的圖。
- 切換週期、套用參數：95% 在 1 秒內更新完。

**Constraints**:

- 只在本機使用，後端只聽 127.0.0.1。
- FinMind 不註冊時，每小時最多 300 次請求；超過會回 HTTP 402，大量錯誤會封鎖 IP 30 分鐘。
- FinMind 禁止再散布原始資料，並要求標明出處。

**Scale/Scope**:

- 股票數量上限 3,000 檔；目前約 2,400 檔。
- 每檔 K 棒上限：日 K 9,000 根、週 K 1,800 根、月 K 420 根。
- 歷史資料估計約 900 萬筆、2 GB。

## Constitution Check

| 原則 | 設計前 | 設計後 | 說明 |
|---|---|---|---|
| I 程式碼品質 | 未通過 | 通過 | 專案沒有格式化與靜態檢查工具；加入 Ruff 與 Biome，並接進 `make check` |
| II 測試 | 通過 | 通過 | 每個驗收情境對應至少一個測試，測試名稱寫情境編號，例如 `US2-4`；加入行覆蓋率 80% 的門檻 |
| III 體驗一致 | 未通過 | 通過 | 補上載入中、空資料、錯誤三種狀態與鍵盤操作，見 [ui.md](./contracts/ui.md) |
| IV 效能可量測 | 通過 | 通過，有一項例外 | 後端有自動化量測；瀏覽器的部分見 Complexity Tracking |
| V 繁體中文 | 通過 | 通過 | 文件用繁體中文；程式碼與註解用英文 |

## 架構

```mermaid
graph TD
  subgraph TOP[外部：操作]
    PAGE[React 頁面]
    CLI[指令與每日排程]
  end
  subgraph IN[Adapter：入口]
    API[web/app.py]
    JOBS[collection.py、backfill.py]
  end
  subgraph DOMAIN[領域]
    AGG[合併週期]
    IND[計算指標]
    SET[指標參數與有效範圍]
  end
  subgraph OUT[Adapter：出口]
    BARQ[K 棒查詢]
    SETREPO[參數儲存]
    REPO[行情儲存]
    SRC[交易所與 FinMind 的 client]
  end
  subgraph BOTTOM[外部：資料]
    DB[(PostgreSQL)]
    WEB[證交所、櫃買、FinMind]
  end
  PAGE --> API
  CLI --> JOBS
  API --> AGG
  API --> IND
  API --> SET
  API --> BARQ
  API --> SETREPO
  JOBS --> SRC
  JOBS --> REPO
  BARQ --> DB
  SETREPO --> DB
  REPO --> DB
  SRC --> WEB
```

領域的三個部分是純函式，不讀資料庫，也不認識 FastAPI。

## Project Structure

### Documentation (this feature)

```text
specs/001-stock-kline-chart/
├── 看盤需求.md
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── chart-api.yaml   # 後端 API
│   ├── ui.md            # 畫面、狀態與鍵盤操作
│   └── cli.md           # 收資料的指令
├── checklists/
└── tasks.md             # 由 /speckit-tasks 產生
```

### Source Code (repository root)

只列出新增（＋）與修改（～）的檔案，路徑從 `stock-watch/` 開始。

```text
src/stock_watch/
├── charts/
│   ├── period.py                       ＋ 日、週、月
│   ├── bar_aggregation.py              ＋ 日資料合併成週 K、月 K
│   ├── price_chart.py                  ～ 由 daily_chart.py 改名
│   └── bar_queries.py                  ～ 合併交易所與歷史資料；股票清單改讀 instruments
├── indicators/
│   ├── indicator_settings.py           ＋ 參數、預設值、有效範圍
│   ├── postgres_indicator_settings.py  ＋ 參數的儲存
│   └── bar_indicators.py               ～ 由 daily_indicators.py 改名，依參數計算
├── finmind/
│   ├── history_client.py               ＋
│   └── history_parser.py               ＋
├── twse/
│   ├── stock_client.py                 ＋ 上市每日行情
│   └── stock_parser.py                 ＋
├── tpex/quote_parser.py                ～ 除權息日；加入 ETF
├── watchlist/postgres_watchlist.py     ～ 自選清單也能加入上市股票
├── backfill.py                         ＋ 逐檔補歷史，可以中斷後接續
├── collection.py                       ～ 加入上市
├── cli.py                              ～ 加入 backfill 指令
├── migrations/0004_*.sql、0005_*.sql   ＋ 見 data-model.md
└── web/app.py                          ～ chart 與 indicator-settings 端點
web/src/
├── PeriodSwitch.tsx                    ＋
├── IndicatorSettingsForm.tsx           ＋
├── ChartStatus.tsx                     ＋ 載入中、空資料、錯誤
├── CandleChart.tsx                     ～ 成交量同一格、鍵盤操作、顯示範圍
├── chartData.ts、api.ts、App.tsx       ～
tests/                                  後端測試，沿用 unit、integration、features
```

**Structure Decision**: 沿用 `stock-watch` 現有的結構，不另外開專案。

## 開發順序

每一步做完都能單獨驗收。

1. **準備**：加入 Ruff、Biome 與覆蓋率門檻。
2. **資料**（FR-002、FR-004）：修正除權息日、收上市、補歷史。
3. **使用者故事 1**：成交量同一格、三種狀態、資料日期、鍵盤操作。
4. **使用者故事 2**：切換週期。
5. **使用者故事 3**：附圖跟著週期計算，說明根數不足。
6. **使用者故事 4**：調整參數。

資料排在最前面，因為沒有歷史資料時，週 K、月 K 與 MACD 都無法用真實的數字驗收。

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|---|---|---|
| 瀏覽器畫圖的時間不放進 `make check`，改用 [quickstart.md](./quickstart.md) 的腳本量測 | 目前沒有瀏覽器測試工具；jsdom 不會真的畫圖，量不到時間 | 只量後端會漏掉畫圖的時間；為了這一項加入整套瀏覽器測試工具，維護成本比量測的價值高 |
