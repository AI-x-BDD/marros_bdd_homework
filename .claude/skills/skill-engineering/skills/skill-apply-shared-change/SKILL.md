---
name: skill-apply-shared-change
description: 依照使用者認可的共同改動方案，逐支改好受影響的 skill，並檢查每支的做法一致。使用者認可了共同改動方案，或回答了方案中待決定的事之後使用。
---

# SOP

## Phase 1 -- 都依照共同做法改好的一群 skill，與每支的改動方案和流程圖

1. WRITE 依使用者的回答改好共同改動方案。
   - 前提：使用者選了建議以外的選項，或要求修改方案
   - 目的：使每支 skill 都依照使用者選定的做法修改
   - 輸入：
     - 使用者審閱的共同改動方案
     - 使用者的回答
   - 樣板：同一層的 [`../skill-plan-shared-change/templates/共同改動方案.md`](../skill-plan-shared-change/templates/共同改動方案.md)
   - 範例：同一層的 [`../skill-plan-shared-change/templates/共同改動方案.example.md`](../skill-plan-shared-change/templates/共同改動方案.example.md)
2. WRITE 依共同改動方案，寫出好幾支 skill 共用的檔案。
   - 前提：方案將共用的內容寫在 skill 以外的檔案
   - 目的：使每支 skill 點名時，檔案已經存在
3. DELEGATE 依照共同改動方案的順序，替每支要改的 skill 執行同一層對應的 skill。
   - 目的：使每支 skill 仍由原本管它的流程修改
   - 輸入：
     - 使用者認可的共同改動方案
     - 該支 skill 要改的地方，作為使用者的要求
     - 共同做法，作為使用者指定的做法，文字與位置都不得改變
   - 交回：
     - 改好的 skill
     - 該支 skill 的改動方案與流程圖的路徑
   - if：該支 skill 要新建
     - then：執行 [`../skill-build-orchestrator/SKILL.md`](../skill-build-orchestrator/SKILL.md)。
   - if：該支 skill 已經存在
     - then：執行 [`../skill-optimize-orchestrator/SKILL.md`](../skill-optimize-orchestrator/SKILL.md)。
4. THINK 檢查 Phase 1 Step 3 交回的每支 skill。
   - 對照：使用者認可的共同改動方案
   - 檢查項目：
     - 方案列出的每支 skill，都交回了改好的成果。
     - 共用的檔案已經寫好，內容與方案相同。
     - 共同做法的位置與文字，在每支 skill 中都相同。
     - 方案未列出的 skill，未被改動。
   - if：有一支 skill 交回做不下去的原因，或套不上共同做法
     - then：將原因、已改好的與尚未改的 skill 交回給交辦它的 skill，到此結束。
   - if：前面以外、共用的檔案漏寫或內容不同
     - then：回到 Phase 1 Step 2。
   - if：前面以外、有漏改或做法不一致的 skill
     - then：帶著那幾支回到 Phase 1 Step 3。
   - if：前面以外、改到了方案未列出的 skill
     - then：還原那幾支 skill 的改動。
