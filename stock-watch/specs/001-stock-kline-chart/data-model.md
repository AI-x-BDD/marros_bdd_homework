# Data Model: 個股 K 線圖與技術指標

## 總覽

```mermaid
erDiagram
  instruments ||--o{ stock_daily_quotes : "每日行情（交易所）"
  instruments ||--o{ index_daily_bars : "每日行情（加權指數）"
  instruments ||--o{ history_daily_bars : "歷史行情（FinMind）"
  instruments ||--o| history_backfills : "補歷史的進度"
  indicator_settings {
    text period PK
  }
```

| 規格的名詞 | 存在哪裡 | 這次 |
|---|---|---|
| 股票 | `instruments` | 新增 |
| 每日行情 | `stock_daily_quotes`、`index_daily_bars` | 修改、沿用 |
| 每日行情（歷史） | `history_daily_bars` | 新增 |
| K 棒 | 不存，由每日行情合併 | 新增 |
| 週期 | 程式裡的列舉：`day`、`week`、`month` | 新增 |
| 技術指標 | 不存，由 K 棒與參數計算 | 修改 |
| 參數設定 | `indicator_settings` | 新增 |

資料表之間不設外部鍵，和現有的資料表相同：行情先到，清單後更新，順序不應該使整批資料存不進去。

## 新增的資料表

### instruments

| 欄位 | 型別 | 規則 |
|---|---|---|
| `code` | text | 主鍵。加權指數是 `TAIEX` |
| `name` | text | 必填。最近一次收到的名稱 |
| `market` | text | 必填。`twse`、`tpex`、`index` 三者之一 |
| `last_quoted_on` | date | 必填。最近一次出現在每日資料的日期 |

- 存每日行情時，在同一個交易裡更新。
- 收到較舊的資料時，不覆蓋較新的名稱與日期。
- 建立資料表時，由現有的行情填入。

### history_daily_bars

| 欄位 | 型別 | 規則 |
|---|---|---|
| `source` | text | 主鍵之一。目前只有 `TaiwanStockPrice` |
| `code` | text | 主鍵之一 |
| `data_date` | date | 主鍵之一 |
| `open`、`high`、`low`、`close` | numeric | 沒有整股成交時四個都是空值，不得存 0 |
| `trading_shares` | bigint | 必填，不得小於 0 |

### history_backfills

| 欄位 | 型別 | 規則 |
|---|---|---|
| `code` | text | 主鍵 |
| `completed_at` | timestamptz | 必填 |
| `first_date`、`last_date` | date | 來源沒有這檔的資料時是空值 |
| `row_count` | integer | 必填，可以是 0 |

- 一檔的歷史與這筆紀錄在同一個交易裡寫入，所以有紀錄就代表那一檔完整。

### indicator_settings

| 欄位 | 型別 | 預設值 | 規則 |
|---|---|---|---|
| `period` | text | — | 主鍵。`day`、`week`、`month` 三者之一 |
| `ma_1`、`ma_2`、`ma_3` | integer | 5、10、20 | 1 到 500 |
| `kd` | integer | 9 | 1 到 500 |
| `macd_fast` | integer | 12 | 1 到 500，且小於 `macd_slow` |
| `macd_slow` | integer | 26 | 1 到 500 |
| `macd_signal` | integer | 9 | 1 到 500 |
| `bias_1`、`bias_2` | integer | 5、10 | 1 到 500 |
| `updated_at` | timestamptz | — | 必填 |

- 沒有某個週期的資料時，使用預設值。
- 有效範圍同時寫在程式與資料庫：程式負責說明原因，資料庫負責擋下不合理的值。

## 修改的資料表

### stock_daily_quotes

| 欄位 | 現在 | 改成 | 原因 |
|---|---|---|---|
| `issued_shares` | 必填 | 可以是空值 | 證交所的上市行情沒有這個欄位 |
| `change` | 可以是空值 | 不變 | 除權息日是文字，存成空值；原文仍在 `raw` |

`source` 多一種值：`exchangeReport/STOCK_DAY_ALL`。

## 程式裡的資料

### 每日行情的合併順序

同一天有多個來源時，依下列順序取第一個：

1. 交易所：`stock_daily_quotes` 或 `index_daily_bars`
2. FinMind：`history_daily_bars`

### K 棒（PriceBar）

| 欄位 | 說明 |
|---|---|
| `start_date` | 期間內第一個有成交的交易日 |
| `date` | 期間內最後一個有成交的交易日；畫圖時用這一天 |
| `open` | `start_date` 的開盤價 |
| `high`、`low` | 期間內的最高與最低 |
| `close` | `date` 的收盤價 |
| `trading_shares` | 期間內每日股數的總和；加權指數是空值 |

- 日 K 的 `start_date` 與 `date` 相同。
- 期間的劃分：週是星期一到星期日，月是曆月。
- 尚未結束的期間也產生一根，隨著每天的資料更新。

### 技術指標

由一個週期的 K 棒與該週期的參數計算，每根 K 棒一組值，根數不足的位置是空值。

| 指標 | 第一個值在第幾根（參數為 n） |
|---|---|
| 均線、乖離率 | 第 n 根 |
| KD | 第 n 根 |
| DIF | 第「長期」根，預設是第 26 根 |
| MACD 線、柱狀體 | 第「長期 + MACD 線 − 1」根，預設是第 34 根 |
