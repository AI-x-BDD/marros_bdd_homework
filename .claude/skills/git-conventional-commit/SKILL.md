---
name: git-conventional-commit
description: 依照 Conventional Commits 1.0.0 提交、修正訊息或撤回的 git commit，或逐則寫明哪裡不合規格的檢查結果，使工具依照型別算出 CHANGELOG 與版號。每次要 git commit、撰寫或修改 commit 的訊息、squash、amend、revert 之前，必須先使用此 skill；只改一行也須使用。檢查他人寫的 commit 的訊息是否符合規格時，也使用此 skill。
---

# SOP

## Phase 1 -- 依照規格提交、換好訊息或撤回的 commit，尚未要提交時的 commit 慣例，或逐則寫明哪裡不合規格的檢查結果

1. DELEGATE 依使用者要做的事，執行本 skill 底下對應的子 skill。
   - 目的：使每種情境只讀它自己的 SOP
   - 交回：子 skill 的成果
   - 如果要將改動提交成 commit，或先載入本 skill、尚未要提交，就執行 [`skills/commit-changes/SKILL.md`](skills/commit-changes/SKILL.md)，交回提交好的 commit，或尚未要提交時的 commit 慣例。
     - 例：squash 成一則 commit。
     - 例：其他流程走到提交的那一步。
   - 如果要修正已經提交、寫錯型別或訊息的 commit，就執行 [`skills/reword-commit/SKILL.md`](skills/reword-commit/SKILL.md)，交回換好訊息的 commit。
   - 如果要撤回之前的 commit，就執行 [`skills/revert-commit/SKILL.md`](skills/revert-commit/SKILL.md)，交回撤回 commit。
   - 如果要檢查已經提交的訊息是否符合規格，就執行 [`skills/check-commit-messages/SKILL.md`](skills/check-commit-messages/SKILL.md)，交回逐則寫明哪裡不合規格的檢查結果。
2. THINK 檢查 Phase 1 Step 1 交回的成果。
   - 對照：使用者要做的事
   - 檢查項目：
     - 成果是使用者要的那一種。
     - 成果包含使用者要的每一個部分。
   - 如果交給了對的子 skill、它交回做不下去的原因或須由使用者決定或處理的事，就將它交給使用者，到此結束。
     - 例：無改動可提交。
     - 例：讀不到要檢查的 commit。
     - 例：專案的規定與規格衝突。
     - 例：寫錯的 commit 已推上共用的分支。
     - 例：改寫更早的 commit，須等使用者同意。
   - 如果前面以外、交給了不對的子 skill，或成果缺了使用者要的部分，就帶著缺的部分回到 Phase 1 Step 1。
