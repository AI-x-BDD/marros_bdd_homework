# Data Model: 個股 K 線圖與技術指標

## 總覽

| 規格的名詞 | 存在哪裡 | 這次 |
|---|---|---|
| 股票 | `stock_daily_quotes` 的代號與名稱 | 沿用 |
| 每日行情 | `stock_daily_quotes`、`index_daily_bars` | 沿用 |
| K 棒 | 不存，由每日行情合併 | 新增 |
| 週期 | 程式裡的列舉：`day`、`week`、`month` | 新增 |
| 技術指標 | 不存，由 K 棒與參數計算 | 修改 |
| 參數設定 | `indicator_settings` | 新增 |

每天收到的行情在資料庫 `stock_watch`，測試資料在 `stock_watch_sample`，兩個資料庫的資料表相同。

## 新增的資料表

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

## 程式裡的資料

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
