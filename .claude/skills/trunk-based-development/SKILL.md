---
name: trunk-based-development
description: 依照主幹開發（Trunk-Based Development），使程式碼的改動以小步進入隨時可以發布的主幹、從主幹發布，且每個進主幹的 commit 都不使建置失敗。每次要開分支、commit、push、合併，或將分支合回 main 之前，必須使用此 skill；改動大到一天做不完、要修發布分支或 production 的 bug、要切發布分支或打 tag、多個 agent 或 worktree 同時在改、CI 是紅的，或想推送後看 CI 的結果時，也必須使用；只改一行也同樣使用。
---

# SOP

## Phase 1 -- 進主幹或已發布的改動與整合紀錄、交給需求方審查或決定的事，或待命的說明

1. THINK 判斷需求方是否已交代本次要改什麼。
   - 目的：尚不知道要改什麼時，不執行 git、不修改檔案
   - 輸入：需求方本次的要求
   - if：需求方尚未交代要改什麼
     - then：以一句話告訴需求方本 skill 已經生效，將在開工前、進主幹前與進主幹後使用，到此結束。
2. DELEGATE 依需求方本次要做的事，執行本 skill 底下對應的子 skill。
   - 目的：使每種情境只讀它自己的那一份 SOP
   - 交回：子 skill 的成果
   - if：改動尚未準備好進主幹
     - then：執行 [`skills/prepare-change-for-trunk/SKILL.md`](skills/prepare-change-for-trunk/SKILL.md)，交回同步到最新主幹、每個 commit 都建置過的改動，與是否送審、本次整合依照的規定、整合紀錄，或須由需求方決定的事。
     - 例：要開分支。
     - 例：要 commit。
     - 例：改動一天做不完。
     - 例：大規模改名。
     - 例：多個 agent 同時在改。
     - 例：主幹或 CI 是紅的。
     - 例：要修改送審過的改動。
     - 例：要在主幹修好主幹上也有的已發布版本的 bug。
   - if：改動已準備好進主幹
     - then：執行 [`skills/merge-into-trunk/SKILL.md`](skills/merge-into-trunk/SKILL.md)，交給它這些改動、規定與整合紀錄，交回進主幹的 commit 與補好的整合紀錄、同步後建置失敗的 commit，或須由需求方決定的事。
     - 例：送審的改動審查通過。
     - 例：需求方判定這個階段做完、可以進主幹。
     - 例：prepare-change-for-trunk 交回不需送審。
   - if：要修已發布版本的 bug、尚不知道主幹上是否已修好
     - then：執行 [`skills/reproduce-bug-on-trunk/SKILL.md`](skills/reproduce-bug-on-trunk/SKILL.md)，交回主幹上重現得出的 bug、主幹上修好該 bug 的 commit，或重現不出的結果。
   - if：要切發布分支、打發布用的 tag，或要將主幹上修好已發布版本 bug 的 commit 帶到發布
     - then：執行 [`skills/release-from-trunk/SKILL.md`](skills/release-from-trunk/SKILL.md)，交回本次發布的 tag 或發布分支、須先在主幹修好的建置失敗，或須由需求方決定的事。
3. THINK 檢查 Phase 1 Step 2 交給的子 skill 與交回的成果。
   - 對照：
     - 需求方本次的要求
     - Phase 1 Step 2 交給子 skill 的每一件事
   - 檢查項目：
     - 交給的子 skill 符合需求方本次要做的事。
     - 交給子 skill 的每一件事，都交回了對應的成果。
   - if：有不符合的、子 skill 尚未進主幹、送審、發布或刪除分支
     - then：帶著不符合的地方回到 Phase 1 Step 2。
   - if：前面以外、有不符合的
     - then：將不符合的地方、交回的成果與整合紀錄交給需求方，到此結束。
4. THINK 依 Phase 1 Step 2 交回的成果，決定接著交給哪個子 skill 或需求方。
   - 目的：
     - 需求方尚未決定的事，不往下做
     - 使需求方要的改動都進主幹，要發布的也都發布
   - if：子 skill 依照自己的子情境，交回須由需求方決定的事
     - then：將這些事連同交回的其他成果與整合紀錄交給需求方，到此結束。
   - if：前面以外、reproduce-bug-on-trunk 交回重現不出的結果
     - then：將該結果交給需求方，到此結束。
   - if：前面以外、prepare-change-for-trunk 交回須送審
     - then：將送審的方式、改動與整合紀錄交給需求方，到此結束。
   - if：前面以外、prepare-change-for-trunk 交回不需送審
     - then：帶著交回的改動回到 Phase 1 Step 2，進主幹。
   - if：前面以外、reproduce-bug-on-trunk 交回主幹上重現得出的 bug
     - then：帶著重現的結果回到 Phase 1 Step 2，先在主幹修好。
   - if：前面以外、reproduce-bug-on-trunk 交回主幹上修好該 bug 的 commit
     - then：帶著該 commit 回到 Phase 1 Step 2，帶到發布。
   - if：前面以外、release-from-trunk 交回須先在主幹修好的建置失敗
     - then：帶著失敗的輸出回到 Phase 1 Step 2，先在主幹修好。
   - if：前面以外、merge-into-trunk 交回同步後建置失敗的 commit
     - then：帶著該 commit 與失敗的輸出回到 Phase 1 Step 2，修好後再送審。
   - if：前面以外、merge-into-trunk 交回進主幹的 commit、工作計畫中還有尚未進主幹的增量
     - then：回到 Phase 1 Step 2。
   - if：前面以外、merge-into-trunk 交回進主幹的 commit、本次修的是已發布版本的 bug
     - then：帶著主幹上修好這個 bug 的 commit 回到 Phase 1 Step 2，帶到發布。
   - if：前面以外、要進主幹的都已進主幹、要發布的都已發布
     - then：將交回的成果與整合紀錄交給需求方，整合紀錄附在回覆的最後，到此結束。
