---
name: skill-derive-rule
description: 替已寫好的 SOP 的步驟整理出要遵守的規則，寫成 RuleFile。就已撰寫好的SOP skill，使用者想要針對某步驟去展開、擴充該步驟需要遵守的規則，或者是提取已存在的規則時，就必須要使用此skill。
---

> 狀態：**未驗證**（2026-12-04）。

# SOP

## Phase 1 -- 收齊目標步驟規則的 RuleFile

1. THINK 依照本 skill 的 `rules/規則的抽取.md`，抽出目標步驟已有、但還沒寫進 RuleFile 的規則，讓步驟只留下動作。
2. RESEARCH 使用者要展開的規則出自外部的規格或標準時，尋訪原文裡管到目標步驟的段落，作為展開規則的依據。
3. THINK 使用者要展開規則時，依照本 skill 的 `rules/規則的展開.md`，替目標步驟補上還沒有的規則，擋下目標步驟容易犯的錯。
4. WRITE 把 Phase 1 Step 1、3 的規則寫進目標 skill `rules/` 底下的 RuleFile，讓目標步驟執行時才讀到它們。
5. THINK 對照 Phase 1 Step 1、3 的規則，檢查寫好的 RuleFile 每條都收進去了、意思沒有走樣；有漏掉或走樣的，回到 Phase 1 Step 4。

## Phase 2 -- 通過檢查的 RuleFile，和改為點名它們的步驟

1. WRITE 從步驟以外的段落和舊規則檔，刪掉已收進 RuleFile 的規則，讓每條規則只留一份；舊規則檔搬空了，整份刪掉。
2. WRITE 依照本 skill 的 `rules/步驟的改寫.md`，把目標步驟改為點名寫好的 RuleFile，讓這一步執行時讀到它們。
3. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查抽出和展開的規則，以及改寫後的步驟；有不符合的，回到點名那份檔案的步驟。
