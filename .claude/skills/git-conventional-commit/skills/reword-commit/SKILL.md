---
name: reword-commit
description: 把型別或訊息寫錯的 commit，換成照 Conventional Commits 1.0.0 寫、存進 git 後通過格式檢查的訊息；不能自己改寫時，交出新的訊息和要使用者處理或決定的事。要改掉已經提交、型別或訊息寫錯的 commit 時使用。
---

# SOP

## Phase 1 -- 通過格式檢查的新訊息

1. THINK 依照同一層的 `../commit-changes/rules/型別的選法.md`、`../commit-changes/rules/破壞性變更.md`，從 `git show <SHA>` 列出的訊息和改動找出寫錯的地方，定出正確的型別和破壞性變更的標記。
2. WRITE 依照同一層的 `../commit-changes/rules/訊息的寫法.md`，參照 `../commit-changes/templates/commit訊息.example.md`，複製 `../commit-changes/templates/commit訊息.md` 把新的訊息寫進暫存的訊息檔，讓 Phase 3 Step 1 用它換掉寫錯的訊息。
3. DELEGATE 執行同一層的 `../commit-changes/scripts/check_commit_message.py`，傳入訊息檔，交回訊息不合格式、git 讀不到 trailer 的地方和結束碼。
4. THINK 連同 Phase 1 Step 3 交回的問題，對照 Phase 1 Step 1、2 點名的規則和樣板，逐條檢查新的訊息。
   - 如果結束碼說讀不到訊息檔，就回到 Phase 1 Step 2 寫出訊息檔。
   - 如果有不符合的，就回到點名那份檔案的步驟。

## Phase 2 -- 判斷過能不能自己改寫的寫錯的 commit

1. THINK 依照本 skill 的 `rules/改寫歷史的界線.md`，從 `git branch -r --contains <SHA>`、`git tag --contains <SHA>` 和 `git log --oneline <SHA>..HEAD` 列出的結果，判斷寫錯的 commit 能不能自己改寫，讓改寫不會換掉別人或使用者手上的 SHA。
   - 如果已經推上共用的分支或已經發布，就不改寫，把哪一則、哪裡寫錯和 Phase 1 的新訊息交回給交辦它的 skill，到此結束。
   - 如果還沒推上共用的分支、也還沒發布，但要等使用者同意才能改寫，就把 Phase 1 的新訊息，和改寫後 SHA 會跟著變的 commit 交回給交辦它的 skill，讓使用者決定，到此結束。

## Phase 3 -- 換好訊息、存進 git 的訊息通過格式檢查的 commit

1. WRITE 用 `git commit --amend --only -F <訊息檔>` 換掉最後一則的訊息，暫存區的改動不跟著帶進去。
   - 如果寫錯的是更早的 commit，就用 `git rebase -i <SHA>^` 換掉它的訊息：`GIT_SEQUENCE_EDITOR` 把待辦清單裡那一則改成 `edit`，在它停下來時照最後一則的做法換掉，讓 `git rebase --continue` 接回後面的 commit。
2. DELEGATE 執行同一層的 `../commit-changes/scripts/check_commit_message.py`，加上 `--rev` 和換好訊息的那則 commit，交回存進 git 的訊息不合格式、git 讀不到 trailer 的地方和結束碼。
3. THINK 檢查 Phase 3 Step 2 交回的結果通過，換掉的只有那則 commit 的訊息。
   - 如果結束碼說讀不到 commit，就回到 Phase 3 Step 1。
   - 如果存進 git 的訊息不合格式，或 git 讀不到 trailer，就回到 Phase 1 Step 2。
