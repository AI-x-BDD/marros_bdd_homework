---
name: double-diamond-principle
description: 用雙鑽石（Double Diamond：Discover、Define、Develop、Deliver）當流程閘門，把一個需求或 feature 帶到需求方確認過問題和方案、scenario 都通過，問題定義和進度記在 Gherkin feature 檔，換 session 也接得上。每個新需求、新 feature 在寫 scenario 或程式之前都先用；做到一半發現問題和當初想的不一樣、卡住、收到回饋，或要知道做到哪個階段時也用。需求寫的是解法（「加一個按鈕」「改用 X」）而不是問題時，尤其要用。行為不變的修改，例如錯字、文案、改一個設定值，不用；修 bug 會改變行為，要用。它不教設計方法，也不處理組織文化。
---

# SOP

## Phase 1 -- 走到要需求方拍板或交付完成的需求，和給需求方的階段檢查

1. DELEGATE 依 Phase 1 Step 2 帶回的去向，沒有去向時依使用者的訊息和這個需求的 feature 檔「階段」，執行本 skill 底下對應的子 skill，把需求的原文、feature 檔、需求方這次的話和帶回的去向交給它，交回它的成果，讓每個階段只讀它自己的那一份 SOP。
   - 如果只載入本 skill、還沒給需求，就不交給子 skill，回一句本 skill 已生效，之後在新需求開工前、做到一半發現問題不同或卡住、收到回饋，和要知道做到哪個階段時會用到，到此結束。
   - 如果使用者問需求做到哪個階段，或接著做的需求已經交付完成、沒帶回饋，就執行 `skills/report-stage/SKILL.md`，交回階段檢查。
   - 如果需求已有 feature 檔，需求方這次帶來的回覆、新資訊或回饋還沒判斷過，就執行 `skills/judge-requester-input/SKILL.md`，交回記好需求方拍板的 feature 檔，或要回頭的階段、原因和需求方的話。
   - 如果帶回的去向是重新界定問題或開新的一輪，或沒有去向、需求還沒有 feature 檔或「階段」是發現或定義，就執行 `skills/discover-problem/SKILL.md`，交回發現的結果、深淺、要問需求方的問題，和要先問時的發現階段檢查。
   - 如果帶回的是過了發現這一關、不必先問的發現結果，就執行 `skills/define-problem/SKILL.md`，交回寫好 brief、scenario 和「階段」的 feature 檔和定義的階段檢查，或要重新界定問題的原因。
   - 如果帶回的去向是另想方案，或沒有去向、「階段」是發展，就執行 `skills/develop-options/SKILL.md`，交回方案和取捨、記好「方案」和「階段」的 feature 檔和發展的階段檢查，或要重新界定問題的原因。
   - 如果沒有去向、「階段」是交付，就執行 `skills/deliver-option/SKILL.md`，交回每個 scenario 的測試結果、記成交付完成的 feature 檔和交付完成的階段檢查，或要回頭的階段和原因。
   - 如果帶回的是缺的地方，就交給交回它的那個子 skill，交回補好的成果。
2. THINK 依照本 skill 的 `rules/關口的檢查.md`，對照 feature 檔的「階段」，檢查 Phase 1 Step 1 交回的成果過了這一關，讓需求只在過關之後往下一個階段走。
   - 如果子 skill 交回要回頭的階段和原因，或過了發現這一關、不必先問的發現結果，就帶著它當去向，回到 Phase 1 Step 1。
   - 如果 judge-requester-input 交回照「階段」接著做的需求方的話，或「階段」往下一關改了，就不帶去向，回到 Phase 1 Step 1。
   - 如果過關要有的東西都齊了，只差需求方回答發現的問題、確認 brief 或選定方案，就把子 skill 交回的階段檢查交給需求方，到此結束。
   - 如果交付完成，或交回的是回報的階段檢查，就把階段檢查交給需求方，到此結束。
   - 如果缺過關要有的東西，或有太早收斂的徵兆，就帶著缺的地方回到 Phase 1 Step 1。
   - 如果子 skill 交回做不下去的原因，例如讀不到 feature 檔，就把原因和它檢查過的地方交給需求方，到此結束。
