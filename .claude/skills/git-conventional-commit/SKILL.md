---
name: git-conventional-commit
description: 照 Conventional Commits 1.0.0 提交、修正或撤回的 git commit，或逐則寫明哪裡不合規格的檢查結果，讓工具照型別算出 CHANGELOG 和版號。每次要 git commit、寫或修改 commit 訊息、squash、amend、revert 之前都先用，就算只是一行小改動也要用；檢查別人寫的 commit 訊息合不合規格時也用。
---

# SOP

## Phase 1 -- 照規格提交、換好訊息或撤回的 commit，還沒要提交時的 commit 慣例，或逐則寫明哪裡不合規格的檢查結果

1. DELEGATE 依使用者要做的事，執行本 skill 底下對應的子 skill，交回它的成果，讓每種情境只讀它自己的那一份 SOP。
   - 如果要把改動提交成 commit，包括 squash 成一則、別的流程走到提交的那一步，或先載入本 skill、還沒要提交，就執行本 skill 的 `skills/commit-changes/SKILL.md`，交回提交好的 commit，或還沒要提交時的 commit 慣例。
   - 如果要改掉已經提交、型別或訊息寫錯的 commit，就執行 `skills/reword-commit/SKILL.md`，交回換好訊息的 commit。
   - 如果要撤回之前的 commit，就執行 `skills/revert-commit/SKILL.md`，交回撤回的 commit。
   - 如果要檢查已經提交的 commit 訊息合不合規格，就執行 `skills/check-commit-messages/SKILL.md`，交回逐則寫明哪裡不合規格的檢查結果。
2. THINK 對照使用者要做的事，檢查 Phase 1 Step 1 交回的成果是使用者要的那一種、也交齊了。
   - 如果交給了對的子 skill，它交回做不下去的原因，或要使用者決定或處理的事，例如沒有改動可提交、讀不到要檢查的 commit、專案規定和規格衝突、寫錯的 commit 已經推上去，或改寫更早的 commit 要等使用者同意，就把它交給使用者，到此結束。
   - 如果交給了不對的子 skill，或對的子 skill 交回的 commit、commit 慣例或檢查結果缺了使用者要的部分，就帶著缺的地方回到 Phase 1 Step 1。
