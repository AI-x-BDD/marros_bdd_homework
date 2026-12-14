---
name: develop-options
description: 針對 feature 檔中的 brief 擬出有真正取捨的方案並推薦其中一個，記下 feature 檔的「方案」與「階段」，並附上發展的階段檢查。brief 已確認或已告知、要擬定方案，或選定的方案要更換時使用。
---

# SOP

## Phase 1 -- 列好取捨與推薦的方案、記下「階段」的 feature 檔，與發展的階段檢查

1. THINK 針對 feature 檔中的 brief，擬出方案、各方案的取捨與推薦的方案。
   - 目的：使需求方選得出方案
   - 輸入：
     - feature 檔中的 brief
     - 需求方本次的訊息，或要另擬方案的原因
   - 依照：
     - 本 skill 的 [`rules/方案的發散.md`](rules/方案的發散.md)
     - 同一層的 [`../discover-problem/rules/試做的界線.md`](../discover-problem/rules/試做的界線.md)
   - if：brief 錯了或漏了
     - then：將要重新界定問題的原因交回給交辦它的 skill，到此結束。
2. THINK 判斷方案選定須交給需求方選，或以告知代替等待。
   - 目的：決定「方案」與「階段」要記的內容
   - 依照：
     - 同一層的 [`../discover-problem/rules/深淺的判斷.md`](../discover-problem/rules/深淺的判斷.md)
     - 同一層的 [`../define-problem/rules/收斂點的拍板.md`](../define-problem/rules/收斂點的拍板.md)
3. WRITE 在 feature 檔記下 Phase 1 Step 2 判斷的「方案」與「階段」。
   - 目的：使下一個 session 依照「階段」接著做
   - 樣板：同一層的 [`../define-problem/templates/feature檔.feature`](../define-problem/templates/feature檔.feature)
   - 範例：同一層的 [`../define-problem/templates/feature檔.example.feature`](../define-problem/templates/feature檔.example.feature)
   - if：以告知代替等待，或需求方事先選了方案
     - then：寫上選定的「方案」，並將「階段」改成交付。
   - if：須等需求方選
     - then：刪除「方案」，並將「階段」記成發展。
4. WRITE 寫出發展的階段檢查。
   - 目的：使需求方看到每個方案的取捨與推薦的方案
   - 樣板：同一層的 [`../report-stage/templates/階段檢查.md`](../report-stage/templates/階段檢查.md)
   - 範例：同一層的 [`../report-stage/templates/階段檢查.example.md`](../report-stage/templates/階段檢查.example.md)
5. THINK 逐條檢查方案、feature 檔與發展的階段檢查。
   - 對照：
     - 本 skill [`rules/`](rules/) 與 `templates/` 底下的全部檔案
     - Phase 1 Step 1、2、3、4 點名的同一層檔案
   - if：有不符合的
     - then：回到點名那份檔案的步驟。
