---
name: skill-analyze-root-cause
description: 找出使用者不滿意的 skill 產出，或優化時找出的問題，出在哪個 skill 的哪個部位，並分層提出對策。使用者對某個 skill 的產出不滿意，或優化 skill 時找出了問題，要找出問題出在 skill 的哪個部位時，必須使用此 skill。
---

# SOP

## Phase 1 -- 指到 skill 部位、附分層對策的根因分析

1. THINK 將每個要找根因的問題的預期，寫成不變量。
   - 目的：作為重演時對照每一步的標準
   - 依照：本 skill 的 [`rules/不變量.md`](rules/不變量.md)
2. DELEGATE 執行本 skill 的 [`scripts/list_skill_relations.py`](scripts/list_skill_relations.py)。
   - 目的：作為重演的範圍
   - 輸入：目標 skill 與使用者提到的每個 skill 的資料夾
   - 交回：
     - 每個 skill 的 SOP 點名的 skill
     - 每個 skill 被哪些 skill 的 SOP 點名
     - 結束碼
3. THINK 沿著點名關係重演或對照相關 skill，找出第一個破壞不變量的 skill 部位。
   - 目的：作為擬定對策的根因
   - 輸入：
     - Phase 1 Step 2 交回的點名關係
     - 相關 skill 的 SOP、規則、樣板與腳本
   - 依照：本 skill 的 [`rules/根因分析.md`](rules/根因分析.md)
   - 對照：Phase 1 Step 1 寫成的不變量
   - if：Phase 1 Step 2 的結束碼表示讀不到 SKILL.md
     - then：將讀不到的資料夾交回給交辦它的 skill，到此結束。
   - if：前面以外、交回的點名關係遺漏了重演用到的 skill
     - then：帶著遺漏的 skill 回到 Phase 1 Step 2。
4. THINK 替 Phase 1 Step 3 找到的根因與攔不住的檢查，擬定分層的對策與先做的層。
   - 目的：使對策解決根因，也不推翻該部位當初要解決的問題
   - 輸入：以 `git log -S '<根因部位的一句原文>' -- <它所在的檔案>` 查出的、該部位當初寫下的理由
   - 依照：本 skill 的 [`rules/對策.md`](rules/對策.md)
5. WRITE 將根因分析寫入 repo 以外的暫存資料夾。
   - 目的：使交辦它的 skill 與使用者依照路徑讀取，不需重述
   - 輸入：Phase 1 Step 1、3、4 的成果
   - 樣板：本 skill 的 [`templates/根因分析.md`](templates/根因分析.md)
   - 範例：本 skill 的 [`templates/根因分析.example.md`](templates/根因分析.example.md)
   - if：交辦它的 skill 指定了資料夾
     - then：寫入該資料夾。
6. THINK 逐條檢查根因分析。
   - 對照：本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
   - if：有不符合的
     - then：回到點名那份檔案的步驟。
