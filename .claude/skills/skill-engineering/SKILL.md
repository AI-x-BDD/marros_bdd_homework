---
name: skill-engineering
description: 建好或優化好 skill，或畫出 skill 的 SOP 流程圖。要建立新的 skill，或使用者對某個 skill 的表現不滿意、要改寫或重構它、交代自主優化它，或想看某個 skill 的 SOP 流程圖時，必須使用此 skill。
---

# SOP

## Phase 1 -- 建好或優化好的 skill，或畫好的流程圖

1. DELEGATE 依使用者要做的事，執行本 skill 底下對應的子 skill，交回它的成果，讓每種情境只讀它自己的那一份 SOP。
   - 如果要建立一個新的 skill，就執行本 skill 的 `skills/skill-build-orchestrator/SKILL.md`，交回建好的 skill，和改動方案、流程圖的路徑。
   - 如果要優化一個既有的 skill，使用者說了哪裡不滿意，或交代自主優化，就執行 `skills/skill-optimize-orchestrator/SKILL.md`，交回優化好的 skill，和改動方案、流程圖的路徑。
   - 如果要同時建立或優化好幾個 skill，就執行 `skills/skill-batch-orchestrator/SKILL.md`，交回各自的分支和結果。
   - 如果不建立也不優化，只看某個 skill 的 SOP 流程圖，就執行 `skills/skill-draw-flowchart/SKILL.md`，交回流程圖的路徑。
2. THINK 對照使用者要做的事，檢查 Phase 1 Step 1 交回的成果是使用者要的那一種、也交齊了。
   - 如果子 skill 交回做不下去的原因，例如不是 SOP 格式、讀不到檔案，或沒找到要優化的問題，就把原因和它檢查過的地方交給使用者，到此結束。
   - 如果交給了不對的子 skill，或成果缺了使用者要的部分，就帶著缺的地方回到 Phase 1 Step 1。
