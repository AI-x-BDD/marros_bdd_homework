---
name: skill-analyze-root-cause
description: 找出使用者不滿意的 skill 產出，或優化時找出的問題，出在哪個 skill 的哪個部位，並分層提出對策。使用者對某個 skill 的產出不滿意，或優化 skill 時找出了問題，要找出 skill 哪裡出了問題時，必須使用此 skill。
---

# SOP

## Phase 1 -- 指到 skill 部位、附分層對策的根因分析

1. DELEGATE 執行本 skill 的 `scripts/list_skill_relations.py`，傳入要找根因的 skill 和使用者提到的每個 skill 的資料夾，交回它們的 SOP 點名和被點名的 skill，作為重演的範圍。
2. THINK 依照本 skill 的 `rules/根因分析.md`，把預期寫成不變量，順著 Phase 1 Step 1 交回的點名關係，重演或對照相關 skill 的 SOP、規則、樣板、腳本和 `memo/優化預估.md`，找出第一個破壞不變量的 skill 部位。
   - 如果要知道那個部位當初為什麼這樣寫，就讀那個 skill 的 `resources/決定紀錄.md` 記下的來由。
   - 如果決定紀錄沒記，就用 `git log -S '<那個部位的一句原文>' -- <它所在的檔案>` 翻出寫下它的 commit，從 commit 訊息看原因。
   - 如果交回的關係漏了重演時用到的 skill，就帶著漏掉的 skill 回到 Phase 1 Step 1。
3. THINK 依照本 skill 的 `rules/對策.md`，替 Phase 1 Step 2 找到的根因和攔不住的檢查分層擬對策，說先做哪幾層。
4. WRITE 參照本 skill 的 `templates/根因分析.example.md`，照 `templates/根因分析.md` 把 Phase 1 Step 2、3 寫成根因分析，存進 repo 以外的暫存資料夾，讓委派的 skill 和使用者照路徑讀到它，不必重述。
   - 如果委派的 skill 指定了資料夾，就存進那個資料夾。
5. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查根因分析。
   - 如果有不符合的，就回到點名那份檔案的步驟。
