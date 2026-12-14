---
name: discover-problem
description: 列出一個需求的受影響的人與情境、背後的問題與待確認的假設，並挑出要問需求方的問題。開始一個新需求、需求方回答了發現階段要問的問題，或要回頭重新界定問題時使用。
---

# SOP

## Phase 1 -- 發現的結果、要問需求方的問題，與須先問時的發現的階段檢查

1. THINK 判斷第一顆鑽石的深淺是快速確認或完整跑。
   - 目的：決定先問需求方，或第一則回覆即將 brief 寫進 feature 檔
   - 輸入：
     - 需求原文
     - 需求所屬、已確認的上層 brief
   - 依照：本 skill 的 [`rules/深淺的判斷.md`](rules/深淺的判斷.md)
2. THINK 列出受影響的人與情境、需求背後的問題，與對原因的猜測。
   - 目的：作為 brief 的材料
   - 輸入：
     - 需求原文
     - 需求方本次的訊息
     - 需求的 feature 檔
     - 相關的程式、資料或錯誤紀錄
   - 依照：
     - 本 skill 的 [`rules/發現的發散.md`](rules/發現的發散.md)
     - 本 skill 的 [`rules/試做的界線.md`](rules/試做的界線.md)
3. THINK 將 Phase 1 Step 2 的猜測分為要問需求方的問題與待確認的假設。
   - 目的：使需求方只回答最可能改變方向的事
   - 依照：本 skill 的 [`rules/要問需求方的問題.md`](rules/要問需求方的問題.md)
   - if：需求方已回答過某個猜測
     - then：依照回答將該猜測寫成事實。
     - 該猜測不列為要問需求方的問題。
     - 記下依照的是需求方的回答，供之後的階段檢查說明。
   - if：需求方尚未回答某個猜測、並交代「不用問，直接做」
     - then：將該猜測留作待確認的假設。
     - 該猜測不列為要問需求方的問題。
     - 記下跳過了發現階段要問需求方的問題，供之後的階段檢查說明。
4. WRITE 寫出發現的階段檢查，附上 Phase 1 Step 3 挑出的要問需求方的問題。
   - 前提：深淺是完整跑、需求尚無 feature 檔、Phase 1 Step 3 挑出了要問需求方的問題
   - 目的：使需求方先回答，再寫 brief
   - 樣板：同一層的 [`../report-stage/templates/階段檢查.md`](../report-stage/templates/階段檢查.md)
   - 範例：同一層的 [`../report-stage/templates/階段檢查.example.md`](../report-stage/templates/階段檢查.example.md)
5. THINK 逐條檢查發現的結果、要問需求方的問題與發現的階段檢查。
   - 對照：
     - 本 skill [`rules/`](rules/) 與 `templates/` 底下的全部檔案
     - 同一層的 [`../report-stage/templates/階段檢查.md`](../report-stage/templates/階段檢查.md)
   - if：有不符合的
     - then：回到點名那份檔案的步驟。
