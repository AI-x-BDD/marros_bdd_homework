---
name: skill-analyze-root-cause
description: 找出使用者不滿意的 skill 產出，或優化時找出的問題，出在哪個 skill 的哪個部位，並分層提出對策。使用者對某個 skill 的產出不滿意，或優化 skill 時找出了問題，要找出 skill 哪裡出了問題時，必須使用此 skill。
---

# SOP

## Phase 1 -- 指到 skill 部位、附分層對策的根因分析

1. THINK 依照本 skill 的 `rules/不變量.md`，把每個要找根因的問題的預期寫成不變量，作為重演時比對每一步的標準。
2. DELEGATE 執行本 skill 的 `scripts/list_skill_relations.py`，傳入要找根因的 skill 和使用者提到的每個 skill 的資料夾，交回它們的 SOP 點名和被點名的 skill，和結束碼，作為重演的範圍。
3. THINK 依照本 skill 的 `rules/根因分析.md`，順著 Phase 1 Step 2 交回的點名關係，拿 Phase 1 Step 1 的不變量重演或對照相關 skill 的 SOP、規則、樣板和腳本，找出第一個破壞不變量的 skill 部位。
   - 如果 Phase 1 Step 2 的結束碼說讀不到 SKILL.md，就把讀不到的資料夾交回給交辦它的 skill，到此結束。
   - 如果交回的關係漏了重演時用到的 skill，就帶著漏掉的 skill 回到 Phase 1 Step 2。
4. THINK 依照本 skill 的 `rules/對策.md`，參考 `git log -S '<根因部位的一句原文>' -- <它所在的檔案>` 翻出的、那個部位當初寫下的原因，替 Phase 1 Step 3 找到的根因和攔不住的檢查分層擬對策，說先做哪幾層，讓對策解掉根因，也不推翻那個部位當初要解的問題。
5. WRITE 參照本 skill 的 `templates/根因分析.example.md`，照 `templates/根因分析.md` 把 Phase 1 Step 1、3、4 寫成根因分析，存進 repo 以外的暫存資料夾，讓交辦它的 skill 和使用者照路徑讀到它，不必重述。
   - 如果交辦它的 skill 指定了資料夾，就存進那個資料夾。
6. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查根因分析。
   - 如果有不符合的，就回到點名那份檔案的步驟。
