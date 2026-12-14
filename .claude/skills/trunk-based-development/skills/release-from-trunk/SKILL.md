---
name: release-from-trunk
description: 交出這次發布要用、建置通過的主幹上的 tag 或發布分支，發布分支上只有從主幹 cherry-pick 過去的修正。要切發布分支、打發布用的 tag，或要把主幹上修好已發布版本 bug 的 commit 帶到發布時使用。
---

# SOP

## Phase 1 -- 這次發布的來源：主幹上的 commit，或帶著主幹的修正、建置通過的發布分支

1. THINK 依照本 skill 的 `rules/發布的來源.md`，從專案的規定、發布分支和 tag，決定這次在主幹上打 tag 發布，還是從發布分支發布，和開發布分支的切點，讓發出去的都是主幹上的程式。
2. WRITE 要開新的發布分支時，從 Phase 1 Step 1 決定的切點開出發布分支，作為這次發布的來源。
3. WRITE 有要帶到發布分支的主幹 commit 時，依照本 skill 的 `rules/修正帶到發布分支.md`，把它們從主幹 cherry-pick 到發布分支，讓發布分支只從主幹拿修正。
4. DELEGATE 有 cherry-pick 時，交給專案的完整建置指令，在發布分支上跑一次，交回建置的結果。
5. THINK 有 cherry-pick 時，檢查發布分支上的建置通過。
   - 如果發布分支缺了修正依賴的主幹 commit，就帶著那些 commit 回到 Phase 1 Step 3。
   - 如果發布分支不缺修正依賴的主幹 commit，要改程式才建置得過，就把失敗的輸出交回給交辦它的 skill，到此結束，讓修正先進主幹。

## Phase 2 -- 這次發布用的 tag 或發布分支，和只留下還在發布的發布分支

1. WRITE 需求方或專案允許發布時，照專案的做法，從 Phase 1 決定的來源發出這次的版本，例如打 tag。
2. WRITE 有不再從它發布的發布分支時，依照本 skill 的 `rules/收發布分支.md`，刪掉它，讓留下的發布分支都還在發布。
3. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查這次發布的來源、發出的版本和刪掉的發布分支。
   - 如果有不符合的，就回到點名那份檔案的步驟。
