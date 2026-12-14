---
name: skill-derive-rule
description: 替已寫好的 SOP 中的步驟抽出、展開或修改規則，寫入 RuleFile，並將步驟改為點名這些 RuleFile。對已寫好 SOP 的 skill，使用者要展開、擴充或修改某個步驟須遵守的規則，或要抽出既有的規則時，必須使用此 skill。
---

# SOP

## Phase 1 -- 目標步驟須遵守的規則，每條標明服務的步驟

1. THINK 從目標步驟的描述，抽出尚未寫入 RuleFile 的規則。
   - 目的：使步驟只留下動作
   - 輸入：
     - 目標步驟的描述
     - 交辦時附上的、使用者對目標步驟的要求，視為步驟描述的一部分
   - 依照：本 skill 的 [`rules/規則的抽取.md`](rules/規則的抽取.md)
   - if：抽不出規則、使用者未要求展開或修改規則，且目標步驟已依照本 skill 的 [`rules/步驟的改寫.md`](rules/步驟的改寫.md) 點名收錄它的規則的 RuleFile
     - then：將「這一步無規則可寫」交回給交辦它的 skill，到此結束。
2. RESEARCH 尋訪外部來源的原文中，管到目標步驟的段落。
   - 前提：使用者要展開的規則出自外部來源的規格或標準
   - 目的：作為展開規則的依據
3. THINK 替目標步驟補上或修改規則。
   - 前提：使用者要求展開或修改規則
   - 目的：擋下目標步驟容易出現的錯誤
   - 輸入：
     - Phase 1 Step 1 抽出的規則
     - 目標步驟點名的 RuleFile 中已寫入的規則
     - Phase 1 Step 2 尋訪到的原文段落
   - 依照：本 skill 的 [`rules/規則的展開.md`](rules/規則的展開.md)

## Phase 2 -- 通過格式檢查的 RuleFile

1. DELEGATE 執行同一層的 [`../skill-form-rule/SKILL.md`](../skill-form-rule/SKILL.md)。
   - 前提：有須寫入 RuleFile 的規則
   - 目的：使 RuleFile 的格式由 skill-form-rule 把關
   - 輸入：
     - Phase 1 的規則
     - 每條規則服務的步驟
   - 交回：寫入目標 skill `rules/` 的 RuleFile
2. THINK 檢查 Phase 2 Step 1 交回的 RuleFile。
   - 前提：有須寫入 RuleFile 的規則
   - 對照：Phase 1 的規則
   - 檢查項目：
     - Phase 1 的每條規則都寫入了 RuleFile。
     - 每條規則的意思與 Phase 1 的規則相同。
   - if：有遺漏或意思不同的規則
     - then：帶著那幾條規則回到 Phase 2 Step 1。

## Phase 3 -- 改為點名寫好的 RuleFile、每條規則只留一份的目標 skill

1. WRITE 從目標 skill 的 SKILL.md 中步驟以外的段落與舊的規則檔案，刪除已寫入 RuleFile 的規則。
   - 目的：使每條規則只留一份
   - if：舊的規則檔案中的規則已全部移出
     - then：刪除整份檔案。
2. WRITE 將目標步驟改為點名寫好的 RuleFile。
   - 目的：使目標步驟執行時讀取這些 RuleFile
   - 依照：
     - 本 skill 的 [`rules/步驟的改寫.md`](rules/步驟的改寫.md)
     - 同一層的 [`../skill-form-sop/rules/SOP-步驟寫法.md`](../skill-form-sop/rules/SOP-步驟寫法.md)
3. THINK 逐條檢查抽出與展開的規則、改寫後的步驟與刪除的規則。
   - 對照：
     - 本 skill [`rules/`](rules/) 與 `templates/` 底下的全部檔案
     - 同一層的 [`../skill-form-sop/rules/SOP-步驟寫法.md`](../skill-form-sop/rules/SOP-步驟寫法.md)
   - if：有不符合的
     - then：回到點名那份檔案的步驟。
