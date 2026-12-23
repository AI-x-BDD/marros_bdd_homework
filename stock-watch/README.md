# stock-watch

自己的看盤網站，先做盤後。正式的規格是 [specs/spec.md](specs/spec.md)。現在的程式是照以前的[第一階段需求](docs/previous/第一階段需求.md)做的，技術選型見 [0001 技術選型](docs/decisions/0001-技術選型.md)。

## 每個功能的 commit

交付過的功能，在交付點打了 `stock-watch/F<編號>` 標籤（F1～F7、F10）。標籤說明列出這個功能的 commit 範圍和每一個 commit：先在 main 上寫的 brief 另外列出，其餘是功能分支快轉合回 main 的那一段。

依編號列出所有功能：

```bash
git tag -n1 -l --sort=v:refname 'stock-watch/*'
```

看單一功能的 commit，例如 F4：

```bash
git show -s stock-watch/F4
```

## 完整建置

```bash
make check
```

第一次跑會建 `.venv`、`web/node_modules` 並安裝相依套件；之後跑 Python 的測試、前端的測試，再建置前端。`features/` 下的 feature 檔由 pytest-bdd 直接執行。

需要的環境：

| 項目 | 版本 |
|---|---|
| Python | 3.12 以上 |
| PostgreSQL | 17，本機用 Homebrew 的常駐服務（`brew services start postgresql@17`） |
| Node.js | 22.12 以上（建置前端用；本機是 26） |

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
| `.venv/bin/python -m stock_watch load-sample` | 載入開發用的測試資料到 `stock_watch_sample`，不碰 `stock_watch`；第一次要先 `createdb stock_watch_sample`。用法見 [quickstart](docs/previous/stock-kline-chart/quickstart.md) |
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

## 日 K 線頁（F3）、自選清單（F7）與搜尋列（F10）

先建置前端（`make check` 也會建），再開網站：

```bash
make check
```

```bash
.venv/bin/python -m stock_watch serve
```

打開 http://127.0.0.1:8000 。上方的搜尋列打代號的開頭或名稱裡的字，例如 `2` 或「台」，就會列出符合的；點一項，或用上下鍵選、Enter 打開。網址後面的 `#/5483` 是目前看的代號，可以直接改。左邊是自選清單：圖上方的「加入自選」把目前這一檔加進去，點清單裡的一檔就打開它的日 K。清單存在資料庫，關掉網站再打開還在。

- 網站只聽 `127.0.0.1`，同一台電腦以外連不到；部署到別處見決策遞延清單的 D3。
- 只接受 Host 是 `127.0.0.1` 或 `localhost` 的請求，其他的回 400。這擋住 DNS rebinding：別的網站把自己的網域指到 127.0.0.1，就能用你的瀏覽器改自選清單。
- 改前端時用 Vite 的開發伺服器，它把 `/api` 轉給上面那個指令：`cd web && npm run dev`，打開 http://127.0.0.1:5173 。
- `--port` 可以換埠號，預設 8000。

| 路徑 | 回什麼 |
|---|---|
| `GET /api/instruments` | 全部的商品：加權指數排第一，上櫃個股依代號排；網址沒有代號時，頁面打開第一個 |
| `GET /api/search?q=台` | 搜尋列：只有數字時比對代號的開頭，否則也比對名稱的任何位置；全形和半形、大小寫、「臺」和「台」都當成一樣。回 `items`（最多 50 筆，加權指數排第一，其他依代號）和 `total`（符合的總數）；`q` 超過 50 個字回 422 |
| `GET /api/instruments/{代號}/daily-bars` | 存下的每一天，由舊到新；量是張，加權指數沒有量；沒有整股成交的那天開高低收是 `null`。每天的 `indicators` 是指標，四捨五入到小數點後兩位，天數不夠時是 `null` |
| `GET /api/watchlist` | 自選清單，依加入的順序：每一檔最近一個交易日的 `date`、`close`、`change`、`change_percent`；沒有整股成交、或加權指數只存了一天時是 `null` |
| `PUT /api/watchlist/{代號}` | 加入，回 204；已經在清單裡也回 204，不會多一筆；沒存過這個代號回 404 |
| `DELETE /api/watchlist/{代號}` | 移除，回 204 |

| 指標 | 算法 | 功能 |
|---|---|---|
| `ma5`、`ma10`、`ma20` | 最近 n 個有收盤價的交易日，收盤的簡單平均 | F4 |
| `bias5`、`bias10` | (收盤 − MAn) ÷ MAn × 100 | F4 |
| `k`、`d` | KD(9,3,3)：RSV 用最近 9 個有成交的交易日的最高、最低；K、D 從 50 起算，每天 ⅔ 前一日 ＋ ⅓ 當日；9 日最高等於最低時 RSV 當作 50 | F5 |
| `dif`、`macd`、`osc` | MACD(12,26,9)：輸入是需求指數 (最高 ＋ 最低 ＋ 2 × 收盤) ÷ 4；EMA 的平滑係數 2 ÷ (n ＋ 1)，起始值是前 n 天的簡單平均；DIF 第 26 天、MACD 和 OSC 第 34 天才有 | F6 |

自選清單的漲跌：

| 商品 | 漲跌 | 漲跌幅 |
|---|---|---|
| 上櫃個股 | 櫃買給的漲跌 | 漲跌 ÷ (收盤 − 漲跌) × 100 |
| 加權指數 | 收盤 − 存下的前一個交易日收盤 | 漲跌 ÷ 前一日收盤 × 100 |

漲跌幅在後端用十進位算，四捨五入到小數點後兩位。
