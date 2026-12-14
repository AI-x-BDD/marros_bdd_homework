---
name: reword-commit
description: 將型別或訊息寫錯的 commit，換成依照 Conventional Commits 1.0.0 撰寫、存進 git 後通過格式檢查的訊息；無法自行改寫時，交出新的訊息，與須由使用者處理或決定的事。要修正已經提交、寫錯型別或訊息的 commit 時使用。
---

# SOP

## Phase 1 -- 通過格式檢查的新的訊息

1. THINK 定出寫錯的地方，與正確的型別、破壞性變更的標記。
   - 目的：作為新的訊息要修正的內容
   - 輸入：`git show <SHA>` 列出的訊息與改動
   - 依照：
     - 同一層的 [`../commit-changes/rules/型別的選法.md`](../commit-changes/rules/型別的選法.md)
     - 同一層的 [`../commit-changes/rules/破壞性變更.md`](../commit-changes/rules/破壞性變更.md)
2. WRITE 將新的訊息寫入訊息檔。
   - 目的：交給 Phase 3 Step 1 換掉寫錯的訊息
   - 依照：同一層的 [`../commit-changes/rules/訊息的寫法.md`](../commit-changes/rules/訊息的寫法.md)
   - 樣板：同一層的 [`../commit-changes/templates/commit訊息.md`](../commit-changes/templates/commit訊息.md)
   - 範例：同一層的 [`../commit-changes/templates/commit訊息.example.md`](../commit-changes/templates/commit訊息.example.md)
3. DELEGATE 執行同一層的 [`../commit-changes/scripts/check_commit_message.py`](../commit-changes/scripts/check_commit_message.py)。
   - 輸入：訊息檔
   - 交回：
     - 訊息不合格式的地方
     - git 讀不到 trailer 的地方
     - 結束碼
4. THINK 逐條檢查新的訊息。
   - 對照：
     - Phase 1 Step 3 交回的問題
     - Phase 1 Step 1、2 點名的規則與樣板
   - if：結束碼表示讀不到訊息檔
     - then：回到 Phase 1 Step 2 寫出訊息檔。
   - if：前面以外、有不符合的
     - then：回到點名那份檔案的步驟。

## Phase 2 -- 判斷過能否自行改寫的寫錯的 commit

1. THINK 判斷寫錯的 commit 能否自行改寫。
   - 目的：使改寫不會換掉他人或使用者手上的 SHA
   - 輸入：
     - `git branch -r --contains <SHA>` 列出的結果
     - `git tag --contains <SHA>` 列出的結果
     - `git log --oneline <SHA>..HEAD` 列出的結果
   - 依照：本 skill 的 [`rules/改寫歷史的界線.md`](rules/改寫歷史的界線.md)
   - if：寫錯的 commit 已推上共用的分支或已發布
     - then：不改寫，將哪一則、哪裡寫錯與 Phase 1 的新的訊息交回給交辦它的 skill，到此結束。
   - if：前面以外、須等使用者同意才能改寫
     - then：將 Phase 1 的新的訊息與改寫後 SHA 會跟著變的 commit 交回給交辦它的 skill，由使用者決定，到此結束。

## Phase 3 -- 換好訊息、存進 git 的訊息通過格式檢查的 commit

1. WRITE 以 `git commit --amend --only -F <訊息檔>` 換掉最後一則 commit 的訊息。
   - 目的：只換掉訊息，不將暫存區的改動帶進 commit
   - if：寫錯的是更早的 commit
     - then：以 `git rebase -i <SHA>^` 換掉它的訊息。
     - `GIT_SEQUENCE_EDITOR` 將待辦清單中那一則改成 `edit`。
     - rebase 在那一則停下時，依照最後一則的做法換掉訊息。
     - 換掉後，以 `git rebase --continue` 接回後面的 commit。
2. DELEGATE 執行同一層的 [`../commit-changes/scripts/check_commit_message.py`](../commit-changes/scripts/check_commit_message.py)。
   - 輸入：`--rev` 加上換好訊息的那則 commit
   - 交回：
     - 存進 git 的訊息不合格式的地方
     - git 讀不到 trailer 的地方
     - 結束碼
3. THINK 檢查換好訊息的 commit。
   - 對照：Phase 3 Step 2 交回的結果
   - 檢查項目：
     - 存進 git 的訊息通過格式檢查。
     - 換掉的只有那則 commit 的訊息。
   - if：結束碼表示讀不到 commit
     - then：回到 Phase 3 Step 1。
   - if：存進 git 的訊息不合格式，或 git 讀不到 trailer
     - then：回到 Phase 1 Step 2。
