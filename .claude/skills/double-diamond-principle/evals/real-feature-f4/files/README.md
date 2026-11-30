# stock-watch

台股盤後看盤網站，目前只有自己用。

- 需求：`stock-watch/docs/第一階段需求.md`
- 每個功能的 brief 和 scenario：`stock-watch/features/`
- 完整建置（CI 跑的也是這個）：`stock-watch/build.sh`
- 在本機看日 K：
  1. `cd stock-watch && python3 scripts/load_testdata.py --db dev.db`
  2. `python3 -m stockwatch.web --db dev.db`，打開 http://localhost:8000
