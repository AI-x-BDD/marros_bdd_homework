---
name: trunk-based-development
description: 照主幹開發（Trunk-Based Development）把程式碼改動小步整合進隨時能發布的主幹、從主幹發布，每個進主幹的 commit 都不弄壞建置。每次要開分支、commit、push、合併、把分支合回 main 之前都先用；改動大到一天做不完、要修發布分支或 production 的 bug、要切發布分支或打 tag、好幾個 agent 或 worktree 同時在改、CI 紅了、或想推上去看 CI 結果時也用，就算只是一行小改動也要用。
---

# SOP

## Phase 1 -- 整合進主幹或發布好的改動和整合紀錄，或交給需求方審查、決定的事和待命的說明

1. THINK 對照需求方這次的要求，判斷交代了要改什麼沒有，讓還不知道要改什麼時，不跑 git、不改檔案。
   - 如果還沒交代，就用一句話告訴需求方這個 skill 已經生效，會在開工前、進主幹前和進主幹後用到，到此結束。
2. DELEGATE 依需求方這次要做的事，執行本 skill 底下對應的子 skill，交回它的成果，讓每種情境只讀它自己的那一份 SOP。
   - 如果要把程式碼改動整合進主幹，例如開分支、commit、合併、push，包括一天做不完的改動、大規模改名、好幾個 agent 同時在改、主幹或 CI 紅了，或要在主幹修好主幹上也有的已發布版本 bug、改好送審過的改動，而改動還沒審查通過、需求方還沒說這個階段做完可以進主幹，prepare-change-for-trunk 也還沒交回不必送審，就執行 `skills/prepare-change-for-trunk/SKILL.md`，交回同步到最新主幹、每個 commit 都建置過的改動，要不要送審，這次整合照的規定和整合紀錄，或要需求方決定的事。
   - 如果送審的改動審查通過、需求方說這個階段做完可以進主幹，或 prepare-change-for-trunk 交回不必送審，就執行 `skills/merge-into-trunk/SKILL.md`，把那些改動、規定和整合紀錄交給它，交回進了主幹的 commit 和補好的整合紀錄，或同步之後建置失敗的 commit，或要需求方決定的事。
   - 如果要修已發布版本的 bug，還不知道主幹上有沒有修好它，就執行 `skills/reproduce-bug-on-trunk/SKILL.md`，交回主幹上重現得了的 bug、主幹上修好它的 commit，或重現不出來的結果。
   - 如果要切發布分支、打發布用的 tag，或要把主幹上修好已發布版本 bug 的 commit 帶到發布，就執行 `skills/release-from-trunk/SKILL.md`，交回這次發布的 tag 或發布分支，或要先在主幹修好的建置失敗，或要需求方決定的事。
3. THINK 對照需求方這次的要求，和 Phase 1 Step 2 交給子 skill 的每一件事，檢查交對了子 skill，每一件都交回了對應的成果。
   - 如果有不符合的，子 skill 還沒進主幹、送審、發布或刪掉分支，就帶著不符合的地方回到 Phase 1 Step 2。
   - 如果有不符合的，子 skill 已經進了主幹、送審、發布或刪掉分支，就把不符合的地方和交回的成果、整合紀錄交給需求方，到此結束。
4. THINK 檢查 Phase 1 Step 2 交回的成果裡有沒有要需求方決定的事，讓需求方還沒決定的事不往下做。
   - 如果有，例如要求和主幹開發衝突、主幹是別人弄壞的、看起來是錯的測試，或主幹上重現不出來的 bug，就把它們連同交回的其他成果和整合紀錄交給需求方，到此結束。
5. THINK 依 Phase 1 Step 2 交回的成果，決定接著交給哪個子 skill，或交給需求方。
   - 如果 prepare-change-for-trunk 交回要送審，就把它送審的方式、改動和整合紀錄交給需求方，到此結束。
   - 如果 prepare-change-for-trunk 交回不必送審，就帶著交回的改動回到 Phase 1 Step 2。
   - 如果 reproduce-bug-on-trunk 交回主幹上重現得了的 bug，或 release-from-trunk 交回要先在主幹修好的建置失敗，就帶著重現的結果或失敗的輸出回到 Phase 1 Step 2，先在主幹修好它。
   - 如果 reproduce-bug-on-trunk 交回主幹上修好它的 commit，或這次要修的是已發布版本的 bug、merge-into-trunk 交回進了主幹的 commit、工作計畫裡的增量都進了主幹，就帶著主幹上修好這個 bug 的 commit 回到 Phase 1 Step 2，帶到發布。
   - 如果 merge-into-trunk 交回同步之後建置失敗的 commit，就帶著它和失敗的輸出回到 Phase 1 Step 2，修好再送審。
   - 如果 merge-into-trunk 交回進了主幹的 commit，工作計畫裡還有沒進主幹的增量，就回到 Phase 1 Step 2。
   - 如果要進主幹的都進了主幹、要發布的都發布了，就把交回的成果和整合紀錄交給需求方，整合紀錄附在回覆最後，到此結束。
