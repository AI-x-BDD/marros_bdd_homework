---
name: deliver-option
description: 將 feature 檔中選定的方案試做、做成正式的程式，scenario 全數通過後記成交付完成，並附上交付完成的階段檢查。feature 檔的「階段」是交付時使用。
---

# SOP

## Phase 1 -- scenario 全數通過、記成交付完成的 feature 檔，與交付完成的階段檢查

1. WRITE 寫出交付的階段檢查。
   - 前提：本 session 從交付階段接手
   - 目的：使需求方知道從哪裡接著做
   - 樣板：同一層的 [`../report-stage/templates/階段檢查.md`](../report-stage/templates/階段檢查.md)
   - 範例：同一層的 [`../report-stage/templates/階段檢查.example.md`](../report-stage/templates/階段檢查.example.md)
2. WRITE 以小規模試做 feature 檔中選定的方案。
   - 目的：使行不通的地方在做成正式的程式之前就顯現
3. THINK 檢查 Phase 1 Step 2 試做的結果是否行得通。
   - 依照：同一層的 [`../judge-requester-input/rules/回頭的時機.md`](../judge-requester-input/rules/回頭的時機.md)
   - if：試做的結果屬於方案做不到
     - then：將要另擬方案的原因交回給交辦它的 skill，到此結束。
   - if：試做的結果屬於問題本身尚未釐清
     - then：將要重新界定問題的原因交回給交辦它的 skill，到此結束。
4. DELEGATE 將選定的方案交給專案的開發流程，做成正式的程式。
   - 輸入：
     - 選定的方案
     - feature 檔的 scenario
     - 範圍的限制：scenario 以外的新點子不做
   - 交回：每個 scenario 的測試結果
5. THINK 檢查 Phase 1 Step 4 交回的測試結果。
   - 對照：feature 檔的 scenario
   - if：做成正式的程式時發現 brief 錯了或漏了
     - then：將要重新界定問題的原因交回給交辦它的 skill，到此結束。
   - if：前面以外、有 scenario 無對應的測試、未執行或未通過
     - then：回到 Phase 1 Step 4。
6. WRITE 將 feature 檔的「階段」改成交付完成。
   - 目的：使下一個 session 知道需求已經做完
   - 樣板：同一層的 [`../define-problem/templates/feature檔.feature`](../define-problem/templates/feature檔.feature)
   - 範例：同一層的 [`../define-problem/templates/feature檔.example.feature`](../define-problem/templates/feature檔.example.feature)
7. WRITE 寫出交付完成的階段檢查。
   - 目的：使需求方從「已有」看到 scenario 的測試結果
   - 樣板：同一層的 [`../report-stage/templates/階段檢查.md`](../report-stage/templates/階段檢查.md)
   - 範例：同一層的 [`../report-stage/templates/階段檢查.example.md`](../report-stage/templates/階段檢查.example.md)
8. THINK 逐條檢查 feature 檔與交付完成的階段檢查。
   - 對照：
     - 本 skill `rules/` 與 `templates/` 底下的全部檔案
     - 同一層的 [`../define-problem/templates/feature檔.feature`](../define-problem/templates/feature檔.feature)
     - 同一層的 [`../report-stage/templates/階段檢查.md`](../report-stage/templates/階段檢查.md)
   - if：有不符合的
     - then：回到點名那份檔案的步驟。
