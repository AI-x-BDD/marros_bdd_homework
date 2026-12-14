---
name: commit-changes
description: 將改動依照 Conventional Commits 1.0.0 分組，提交成存進 git 的訊息都通過格式檢查的 commit；尚未要提交時，交出之後每次提交須依照的 commit 慣例。要將改動提交成 commit、squash 成一則 commit，或一開始就載入 git-conventional-commit 時使用。
---

# SOP

## Phase 1 -- 對照過專案的規定、歸納出歷史寫法的 commit 慣例

1. THINK 決定本次的 commit 依照專案的規定或規格撰寫。
   - 前提：本次對話尚未對照過專案的規定
   - 目的：使訊息的寫法與使用者給的指示一致
   - 依照：本 skill 的 [`rules/專案規定的對照.md`](rules/專案規定的對照.md)
   - 對照：
     - `CLAUDE.md`、`AGENTS.md`、`CONTRIBUTING.md` 與 commitlint 這類設定檔中，專案的規定
     - 規格的標頭語法
   - if：專案的規定與規格衝突、未寫明依照哪一邊
     - then：不提交，將兩邊各自的要求交回給交辦它的 skill，到此結束。
2. THINK 從歷史歸納出專案慣用的型別、scope 與寫法。
   - 目的：作為本次撰寫訊息時依照歷史的依據
   - 輸入：
     - `git log -20 --format='%h %s'` 列出的標頭
     - `git log -3 --format=%B` 列出的全文
   - if：使用者尚未要提交
     - then：將 commit 慣例與提醒交回給交辦它的 skill，到此結束。
     - 例：一開始就載入 git-conventional-commit。
     - commit 慣例包含 Phase 1 Step 1 決定依照的寫法，與這一步歸納的型別、scope 與寫法。
     - 提醒寫明之後每次提交前，都先使用 git-conventional-commit。
     - 提醒使對話被壓縮後，仍找得回 git-conventional-commit。

## Phase 2 -- 分好組、選好型別、判斷過破壞性變更的 commit 方案

1. THINK 將改動分成一組或多組，每組列出它的檔案。
   - 目的：使每則 commit 只做一種型別的事
   - 輸入：`git diff --staged`、`git status` 與 `git diff` 列出的改動
   - 依照：本 skill 的 [`rules/commit的拆分.md`](rules/commit的拆分.md)
   - if：無任何改動
     - then：將無改動可提交的結果交回給交辦它的 skill，到此結束。
2. THINK 替每一組選定型別。
   - 目的：使 CHANGELOG 與版號依照型別算得正確
   - 依照：本 skill 的 [`rules/型別的選法.md`](rules/型別的選法.md)
3. THINK 判斷每一組是否為破壞性變更。
   - 目的：使須跟著修改的人看得到破壞性變更
   - 依照：本 skill 的 [`rules/破壞性變更.md`](rules/破壞性變更.md)
   - if：這一組是破壞性變更
     - then：決定它的標記方式。

## Phase 3 -- 每組各提交一則、存進 git 的訊息通過格式檢查的 commit

1. WRITE 以 `git add <檔案>` 將尚未提交的下一組放進暫存區。
   - 目的：使這則 commit 只帶這一組的改動
   - 輸入：Phase 2 的 commit 方案
   - if：暫存區已有其他組的檔案
     - then：先以 `git restore --staged <檔案>` 移出。
2. WRITE 將這一組的訊息寫入訊息檔。
   - 目的：交給 Phase 3 Step 5 以 `git commit -F` 讀取
   - 依照：本 skill 的 [`rules/訊息的寫法.md`](rules/訊息的寫法.md)
   - 樣板：本 skill 的 [`templates/commit訊息.md`](templates/commit訊息.md)
   - 範例：本 skill 的 [`templates/commit訊息.example.md`](templates/commit訊息.example.md)
3. DELEGATE 執行本 skill 的 [`scripts/check_commit_message.py`](scripts/check_commit_message.py)。
   - 輸入：
     - 訊息檔
     - Phase 2 Step 2 選型別時依照的那組型別
   - 交回：
     - 訊息不合格式的地方
     - git 讀不到 trailer 的地方
     - 結束碼
4. THINK 逐條檢查這一組的訊息檔。
   - 對照：
     - Phase 3 Step 3 交回的問題
     - 本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
   - if：結束碼表示讀不到訊息檔
     - then：回到 Phase 3 Step 2 寫出訊息檔。
   - if：前面以外、有不符合的
     - then：回到點名那份檔案的步驟。
5. WRITE 以 `git commit -F <訊息檔>` 提交暫存區的改動。
   - 目的：使這一組的改動成為一則 commit
   - if：是 Phase 3 Step 7 退回重寫的訊息
     - then：改用 `git commit --amend --only -F <訊息檔>`。
     - `--amend --only` 只換掉剛提交的那則 commit 的訊息。
     - 暫存區的改動不跟著帶進 commit。
6. DELEGATE 執行本 skill 的 [`scripts/check_commit_message.py`](scripts/check_commit_message.py)。
   - 輸入：`--rev HEAD`
   - 交回：
     - 存進 git 的訊息不合格式的地方
     - git 讀不到 trailer 的地方
     - 結束碼
7. THINK 檢查提交好的 commit。
   - 對照：
     - Phase 3 Step 6 交回的結果
     - Phase 2 的 commit 方案
   - 檢查項目：
     - 存進 git 的訊息通過格式檢查。
     - Phase 2 的每一組都提交成一則 commit。
   - if：結束碼表示讀不到 commit
     - then：回到 Phase 3 Step 5。
   - if：存進 git 的訊息不合格式，或 git 讀不到 trailer
     - then：回到 Phase 3 Step 2。
   - if：Phase 3 Step 6 交回的結果通過、還有尚未提交的組
     - then：回到 Phase 3 Step 1。
