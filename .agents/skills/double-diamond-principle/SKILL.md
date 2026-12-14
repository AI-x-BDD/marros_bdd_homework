---
name: double-diamond-principle
description: 以雙鑽石（Double Diamond：Discover、Define、Develop、Deliver）作為流程閘門，將一個需求帶到需求方確認了問題與方案、scenario 全數通過；brief 與階段記在 Gherkin 的 feature 檔，換 session 也接得上。每個新需求（包括新 feature）在撰寫 scenario 或程式之前，必須先使用此 skill；進行到一半發現問題與原先設想的不同、卡住、收到回饋，或要知道需求做到哪個階段時，也使用此 skill。需求寫的是解法（「加一個按鈕」「改用 X」）而非問題時，尤其須使用。行為不變的修改不使用，例：錯字、文案、修改一個設定值；修 bug 會改變行為，須使用。本 skill 不教設計方法，也不處理組織文化。
---

# SOP

## Phase 1 -- 走到須由需求方拍板或交付完成的需求，與交給需求方的階段檢查

1. DELEGATE 依 Phase 1 Step 2 帶回的成果，或依需求方本次的訊息與 feature 檔的「階段」，執行本 skill 底下對應的子 skill。
   - 目的：使每個階段只讀它自己的那一份 SOP
   - 輸入：
     - 需求原文
     - 需求的 feature 檔
     - 需求方本次的訊息
     - Phase 1 Step 2 帶回的回頭的原因、發現的結果、feature 檔或缺的成果
   - 交回：子 skill 的成果
   - if：只載入本 skill、尚未交來需求
     - then：不交給子 skill，只回覆本 skill 已生效與使用的時機，到此結束。
     - 使用的時機：新需求開工之前、進行到一半發現問題不同或卡住、收到回饋、要知道需求做到哪個階段。
   - if：未帶回成果，且需求方問需求做到哪個階段，或「階段」是交付完成、需求方未帶來回饋
     - then：執行 [`skills/report-stage/SKILL.md`](skills/report-stage/SKILL.md)，交回階段檢查。
   - if：前面以外、未帶回成果、需求已有 feature 檔
     - then：執行 [`skills/judge-requester-input/SKILL.md`](skills/judge-requester-input/SKILL.md)，交回記下拍板的 feature 檔、只有需求方本次的訊息，或需求方本次的訊息與回頭的原因。
   - if：前面以外、未帶回成果、需求尚無 feature 檔
     - then：執行 [`skills/discover-problem/SKILL.md`](skills/discover-problem/SKILL.md)，交回發現的結果、要問需求方的問題，與須先問時的發現的階段檢查。
   - if：帶回要重新界定問題或要開始新的一輪的原因，或帶回「階段」是發現或定義的 feature 檔
     - then：執行 [`skills/discover-problem/SKILL.md`](skills/discover-problem/SKILL.md)，交回發現的結果、要問需求方的問題，與須先問時的發現的階段檢查。
   - if：帶回發現的結果
     - then：執行 [`skills/define-problem/SKILL.md`](skills/define-problem/SKILL.md)，交回寫好 brief、scenario 與「階段」的 feature 檔與定義的階段檢查，或交回要重新界定問題的原因。
   - if：帶回要另擬方案的原因，或帶回「階段」是發展的 feature 檔
     - then：執行 [`skills/develop-options/SKILL.md`](skills/develop-options/SKILL.md)，交回列好取捨與推薦的方案、記下「階段」的 feature 檔與發展的階段檢查，或交回要重新界定問題的原因。
   - if：帶回「階段」是交付的 feature 檔
     - then：執行 [`skills/deliver-option/SKILL.md`](skills/deliver-option/SKILL.md)，交回 scenario 全數通過、記成交付完成的 feature 檔與交付完成的階段檢查，或交回回頭的原因。
   - if：帶回缺的成果
     - then：再執行應交回該成果的子 skill，交回補好的成果。
2. THINK 檢查子 skill 交回了 Phase 1 Step 1 寫明的成果。
   - 對照：Phase 1 Step 1 各子情境寫明的交回內容
   - if：缺了 Phase 1 Step 1 寫明的成果
     - then：帶著缺的成果回到 Phase 1 Step 1。
   - if：子 skill 交回回頭的原因
     - then：帶著回頭的原因回到 Phase 1 Step 1。
   - if：discover-problem 交回發現的結果、未附發現的階段檢查
     - then：帶著發現的結果回到 Phase 1 Step 1。
   - if：前面以外、judge-requester-input 交回 feature 檔或只交回需求方本次的訊息，或 feature 檔的「階段」已往後改成發展或交付
     - then：帶著 feature 檔回到 Phase 1 Step 1。
   - if：前面以外、子 skill 交回了階段檢查
     - then：將階段檢查交給需求方，到此結束。
