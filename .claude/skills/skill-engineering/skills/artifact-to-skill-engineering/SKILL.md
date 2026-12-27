---
name: artifact-to-skill-engineering
description: 從使用者認可的一份現成的產出檔，反推出做出它的流程與要求，建立或優化產出這種檔案的 skill。使用者拿出一份認可的產出檔，要 skill 以後都做出這種檔案時使用。
---

# SOP

## Phase 1 -- 從現成的產出檔反推出的動作與要求

1. THINK 從現成的產出檔，反推出做出它的動作與對每個動作的要求。
   - 目的：使目標 skill 拿到另一個情境的輸入，也做得出這種檔案
   - 輸入：
     - 現成的產出檔
     - 當初做出它的材料與對話
   - 依照：本 skill 的 [`rules/流程的反推.md`](rules/流程的反推.md)

## Phase 2 -- 做得出這種檔案的 skill、改動方案與流程圖

1. DELEGATE 依目標 skill 是否已有 SOP，執行同一層對應的 skill。
   - 目的：使 SOP、規則與樣板都由原本管它的 skill 撰寫
   - 輸入：
     - Phase 1 Step 1 反推出的動作與要求
     - 現成的產出檔，作為使用者對寫出該檔案那個動作的要求：格式與範例都依照它
   - 交回：
     - 建好或優化好的目標 skill
     - 改動方案
     - 流程圖的路徑
   - if：目標 skill 尚無 SOP
     - then：執行 [`../skill-build-orchestrator/SKILL.md`](../skill-build-orchestrator/SKILL.md)。
   - if：目標 skill 已有 SOP
     - then：執行 [`../skill-optimize-orchestrator/SKILL.md`](../skill-optimize-orchestrator/SKILL.md)，將現成的產出檔與目標 skill 現在的產出不同的地方，作為使用者的不滿意。
2. THINK 檢查 Phase 2 Step 1 交回的目標 skill。
   - 對照：
     - 現成的產出檔
     - Phase 1 Step 1 反推出的動作與要求
   - 檢查項目：
     - 現成的產出檔中，每次都會出現的區塊都在骨架檔中。
     - 範例檔的內容取自現成的產出檔。
     - 每個動作與要求都寫進了目標 skill。
   - if：接手的 skill 依照它自己的子情境交回做不下去的原因
     - then：將原因交回給交辦它的 skill，到此結束。
   - if：前面以外、有不符合的
     - then：帶著那幾處回到 Phase 2 Step 1。
