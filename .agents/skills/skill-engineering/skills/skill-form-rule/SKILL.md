---
name: skill-form-rule
description: 將使用者或其他 skill 交來的規則，寫成每條都附好壞示範、附規則分工圖的 RuleFile。撰寫 skill 的 rules/ 底下的 RuleFile 時，必須使用此 skill。
---

# SOP

## Phase 1 -- 通過格式檢查的 RuleFile

1. THINK 將交來的規則依服務的步驟，分配到目標 skill `rules/` 底下已有或新開的 RuleFile。
   - 目的：使每個步驟只讀到它要用的規則
   - 依照：本 skill 的 [`rules/RuleFile-檔案範圍.md`](rules/RuleFile-檔案範圍.md)
2. THINK 擬定每份 RuleFile 中每條規則的名稱與說明。
   - 目的：使依照規則做事的人，看產出就能判斷是否做到
   - 輸入：
     - 外觀 skill 的 `詞彙表.md`
     - skill-engineering 的 [`詞彙表.md`](../../詞彙表.md)
   - 依照：
     - 本 skill 的 [`rules/RuleFile-規則寫法.md`](rules/RuleFile-規則寫法.md)
     - 同一層的 [`../skill-form-sop/rules/文句的寫法.md`](../skill-form-sop/rules/文句的寫法.md)
3. THINK 畫出每份 RuleFile 的規則分工圖。
   - 目的：使讀者看出每條規則管的範圍互不重疊
   - 依照：本 skill 的 [`rules/RuleFile-分工圖.md`](rules/RuleFile-分工圖.md)
4. THINK 替每條規則設計好壞示範。
   - 目的：使讀者從對照看出規則管的是哪裡
   - 依照：本 skill 的 [`rules/RuleFile-示範寫法.md`](rules/RuleFile-示範寫法.md)
5. WRITE 將設計寫成目標 skill `rules/` 底下的 RuleFile。
   - 目的：使目標 skill 的步驟點名它
   - 樣板：本 skill 的 [`templates/RuleFile.md`](templates/RuleFile.md)
   - 範例：本 skill 的 [`templates/RuleFile.example.md`](templates/RuleFile.example.md)
   - if：RuleFile 尚不存在
     - then：複製樣板撰寫。
   - if：RuleFile 已經存在
     - then：依照樣板的結構改寫。
6. WRITE 將 RuleFile 新用到的領域概念詞加入外觀 skill 的 `詞彙表.md`。
   - 前提：RuleFile 用到外觀 skill 的詞彙表未收錄的領域概念詞
   - 目的：使外觀 skill 與它的子 skill 用同一個詞指同一個概念
   - 樣板：同一層的 [`../skill-form-sop/templates/詞彙表.md`](../skill-form-sop/templates/詞彙表.md)
   - 範例：同一層的 [`../skill-form-sop/templates/詞彙表.example.md`](../skill-form-sop/templates/詞彙表.example.md)
   - if：外觀 skill 尚無 `詞彙表.md`
     - then：依照樣板新增。
7. DELEGATE 執行本 skill 的 [`scripts/check_rulefile_structure.py`](scripts/check_rulefile_structure.py)。
   - 輸入：寫好的 RuleFile
   - 交回：
     - 不符合骨架結構的地方
     - 結束碼
8. THINK 逐條檢查寫好的 RuleFile 與詞彙表。
   - 對照：
     - Phase 1 Step 7 交回的結構問題
     - 本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
     - 同一層的 [`../skill-form-sop/rules/文句的寫法.md`](../skill-form-sop/rules/文句的寫法.md)
     - 同一層的 [`../skill-form-sop/templates/詞彙表.md`](../skill-form-sop/templates/詞彙表.md)
     - 外觀 skill 的 `詞彙表.md`
     - skill-engineering 的 [`詞彙表.md`](../../詞彙表.md)
   - if：結束碼表示讀不到 RuleFile
     - then：回到 Phase 1 Step 5 寫出那份 RuleFile。
   - if：前面以外、有不符合的
     - then：回到點名那份檔案的步驟。
