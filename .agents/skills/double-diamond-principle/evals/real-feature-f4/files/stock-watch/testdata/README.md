# 測試資料

`daily_bars.csv`：6488、8069 兩檔上櫃股票和加權指數，2026-10-19 到 2026-11-27 共 30 個交易日的日 K。

- 數字是程式產生的測試用資料，不是實際行情。
- 量的單位是股；加權指數沒有量。
- 用 `python3 scripts/load_testdata.py --db dev.db` 載進本機資料庫，再用 `python3 -m stockwatch.web --db dev.db` 開日 K 頁。
