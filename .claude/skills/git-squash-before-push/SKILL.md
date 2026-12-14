---
name: git-squash-before-push
description: 在本機壓縮尚未推送的 commit，交出內容與壓縮前相同、建置通過的壓縮後的 commit，與列出分組和備份分支的壓縮結果。一批 commit 完成後、請使用者決定是否推送之前，或使用者要推送 commit 之前，必須使用此 skill。
---

# SOP

## Phase 1 -- 尚未推送的 commit 的分組

1. THINK 將尚未推送的 commit 分組。
   - 目的：使每個壓縮後的 commit 各是一件完整的事
   - 輸入：`git log --reverse --format='%h %s' --name-status @{upstream}..HEAD` 列出的尚未推送的 commit
   - 依照：本 skill 的 [`rules/壓縮的分組.md`](rules/壓縮的分組.md)
   - if：目前的分支無上游分支
     - then：將原因交給使用者，到此結束。
   - if：每組都只有一個 commit
     - then：將不需壓縮的判斷交給使用者，到此結束。

## Phase 2 -- 內容與壓縮前相同、建置通過的壓縮後的 commit

1. WRITE 替有兩個以上舊 commit 的每一組，將壓縮後的 commit 訊息寫入 repo 以外的暫存資料夾中的一份訊息檔。
   - 目的：使壓縮後的 commit 寫出整組做的事
   - 輸入：Phase 1 Step 1 的分組
2. DELEGATE 執行本 skill 的 [`scripts/squash_commits.py`](scripts/squash_commits.py)。
   - 目的：使 commit 依照分組壓縮，內容與壓縮前相同
   - 輸入：
     - 每組的舊 commit，依照 Phase 1 Step 1 的分組排列
     - Phase 2 Step 1 寫的訊息檔，接在有兩個以上舊 commit 的組之後
   - 交回：
     - 成功時，壓縮後的 commit 與備份分支的名稱
     - 失敗時，失敗的原因
     - 結束碼
3. THINK 檢查壓縮後的 commit。
   - 對照：
     - Phase 2 Step 2 交回的結束碼
     - Phase 1 Step 1 的分組
     - Phase 2 Step 1 的訊息檔
   - 檢查項目：
     - 壓縮後的 commit 依照分組排列。
     - 壓縮後的 commit 訊息與訊息檔相同。
   - if：結束碼是 `BAD_GROUPS`
     - then：帶著分組錯誤的地方回到 Phase 1 Step 1。
   - if：結束碼是 `MESSAGE_FILE_NOT_FOUND`
     - then：帶著找不到的訊息檔回到 Phase 2 Step 1。
   - if：結束碼是 `BASE_NOT_FOUND`、`MERGE_COMMIT`、`DIRTY_WORKTREE`、`REBASE_FAILED` 或 `CONTENT_CHANGED`
     - then：將原因交給使用者，到此結束。
   - if：前面以外、壓縮後的 commit 與分組或訊息檔不符
     - then：將不符的地方與備份分支交給使用者，到此結束。
4. DELEGATE 執行專案的完整建置。
   - 輸入：專案的完整建置指令
     - 例：`make check`
   - 交回：建置的結果
5. THINK 檢查壓縮後的 commit 建置通過。
   - 對照：Phase 2 Step 4 交回的建置結果
   - if：建置失敗
     - then：將失敗的原因與備份分支交給使用者，到此結束。

## Phase 3 -- 內容與壓縮前相同、建置通過的壓縮後的 commit，與列出分組和備份分支的壓縮結果

1. WRITE 將壓縮結果寫入 Phase 2 Step 1 的暫存資料夾。
   - 目的：在使用者決定是否推送之前，列出每組併入的舊 commit、併入的理由，與還原時用的備份分支
   - 輸入：
     - Phase 1 Step 1 的分組
     - Phase 2 Step 2 交回的備份分支
   - 樣板：本 skill 的 [`templates/壓縮結果.md`](templates/壓縮結果.md)
   - 範例：本 skill 的 [`templates/壓縮結果.example.md`](templates/壓縮結果.example.md)
2. THINK 逐條檢查壓縮後的 commit 與壓縮結果。
   - 對照：本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
   - if：分組不符合 [`rules/壓縮的分組.md`](rules/壓縮的分組.md)
     - then：將不符合的地方與壓縮結果交給使用者，到此結束。
   - if：前面以外、壓縮結果不符合 [`templates/`](templates/) 底下的樣板
     - then：回到 Phase 3 Step 1。
