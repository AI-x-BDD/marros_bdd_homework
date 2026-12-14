---
name: commit-changes
description: 把改動照 Conventional Commits 1.0.0 分組，提交成存進 git 的訊息都通過格式檢查的 commit；還沒要提交時，交出之後每次提交要照的 commit 慣例。要把改動提交成 commit、squash 成一則，或一開始就載入 git-conventional-commit 時使用。
---

# SOP

## Phase 1 -- 對照過專案規定、歸納出歷史寫法的 commit 慣例

1. THINK 這次對話還沒對照過專案的規定時，依照本 skill 的 `rules/專案規定的對照.md`，對照 `CLAUDE.md`、`AGENTS.md`、`CONTRIBUTING.md` 和 commitlint 之類的設定檔對 commit 訊息的規定，和規格的標頭語法，決定這次的 commit 照哪一邊寫。
   - 如果衝突又沒寫明照哪一邊，就不提交，把兩邊各要求什麼交回給交辦它的 skill，到此結束。
2. THINK 從 `git log -20 --format='%h %s'` 列出的標頭和 `git log -3 --format=%B` 列出的全文，歸納出專案慣用的型別、scope 和寫法，作為這次寫訊息時照歷史的依據。
   - 如果使用者還沒要提交，例如一開始就載入 git-conventional-commit，就把 Phase 1 Step 1 決定照的寫法和這一步歸納的慣例，連同之後每次提交前都先用 git-conventional-commit 的提醒，交回給交辦它的 skill，讓對話被壓縮後還找得回 git-conventional-commit，到此結束。

## Phase 2 -- 分好組、選好型別、判斷過破壞性變更的 commit 方案

1. THINK 依照本 skill 的 `rules/commit的拆分.md`，把 `git diff --staged`、`git status` 和 `git diff` 列出的改動分成一則或好幾則 commit，每組列出它的檔案，讓每則 commit 只做一種型別的事。
   - 如果沒有任何改動，就把沒有改動可提交的結果交回給交辦它的 skill，到此結束。
2. THINK 依照本 skill 的 `rules/型別的選法.md`，替每一組選型別，讓 CHANGELOG 和版號照型別算得對。
3. THINK 依照本 skill 的 `rules/破壞性變更.md`，判斷每一組有沒有破壞性變更，有的話定好怎麼標，讓要跟著改的人看得到。

## Phase 3 -- 每組各提交一則、存進 git 的訊息通過格式檢查的 commit

1. WRITE 依 Phase 2 的分組，用 `git add <檔案>` 把還沒提交的下一組放進暫存區，讓這則 commit 只帶它那一組的改動。
   - 如果暫存區已經有別組的檔案，就先用 `git restore --staged <檔案>` 移出來。
2. WRITE 依照本 skill 的 `rules/訊息的寫法.md`，參照 `templates/commit訊息.example.md`，複製 `templates/commit訊息.md` 把這一組的訊息寫進暫存的訊息檔，讓 Phase 3 Step 5 用 `git commit -F` 讀它。
3. DELEGATE 執行本 skill 的 `scripts/check_commit_message.py`，傳入訊息檔，和 Phase 2 Step 2 選型別時照的那組型別，交回訊息不合格式、git 讀不到 trailer 的地方和結束碼。
4. THINK 連同 Phase 3 Step 3 交回的問題，對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查這一組的訊息檔。
   - 如果結束碼說讀不到訊息檔，就回到 Phase 3 Step 2 寫出訊息檔。
   - 如果有不符合的，就回到點名那份檔案的步驟。
5. WRITE 用 `git commit -F <訊息檔>` 提交暫存區的改動。
   - 如果是 Phase 3 Step 7 退回來重寫的訊息，就改用 `git commit --amend --only -F <訊息檔>`，只換掉剛提交那則的訊息，暫存區的改動不跟著帶進去。
6. DELEGATE 執行本 skill 的 `scripts/check_commit_message.py`，加上 `--rev HEAD`，交回存進 git 的訊息不合格式、git 讀不到 trailer 的地方和結束碼。
7. THINK 檢查 Phase 3 Step 6 交回的結果通過，Phase 2 的每一組都提交成一則 commit。
   - 如果結束碼說讀不到 commit，就回到 Phase 3 Step 5。
   - 如果存進 git 的訊息不合格式，或 git 讀不到 trailer，就回到 Phase 3 Step 2。
   - 如果 Phase 3 Step 6 交回的結果通過，還有沒提交的組，就回到 Phase 3 Step 1。
