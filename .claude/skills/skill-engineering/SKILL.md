---
name: skill-engineering
description: 建立或優化 skill，或畫出 skill 的 SOP 流程圖。要建立新的 skill、要從一份滿意的產出檔做出 skill、使用者對某個 skill 的產出不滿意、同一個需求要改動好幾支 skill、要改寫或重構某個 skill、交代自主優化某個 skill，或要看某個 skill 的 SOP 流程圖時，必須使用此 skill。
compatibility: 同一個需求要改動兩支以上的 skill 時，必須與 clarify 放在同一個 skills 資料夾；待使用者決定的事，依照 clarify 的寫法。其他情況不需要。
---

# SOP

## Phase 1 -- 建立或優化好的 skill，或畫好的流程圖

1. DELEGATE 依使用者要做的事，執行本 skill 底下對應的子 skill。
   - 目的：使每種情境只讀它自己的 SOP
   - 交回：子 skill 的成果
   - if：要從一份產出檔建立或優化 skill，使用者要先看到或先修改這份產出檔
     - then：執行 [`skills/skill-refine-artifact/SKILL.md`](skills/skill-refine-artifact/SKILL.md)，交回待使用者審閱的產出檔。
   - else if：要從一份使用者認可的產出檔建立或優化 skill
     - then：執行 [`skills/artifact-to-skill-engineering/SKILL.md`](skills/artifact-to-skill-engineering/SKILL.md)，交回做得出這種檔案的 skill、改動方案與流程圖的路徑。
   - else if：同一個需求要改動兩支以上的 skill，使用者尚未審閱共同改動方案
     - then：執行 [`skills/skill-plan-shared-change/SKILL.md`](skills/skill-plan-shared-change/SKILL.md)，交回待使用者審閱的共同改動方案。
   - else if：使用者認可了共同改動方案，或回答了方案中待決定的事
     - then：執行 [`skills/skill-apply-shared-change/SKILL.md`](skills/skill-apply-shared-change/SKILL.md)，交回改好的每支 skill、改動方案與流程圖的路徑。
   - else if：要建立一個新的 skill
     - then：執行 [`skills/skill-build-orchestrator/SKILL.md`](skills/skill-build-orchestrator/SKILL.md)，交回建好的 skill、改動方案與流程圖的路徑。
   - else if：要優化一個既有的 skill
     - then：執行 [`skills/skill-optimize-orchestrator/SKILL.md`](skills/skill-optimize-orchestrator/SKILL.md)，交回優化好的 skill、改動方案與流程圖的路徑。
   - else if：只要看某個 skill 的 SOP 流程圖
     - then：執行 [`skills/skill-draw-flowchart/SKILL.md`](skills/skill-draw-flowchart/SKILL.md)，交回流程圖的路徑。
2. THINK 檢查 Phase 1 Step 1 交回的成果。
   - 對照：使用者要做的事
   - 檢查項目：
     - 成果是使用者要的那一種。
     - 成果包含使用者要的每一個部分。
   - if：子 skill 交回做不下去的原因
     - then：將原因與它檢查過的地方交給使用者，到此結束。
   - else if：子 skill 交回待使用者審閱的產出檔或共同改動方案
     - then：交給使用者審閱，到此結束；使用者認可後，下一次執行從這份內容往下做。
   - else if：交給了不對的子 skill 或成果缺了部分
     - then：帶著缺的部分回到 Phase 1 Step 1。
   - else
     - then：將成果交給使用者，到此結束。
