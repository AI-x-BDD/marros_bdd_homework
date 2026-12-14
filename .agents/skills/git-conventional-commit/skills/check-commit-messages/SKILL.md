---
name: check-commit-messages
description: 逐則寫明已經提交的 commit 的訊息哪裡不合 Conventional Commits 1.0.0，與如何修改。要檢查自己或他人已經提交的訊息是否符合規格時使用。
---

# SOP

## Phase 1 -- 逐則寫明哪裡不合規格的檢查結果

1. DELEGATE 執行同一層的 [`../commit-changes/scripts/check_commit_message.py`](../commit-changes/scripts/check_commit_message.py)。
   - 輸入：`--rev` 加上使用者要檢查的 commit 或範圍
   - 交回：
     - 訊息不合格式的地方
     - git 讀不到 trailer 的地方
     - 結束碼
2. THINK 檢查使用者要檢查的每則 commit 都已讀到。
   - 對照：Phase 1 Step 1 交回的結束碼
   - if：結束碼表示讀不到 commit
     - then：將讀不到的 commit 或範圍與原因交回給交辦它的 skill，到此結束。
3. THINK 將每則 commit 的問題與改法，逐則寫成檢查結果。
   - 輸入：Phase 1 Step 1 交回的問題
   - 依照：
     - 同一層的 [`../commit-changes/rules/型別的選法.md`](../commit-changes/rules/型別的選法.md)
     - 同一層的 [`../commit-changes/rules/破壞性變更.md`](../commit-changes/rules/破壞性變更.md)
   - 對照：每則 commit 以 `git show <SHA>` 列出的改動
   - 檢查項目：
     - 型別符合 commit 的改動。
     - 破壞性變更的標記符合 commit 的改動。
4. THINK 逐條檢查寫好的檢查結果。
   - 對照：
     - 同一層的 [`../commit-changes/rules/型別的選法.md`](../commit-changes/rules/型別的選法.md)
     - 同一層的 [`../commit-changes/rules/破壞性變更.md`](../commit-changes/rules/破壞性變更.md)
   - if：有 commit 漏判，或有問題未寫改法
     - then：回到 Phase 1 Step 3。
