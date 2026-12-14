---
name: git-squash-before-push
description: 把還沒推的 commit 在本機壓縮好，交出內容和壓縮前一樣、建置通過的 commit，和列出分組與備份分支的壓縮結果。一批 commit 做完、要讓使用者決定推不推之前，或使用者要推送 commit 之前，必須使用此 skill。
---

# SOP

## Phase 1 -- 還沒推的 commit 的分組，和不只一個 commit 的組壓縮後的訊息

1. THINK 依照本 skill 的 `rules/壓縮的分組.md`，把 `git log --reverse --format='%h %s' --name-status @{upstream}..HEAD` 列出的還沒推的 commit 分組，讓壓縮後的每個 commit 各是一件完整的事。
   - 如果目前的分支沒有上游，列不出還沒推的 commit，就把原因交給使用者，到此結束。
   - 如果每組都只有一個 commit，就把不必壓縮交給使用者，到此結束。
2. THINK 替不只一個 commit 的組擬好壓縮後的 commit 訊息，讓壓縮後的 commit 說得出整組做的事。

## Phase 2 -- 壓縮好、內容和壓縮前一樣、建置通過的 commit

1. WRITE 把 Phase 1 Step 2 擬好的訊息，各寫進 repo 以外的暫存資料夾裡的訊息檔，留給 Phase 2 Step 2 的腳本當訊息。
2. DELEGATE 執行本 skill 的 `scripts/squash_commits.py`，照 Phase 1 Step 1 的分組依序傳入每組的 commit 和訊息檔，交回壓縮後的 commit 和備份分支的名稱，或失敗的原因和結束碼，讓 commit 照分組壓縮、內容和壓縮前一樣。
3. THINK 依 Phase 2 Step 2 交回的結束碼，對照 Phase 1 Step 1 的分組和 Phase 1 Step 2 的訊息，檢查壓縮後的 commit 照分組排好、訊息照擬好的寫。
   - 如果結束碼是 `BAD_GROUPS`，就帶著分組不對的地方回到 Phase 1 Step 1。
   - 如果結束碼是 `MESSAGE_FILE_NOT_FOUND`，就帶著找不到的訊息檔回到 Phase 2 Step 1。
   - 如果結束碼是 `BASE_NOT_FOUND`、`MERGE_COMMIT` 或 `DIRTY_WORKTREE`，腳本還沒動到分支，重新分組也解決不了，就把原因交給使用者，到此結束。
   - 如果結束碼是 `REBASE_FAILED` 或 `CONTENT_CHANGED`，腳本已經還原成壓縮前的 commit，就把原因交給使用者，到此結束。
   - 如果壓縮後的 commit 和分組、訊息對不上，就把對不上的地方和備份分支交給使用者，到此結束。
4. DELEGATE 執行專案的完整建置，例如 `make check`，交回結果。
5. THINK 檢查 Phase 2 Step 4 的建置通過。
   - 如果建置失敗，壓縮不是原因，因為內容和壓縮前一樣，就把失敗的原因和備份分支交給使用者，到此結束。

## Phase 3 -- 壓縮好、內容和壓縮前一樣、建置通過的 commit，和列出分組與備份分支的壓縮結果

1. WRITE 參照本 skill 的 `templates/壓縮結果.example.md`，照 `templates/壓縮結果.md` 把 Phase 1 Step 1 的分組和 Phase 2 Step 2 交回的備份分支寫成壓縮結果，存進 Phase 2 Step 1 的暫存資料夾，讓使用者決定推不推之前，看得到每組併了哪些舊 commit、為什麼，和要還原時用的備份分支。
2. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查壓縮後的 commit 和壓縮結果。
   - 如果有不符合的，就回到點名那份檔案的步驟。
