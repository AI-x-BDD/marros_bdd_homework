---
name: git-conventional-commit
description: 依照 Conventional Commits 1.0.0 提交、修正訊息或撤回的 git commit，或逐則寫明哪裡不合規格的檢查結果，使工具依照型別算出 CHANGELOG 與版號。每次要 git commit、撰寫或修改 commit 的訊息、squash、amend、revert 之前，必須先使用此 skill；只改一行也須使用。檢查他人寫的 commit 的訊息是否符合規格時，也使用此 skill。
---

# SOP

## Phase 1 -- 依照規格提交、換好訊息或撤回的 commit，尚未要提交時的 commit 慣例，或逐則寫明哪裡不合規格的檢查結果

1. DELEGATE 依使用者要做的事，執行本 skill 底下對應的子 skill。
   - 目的：使每種情境只讀它自己的 SOP
   - 交回：子 skill 的成果
   - if：要將改動提交成 commit，或先載入本 skill、尚未要提交
     - then：執行 [`skills/commit-changes/SKILL.md`](skills/commit-changes/SKILL.md)，交回提交好的 commit，或尚未要提交時的 commit 慣例。
     - 例：squash 成一則 commit。
     - 例：其他流程走到提交的那一步。
   - if：要修正已經提交、寫錯型別或訊息的 commit
     - then：執行 [`skills/reword-commit/SKILL.md`](skills/reword-commit/SKILL.md)，交回換好訊息的 commit。
   - if：要撤回之前的 commit
     - then：執行 [`skills/revert-commit/SKILL.md`](skills/revert-commit/SKILL.md)，交回撤回 commit。
   - if：要檢查已經提交的訊息是否符合規格
     - then：執行 [`skills/check-commit-messages/SKILL.md`](skills/check-commit-messages/SKILL.md)，交回逐則寫明哪裡不合規格的檢查結果。
2. THINK 檢查 Phase 1 Step 1 交回的成果。
   - 對照：使用者要做的事
   - 檢查項目：
     - 成果是使用者要的那一種。
     - 成果包含使用者要的每一個部分。
   - if：交給了對的子 skill、它依照自己的子情境交回、到此結束
     - then：將交回的事交給使用者，到此結束。
   - if：前面以外、交給了不對的子 skill，或成果缺了使用者要的部分
     - then：帶著缺的部分回到 Phase 1 Step 1。
