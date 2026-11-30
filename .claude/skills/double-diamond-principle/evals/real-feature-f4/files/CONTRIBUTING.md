# 開發規則

- 和使用者互動、寫文件用繁體中文；程式碼、識別字用英文。
- commit 訊息照 Conventional Commits 1.0.0：`<type>(<scope>): <description>`。
  - 型別小寫，description 用英文，body 說明為什麼。
  - scope 用 `stock-watch`。
- 主幹是 `main`。進主幹前在本機跑 `stock-watch/build.sh`，通過才進。
- 每個功能一個 feature 檔，放 `stock-watch/features/`。每個 scenario 對應 `stock-watch/tests/` 裡一個測試，測試的 docstring 就是 scenario 的名稱。
- 只用 Python 標準函式庫，不另外裝套件。
