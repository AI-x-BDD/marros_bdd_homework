---
name: skill-derive-template
description: 替已寫好的 SOP 中產出檔案的步驟，抽出、約束或修改產出檔的格式，或修改範例，寫成樣板，並將該步驟改為點名樣板。針對 SOP 已寫好的 skill，使用者要約束或修改某一步產出檔的格式、修改範例，或抽出既有的格式時，必須使用此 skill。
---

# SOP

## Phase 1 -- 目標步驟的產出檔須依照的格式，各自標明產出該檔的步驟

1. THINK 抽出目標步驟的產出檔尚未寫成樣板的格式。
   - 目的：使步驟與 RuleFile 不再各自描述同一個結構
   - 輸入：
     - 目標步驟
     - 交辦時附上的、使用者對目標步驟的要求，視為步驟描述的一部分
   - 依照：本 skill 的 [`rules/格式的抽取.md`](rules/格式的抽取.md)
   - if：抽不出格式、使用者未要求約束或修改格式或範例，且目標步驟已依照本 skill 的 [`rules/步驟的改寫.md`](rules/步驟的改寫.md) 點名收有產出檔格式的樣板
     - then：將「這一步無格式可寫」交回給交辦它的 skill，到此結束。
2. RESEARCH 尋訪外部標準的原文中，這種產出檔的結構。
   - 前提：使用者要的格式出自外部的標準
   - 目的：作為展開格式的依據
3. THINK 替目標步驟的產出檔補上或改好格式。
   - 前提：使用者要求約束或修改格式
   - 目的：使每次的產出檔都有讀者要用的區塊
   - 輸入：
     - Phase 1 Step 1 抽出的格式
     - 目標步驟的產出檔已寫成樣板的格式
   - 依照：本 skill 的 [`rules/格式的展開.md`](rules/格式的展開.md)

## Phase 2 -- 通過格式檢查的樣板

1. DELEGATE 執行同一層的 [`../skill-form-template/SKILL.md`](../skill-form-template/SKILL.md)。
   - 前提：有待寫成樣板的格式，或有使用者要改的範例
   - 目的：使樣板的格式由 skill-form-template 把關
   - 輸入：
     - Phase 1 的格式
     - 使用者要改的範例
     - 產出這些檔案的目標步驟
   - 交回：寫入目標 skill `templates/` 的骨架檔與範例檔
2. THINK 檢查 Phase 2 Step 1 交回的樣板。
   - 前提：有待寫成樣板的格式，或有使用者要改的範例
   - 對照：
     - Phase 1 的格式
     - 使用者要改的範例
   - 檢查項目：
     - 樣板涵蓋 Phase 1 的每一項格式。
     - 樣板涵蓋使用者要改的每一處範例。
     - 樣板的結構與 Phase 1 的格式一致。
   - if：有遺漏或結構不一致的地方
     - then：帶著那幾處回到 Phase 2 Step 1。

## Phase 3 -- 目標步驟改為點名寫好的樣板、格式只留一份的目標 skill

1. WRITE 從目標 SKILL.md 步驟以外的段落與舊的規則檔案中，刪除已收進樣板的格式描述。
   - 目的：使格式只留一份
   - if：有 RuleFile 或舊的規則檔案只剩已收進樣板的格式描述
     - then：刪除整份檔案。
2. WRITE 將目標步驟改為點名寫好的骨架檔與範例檔。
   - 目的：使這一步依照樣板寫出產出檔
   - 依照：
     - 本 skill 的 [`rules/步驟的改寫.md`](rules/步驟的改寫.md)
     - 同一層的 [`../skill-form-sop/rules/SOP-步驟寫法.md`](../skill-form-sop/rules/SOP-步驟寫法.md)
3. DELEGATE 執行同一層的 [`../skill-form-rule/SKILL.md`](../skill-form-rule/SKILL.md)。
   - 前提：RuleFile 仍留有已收進樣板的格式描述
   - 目的：使規則的編號與示範，由 skill-form-rule 依照 RuleFile 的格式改好
   - 輸入：
     - 仍留有這些格式描述的 RuleFile
     - 待刪除的格式描述
   - 交回：刪除格式描述後的 RuleFile
4. THINK 逐條檢查抽出與展開的格式、改寫後的步驟與刪除的格式描述。
   - 對照：
     - 本 skill [`rules/`](rules/) 與 `templates/` 底下的全部檔案
     - 同一層的 [`../skill-form-sop/rules/SOP-步驟寫法.md`](../skill-form-sop/rules/SOP-步驟寫法.md)
   - if：Phase 3 Step 3 交回的 RuleFile 仍留有待刪除的格式描述
     - then：帶著那幾處回到 Phase 3 Step 3。
   - if：前面以外、有不符合的
     - then：回到點名那份檔案的步驟。
