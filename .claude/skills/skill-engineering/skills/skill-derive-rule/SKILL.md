---
name: skill-derive-rule
description: 替已寫好的 SOP 的步驟抽出、展開或修改規則，寫進 RuleFile，再把步驟改為點名它們。就已撰寫好的SOP skill，使用者想要針對某步驟去展開、擴充、修改該步驟需要遵守的規則，或者是提取已存在的規則時，就必須要使用此skill。
---

# SOP

## Phase 1 -- 目標步驟要遵守的規則，各自標明服務的步驟

1. THINK 依照本 skill 的 `rules/規則的抽取.md`，把交辦時附上的使用者對目標步驟的要求當成步驟描述的一部分，抽出還沒寫進 RuleFile 的規則，讓步驟只留下動作。
   - 如果抽不出規則、使用者沒要展開或修改規則，目標步驟也已經照本 skill 的 `rules/步驟的改寫.md` 點名收著它規則的 RuleFile，就把這一步沒有規則可寫交回給交辦它的 skill，到此結束。
2. RESEARCH 使用者要展開的規則出自外部的規格或標準時，尋訪原文裡管到目標步驟的段落，作為展開規則的依據。
3. THINK 使用者要展開或修改規則時，依照本 skill 的 `rules/規則的展開.md`，替目標步驟補上或改好規則，不論是新的還是已經寫進 RuleFile 的，擋下目標步驟容易犯的錯。

## Phase 2 -- 通過格式檢查的 RuleFile

1. DELEGATE 有要寫的規則時，執行同一層的 `../skill-form-rule/SKILL.md`，把 Phase 1 的規則連同各自服務的步驟交給它，交回寫進目標 skill `rules/` 的 RuleFile，讓 RuleFile 的格式由它把關。
2. THINK 有要寫的規則時，對照 Phase 1 的規則，檢查 Phase 2 Step 1 交回的 RuleFile 每條都收進去了、意思沒有走樣。
   - 如果有漏掉或走樣的，就帶著那幾條回到 Phase 2 Step 1。

## Phase 3 -- 改為點名寫好的 RuleFile、每條規則只留一份的目標 skill

1. WRITE 從步驟以外的段落和舊規則檔，刪掉已收進 RuleFile 的規則，讓每條規則只留一份。
   - 如果舊規則檔搬空了，就整份刪掉。
2. WRITE 依照本 skill 的 `rules/步驟的改寫.md`，把目標步驟改為點名寫好的 RuleFile，讓這一步執行時讀到它們。
3. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查抽出和展開的規則、改寫後的步驟和刪掉的規則。
   - 如果有不符合的，就回到點名那份檔案的步驟。
