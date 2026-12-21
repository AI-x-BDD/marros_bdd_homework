# Quickstart: 驗證看盤功能

證明功能從頭到尾可以使用。指令都從 `stock-watch/` 執行。

## 準備

- PostgreSQL 17 已啟動，並有 `stock_watch` 資料庫。
- 已安裝 Python 3.14 與 Node.js。

```bash
make check
```

預期：格式化、靜態檢查、測試與前端建置全部通過。

## 1. 資料

```bash
.venv/bin/python -m stock_watch collect
```

預期：上市、上櫃與加權指數各印出一行收到的筆數。

```bash
.venv/bin/python -m stock_watch backfill --code TAIEX --code 2330 --code 1259
```

預期：

- 三檔都印出筆數，數字不少於 [research.md](./research.md) R3 的表。
- 再執行一次不加 `--code` 的 `backfill`，會補其他股票；按 Ctrl+C 中斷後重新執行，不會重補已完成的。

## 2. 和看盤 App 核對

```bash
.venv/bin/python -m stock_watch serve
```

打開 <http://127.0.0.1:8000/#/TAIEX>，選 2026-12-18 那一根。預期與下表相差 0.02 以內：

| K | D | DIF | MACD 線 |
|---|---|---|---|
| 45.67 | 31.08 | −1255.82 | −1291.13 |

## 3. 使用者故事

| 操作 | 預期 |
|---|---|
| 搜尋「台積電」並選定 | 日 K、均線與成交量在同一格，標題有資料截至的日期 |
| 切換到月 K | 約 388 根 K 棒，三張附圖都重新計算 |
| 打開 1259，看月 K | 顯示 2011 年以來的月 K，沒有成交的日子不影響 |
| 在日 K 把 KD 改成 10 並套用 | 日 K 標示 KD（10），週 K 仍是 KD（9） |
| 清除瀏覽器資料後重新打開 | 日 K 仍是 KD（10） |
| 輸入 0 並套用 | 顯示「請輸入 1 到 500 的整數」，圖不變 |
| 停止後端，再切換股票 | 顯示「無法取得資料」與重試按鈕 |
| 只用鍵盤完成以上操作 | 都能完成 |

## 4. 時間

在瀏覽器的主控台執行，量測切換週期 100 次的時間：

```js
const wait = () => new Promise((done) => {
  const start = performance.now();
  const check = () => document.querySelector("[data-chart-ready='true']")
    ? done(performance.now() - start) : requestAnimationFrame(check);
  requestAnimationFrame(check);
});
const times = [];
for (let i = 0; i < 100; i++) {
  document.querySelectorAll("[role='radio']")[i % 3 === 0 ? 1 : i % 3 === 1 ? 2 : 0].click();
  times.push(await wait());
}
times.sort((a, b) => a - b)[94];
```

- 圖畫完時，容器的 `data-chart-ready` 是 `true`；開始載入時改成 `false`。
- 預期：第 95 個數字小於 1,000 毫秒。
- 選定股票用同樣的方式量測，預期小於 2,000 毫秒。
