# stock-watch

自己的看盤網站，先做盤後。需求見 [第一階段需求](docs/第一階段需求.md)，技術選型見 [0001 技術選型](docs/decisions/0001-技術選型.md)。

## 完整建置

```bash
make check
```

第一次跑會建 `.venv` 並安裝相依套件，之後只跑測試。`features/` 下的 feature 檔由 pytest-bdd 直接執行。

需要的環境：

| 項目 | 版本 |
|---|---|
| Python | 3.12 以上 |
| PostgreSQL | 17，本機用 Homebrew 的常駐服務（`brew services start postgresql@17`） |

第一次在本機準備資料庫：

```bash
brew install postgresql@17
```

```bash
brew services start postgresql@17
```

```bash
/opt/homebrew/opt/postgresql@17/bin/createdb stock_watch
```

```bash
/opt/homebrew/opt/postgresql@17/bin/createdb stock_watch_test
```

測試用 `stock_watch_test`，每個測試會清空它；平常收的資料在 `stock_watch`。

## 收盤後資料（F1 上櫃行情、F2 加權指數）

| 指令 | 做什麼 |
|---|---|
| `.venv/bin/python -m stock_watch collect` | 收一次：先套用資料庫 migration，再抓櫃買 OpenAPI 存進 `stock_daily_quotes`、抓證交所 OpenAPI 的加權指數存進 `index_daily_bars`。兩邊各收各的，任一邊失敗就跳 macOS 通知，結束碼是 1 |
| `.venv/bin/python -m stock_watch migrate` | 只套用資料庫 migration |
| `.venv/bin/python -m stock_watch schedule-plist` | 印出 launchd 的排程設定，不安裝 |
| `.venv/bin/python -m stock_watch install-schedule` | 安裝排程：每天 18:00、08:30 各收一次。Mac 睡著時錯過的那次，醒來會補跑；關機就補不到 |

- 每次收的結果，包括失敗原因和交易所回應的 `Last-Modified`，記在 `collection_runs`，一個來源一筆。
- 證交所每次回當月每個交易日，加權指數用自訂代號 `TAIEX`；數值沒變的天保留第一次的取得時間。
- 排程的輸出寫在 `~/Library/Logs/stock-watch/collect.log`。

| 環境變數 | 預設值 |
|---|---|
| `STOCK_WATCH_DATABASE_URL` | `postgresql:///stock_watch` |
| `STOCK_WATCH_TEST_DATABASE_URL` | `postgresql:///stock_watch_test` |
| `STOCK_WATCH_TPEX_URL` | 櫃買 OpenAPI 的 `tpex_mainboard_daily_close_quotes` |
| `STOCK_WATCH_TWSE_INDEX_URL` | 證交所 OpenAPI 的 `indicesReport/MI_5MINS_HIST` |
