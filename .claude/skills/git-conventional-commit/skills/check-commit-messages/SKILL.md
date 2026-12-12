---
name: check-commit-messages
description: 逐則寫明已經提交的 commit 訊息哪裡不合 Conventional Commits 1.0.0、該怎麼改。要檢查自己或別人已經提交的 commit 訊息合不合規格時使用。
---

# SOP

## Phase 1 -- 交給使用者、逐則寫明哪裡不合規格的檢查結果

1. DELEGATE 執行同一層的 `../commit-changes/scripts/check_commit_message.py`，加上 `--rev` 和使用者要檢查的 commit 或範圍，交回訊息不合格式、git 讀不到 trailer 的地方和結束碼。
2. THINK 依 Phase 1 Step 1 交回的結束碼，檢查使用者要檢查的每則 commit 都讀到了，讓檢查結果不會把沒讀到的 commit 算成合規格。
   - 如果結束碼說讀不到 commit，就把讀不到的 commit 或範圍和原因交給使用者，到此結束。
3. THINK 連同 Phase 1 Step 1 交回的問題，依照同一層的 `../commit-changes/rules/型別的選法.md`、`../commit-changes/rules/破壞性變更.md`，對照每則 commit 用 `git show <SHA>` 看到的改動，判斷型別和破壞性變更的標記對不對，寫成逐則列出問題和改法的檢查結果。
4. THINK 對照 Phase 1 Step 3 點名的規則，逐條檢查交給使用者的檢查結果。
   - 如果有 commit 漏判，或問題沒寫改法，就回到 Phase 1 Step 3。
