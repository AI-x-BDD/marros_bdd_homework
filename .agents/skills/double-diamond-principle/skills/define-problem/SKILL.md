---
name: define-problem
description: 將發現的結果寫成 feature 檔中的 brief、scenario 與「階段」，並附上定義的階段檢查。發現的結果已通過發現階段，要將 brief 寫成需求方看得到的檔案時使用。
---

# SOP

## Phase 1 -- 寫好 brief、scenario 與「階段」的 feature 檔，與定義的階段檢查

1. THINK 判斷 brief 定稿須交給需求方確認，或以告知代替等待。
   - 目的：決定「階段」要記的內容
   - 輸入：
     - 發現時判斷的深淺
     - 待確認的假設
     - 需求方事先給的回答
     - feature 檔原本的「階段」
   - 依照：本 skill 的 [`rules/收斂點的拍板.md`](rules/收斂點的拍板.md)
2. WRITE 將發現的結果與 Phase 1 Step 1 判斷的「階段」寫成需求的 feature 檔。
   - 目的：使需求方對著一份具體的檔案確認，下一個 session 也依照「階段」接著做
   - 依照：本 skill 的 [`rules/feature檔的寫法.md`](rules/feature檔的寫法.md)
   - 樣板：本 skill 的 [`templates/feature檔.feature`](templates/feature檔.feature)
   - 範例：本 skill 的 [`templates/feature檔.example.feature`](templates/feature檔.example.feature)
   - if：feature 檔尚不存在
     - then：複製樣板新增。
   - if：feature 檔已經存在
     - then：依照樣板的結構改寫。
3. WRITE 寫出定義的階段檢查，附上發現時挑出的要問需求方的問題。
   - 目的：使需求方知道 brief 寫在哪個 feature 檔，與這個階段是否須由他確認
   - 樣板：同一層的 [`../report-stage/templates/階段檢查.md`](../report-stage/templates/階段檢查.md)
   - 範例：同一層的 [`../report-stage/templates/階段檢查.example.md`](../report-stage/templates/階段檢查.example.md)
4. THINK 逐條檢查 feature 檔與定義的階段檢查。
   - 對照：
     - 本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
     - 同一層的 [`../report-stage/templates/階段檢查.md`](../report-stage/templates/階段檢查.md)
   - if：撰寫 brief 時發現問題尚未釐清
     - then：將要重新界定問題的原因交回給交辦它的 skill，到此結束。
   - if：前面以外、有不符合的
     - then：回到點名那份檔案的步驟。
