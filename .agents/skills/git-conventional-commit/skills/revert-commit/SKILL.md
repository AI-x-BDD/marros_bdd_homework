---
name: revert-commit
description: 以一則依照 Conventional Commits 1.0.0 撰寫、存進 git 後通過格式檢查的 commit，撤回之前的 commit；被撤回的 commit 留在歷史中。要撤回之前的 commit 時使用。
---

# SOP

## Phase 1 -- 對照過專案的規定、歸納出歷史寫法的 commit 慣例

1. THINK 決定本次的 commit 依照專案的規定或規格撰寫。
   - 前提：本次對話尚未對照過專案的規定
   - 目的：使訊息的寫法與使用者給的指示一致
   - 依照：同一層的 [`../commit-changes/rules/專案規定的對照.md`](../commit-changes/rules/專案規定的對照.md)
   - 對照：
     - `CLAUDE.md`、`AGENTS.md`、`CONTRIBUTING.md` 與 commitlint 這類設定檔中，專案的規定
     - 規格的標頭語法
   - if：專案的規定與規格衝突、未寫明依照哪一邊
     - then：不提交，將兩邊各自的要求交回給交辦它的 skill，到此結束。
2. THINK 從歷史歸納出專案慣用的 scope 與寫法。
   - 目的：作為本次撰寫訊息時依照歷史的依據
   - 輸入：
     - `git log -20 --format='%h %s'` 列出的標頭
     - `git log -3 --format=%B` 列出的全文

## Phase 2 -- 放進暫存區、判斷過破壞性變更的撤回的改動

1. WRITE 以 `git revert --no-commit <SHA>` 將撤回的改動放進暫存區。
   - 目的：避免 git 以它預設的 `Revert "..."` 訊息提交
   - if：要撤回多則 commit
     - then：一次傳入每一則的 SHA。
2. THINK 判斷本次撤回是否為破壞性變更。
   - 目的：撤回已發布的功能時，使須跟著修改的人看得到
   - 輸入：`git show <SHA>` 列出的訊息與改動
   - 依照：同一層的 [`../commit-changes/rules/破壞性變更.md`](../commit-changes/rules/破壞性變更.md)
   - if：本次撤回是破壞性變更
     - then：決定它的標記方式。

## Phase 3 -- 提交好、存進 git 的訊息通過格式檢查的撤回 commit

1. WRITE 將撤回 commit 的訊息寫入訊息檔。
   - 目的：交給 Phase 3 Step 4 以 `git commit -F` 讀取
   - 依照：
     - 同一層的 [`../commit-changes/rules/訊息的寫法.md`](../commit-changes/rules/訊息的寫法.md)
     - 本 skill 的 [`rules/撤回的訊息.md`](rules/撤回的訊息.md)
   - 樣板：同一層的 [`../commit-changes/templates/commit訊息.md`](../commit-changes/templates/commit訊息.md)
   - 範例：同一層的 [`../commit-changes/templates/commit訊息.example.md`](../commit-changes/templates/commit訊息.example.md)
2. DELEGATE 執行同一層的 [`../commit-changes/scripts/check_commit_message.py`](../commit-changes/scripts/check_commit_message.py)。
   - 輸入：訊息檔
   - 交回：
     - 訊息不合格式的地方
     - git 讀不到 trailer 的地方
     - 結束碼
3. THINK 逐條檢查撤回 commit 的訊息檔。
   - 對照：
     - Phase 3 Step 2 交回的問題
     - Phase 1 Step 1、Phase 2 Step 2、Phase 3 Step 1 點名的規則與樣板
     - 本 skill [`rules/`](rules/) 與 `templates/` 底下的全部檔案
   - if：結束碼表示讀不到訊息檔
     - then：回到 Phase 3 Step 1 寫出訊息檔。
   - if：前面以外、不符合 [`../commit-changes/rules/破壞性變更.md`](../commit-changes/rules/破壞性變更.md)
     - then：回到 Phase 2 Step 2。
   - if：前面以外、不符合其他的規則或樣板
     - then：回到 Phase 3 Step 1。
4. WRITE 以 `git commit -F <訊息檔>` 提交撤回的改動。
   - 目的：使撤回的改動成為一則撤回 commit
   - if：是 Phase 3 Step 6 退回重寫的訊息
     - then：改用 `git commit --amend --only -F <訊息檔>`。
     - `--amend --only` 只換掉剛提交的那則 commit 的訊息。
5. DELEGATE 執行同一層的 [`../commit-changes/scripts/check_commit_message.py`](../commit-changes/scripts/check_commit_message.py)。
   - 輸入：`--rev HEAD`
   - 交回：
     - 存進 git 的訊息不合格式的地方
     - git 讀不到 trailer 的地方
     - 結束碼
6. THINK 檢查提交好的撤回 commit。
   - 對照：Phase 3 Step 5 交回的結果
   - 檢查項目：
     - 存進 git 的訊息通過格式檢查。
     - 被撤回的 commit 與它後面的 commit 都仍在歷史中。
   - if：結束碼表示讀不到 commit
     - then：回到 Phase 3 Step 4。
   - if：存進 git 的訊息不合格式，或 git 讀不到 trailer
     - then：回到 Phase 3 Step 1。
