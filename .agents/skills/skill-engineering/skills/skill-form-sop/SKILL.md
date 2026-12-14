---
name: skill-form-sop
description: 將使用者要的流程寫成 skill 的 SOP，並將 SOP 用到的領域詞寫入詞彙表。撰寫 skill 的流程（SOP）時，必須使用此 skill。
---

# SOP

## Phase 1 -- 設計好的 SOP

1. THINK 將使用者要求的流程切成 Phase 與子 skill。
   - 目的：使每個 skill 只有一份走一條路的 SOP，每個 Phase 交出一個看得到的成果
   - 依照：本 skill 的 [`rules/SOP-Phase劃分.md`](rules/SOP-Phase劃分.md)
   - if：目標 skill 已經存在
     - then：連同它現有的流程一起切。
2. THINK 擬定每個 Phase 的步驟。
   - 目的：使代理一步只做一件寫得清楚的事
   - 輸入：
     - 外觀 skill 的 `詞彙表.md`
     - skill-engineering 的 [`詞彙表.md`](../../詞彙表.md)
   - 依照：
     - 本 skill 的 [`rules/SOP-步驟寫法.md`](rules/SOP-步驟寫法.md)
     - 本 skill 的 [`rules/文句的寫法.md`](rules/文句的寫法.md)
3. THINK 替步驟安排回頭、DELEGATE 與交付前的檢查。
   - 目的：使出錯時知道回到哪一步，交付物也都檢查過
   - 依照：本 skill 的 [`rules/SOP-流程控制.md`](rules/SOP-流程控制.md)
4. THINK 安排每一步點名的檔案。
   - 目的：使執行時 context 中只有這一步要用的內容
   - 依照：本 skill 的 [`rules/SOP-按需載入.md`](rules/SOP-按需載入.md)

## Phase 2 -- 通過格式檢查的 SKILL.md、子 skill 的 SKILL.md 與詞彙表

1. WRITE 將設計寫成目標 skill 的 SKILL.md。
   - 目的：使代理依照 SKILL.md 執行
   - 樣板：本 skill 的 [`templates/SKILL-SOP.md`](templates/SKILL-SOP.md)
   - 範例：本 skill 的 [`templates/SKILL-SOP.example.md`](templates/SKILL-SOP.example.md)
   - if：目標 SKILL.md 已經存在
     - then：依照樣板的結構改寫，併入設計的舊流程段落與 `sops/` 底下的 SOP 一併刪除。
2. WRITE 將每個子 skill 的 SOP 寫成目標 skill 的 `skills/<子 skill>/SKILL.md`。
   - 前提：設計拆出了子 skill
   - 目的：使代理只讀選定情境的那一份
   - 樣板：本 skill 的 [`templates/SKILL-SOP.md`](templates/SKILL-SOP.md)
   - 範例：本 skill 的 [`templates/SKILL-SOP.example.md`](templates/SKILL-SOP.example.md)
3. WRITE 將 SOP 新用到的領域概念詞加入外觀 skill 的 `詞彙表.md`。
   - 前提：SOP 用到外觀 skill 的詞彙表未收錄的領域概念詞
   - 目的：使外觀 skill 與它的子 skill 用同一個詞指同一個概念
   - 樣板：本 skill 的 [`templates/詞彙表.md`](templates/詞彙表.md)
   - 範例：本 skill 的 [`templates/詞彙表.example.md`](templates/詞彙表.example.md)
   - if：外觀 skill 尚無 `詞彙表.md`
     - then：依照樣板新增。
4. THINK 逐條檢查目標 SKILL.md、子 skill 的 SKILL.md 與詞彙表。
   - 對照：
     - 本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
     - 外觀 skill 的 `詞彙表.md`
     - skill-engineering 的 [`詞彙表.md`](../../詞彙表.md)
   - if：有不符合的
     - then：回到點名那份檔案的步驟。
