---
name: revert-commit
description: 用一則照 Conventional Commits 1.0.0 寫、存進 git 後通過格式檢查的 commit 撤回之前的 commit，被撤回的 commit 留在歷史裡。要撤回之前的 commit 時使用。
---

# SOP

## Phase 1 -- 對照過專案規定、歸納出歷史寫法的 commit 慣例

1. THINK 這次對話還沒對照過專案的規定時，依照同一層的 `../commit-changes/rules/專案規定的對照.md`，對照 `CLAUDE.md`、`AGENTS.md`、`CONTRIBUTING.md` 和 commitlint 之類的設定檔對 commit 訊息的規定，和規格的標頭語法，決定這次的 commit 照哪一邊寫。
   - 如果衝突又沒寫明照哪一邊，就不提交，把兩邊各要求什麼交回給交辦它的 skill，到此結束。
2. THINK 從 `git log -20 --format='%h %s'` 列出的標頭和 `git log -3 --format=%B` 列出的全文，歸納出專案慣用的 scope 和寫法，作為這次寫訊息時照歷史的依據。

## Phase 2 -- 放進暫存區、判斷過破壞性變更的撤回改動

1. WRITE 用 `git revert --no-commit <SHA>` 把撤回的改動放進暫存區，不讓 git 用它預設的 `Revert "..."` 訊息提交。
   - 如果要撤回好幾則，就一次傳入每一則的 SHA。
2. THINK 依照同一層的 `../commit-changes/rules/破壞性變更.md`，從 `git show <SHA>` 列出的訊息和改動，判斷這次撤回是不是破壞性變更、要怎麼標，讓撤掉已發布的功能時，要跟著改的人看得到。

## Phase 3 -- 提交好、存進 git 的訊息通過格式檢查的撤回 commit

1. WRITE 依照同一層的 `../commit-changes/rules/訊息的寫法.md` 和本 skill 的 `rules/撤回的訊息.md`，參照 `../commit-changes/templates/commit訊息.example.md`，複製 `../commit-changes/templates/commit訊息.md` 把撤回的訊息寫進暫存的訊息檔，讓 Phase 3 Step 4 用 `git commit -F` 讀它。
2. DELEGATE 執行同一層的 `../commit-changes/scripts/check_commit_message.py`，傳入訊息檔，交回訊息不合格式、git 讀不到 trailer 的地方和結束碼。
3. THINK 連同 Phase 3 Step 2 交回的問題，對照 Phase 1 Step 1、Phase 2 Step 2、Phase 3 Step 1 點名的規則和樣板，和本 skill `rules/`、`templates/` 底下的全部檔案，逐條檢查撤回的訊息檔。
   - 如果結束碼說讀不到訊息檔，就回到 Phase 3 Step 1 寫出訊息檔。
   - 如果不符合 `../commit-changes/rules/破壞性變更.md`，就回到 Phase 2 Step 2。
   - 如果只不符合其他的規則和樣板，就回到 Phase 3 Step 1。
4. WRITE 用 `git commit -F <訊息檔>` 提交撤回的改動。
   - 如果是 Phase 3 Step 6 退回來重寫的訊息，就改用 `git commit --amend --only -F <訊息檔>`，只換掉剛提交那則的訊息。
5. DELEGATE 執行同一層的 `../commit-changes/scripts/check_commit_message.py`，加上 `--rev HEAD`，交回存進 git 的訊息不合格式、git 讀不到 trailer 的地方和結束碼。
6. THINK 檢查 Phase 3 Step 5 交回的結果通過，被撤回的 commit 和它後面的 commit 都還在歷史裡。
   - 如果結束碼說讀不到 commit，就回到 Phase 3 Step 4。
   - 如果存進 git 的訊息不合格式，或 git 讀不到 trailer，就回到 Phase 3 Step 1。
