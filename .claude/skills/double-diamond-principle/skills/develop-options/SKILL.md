---
name: develop-options
description: 針對 feature 檔裡的 brief 擬出有真正取捨的方案、推薦其中一個，記好 feature 檔的「方案」和「階段」，附上發展的階段檢查。brief 已確認或已告知、要想做法，或選定的方案要換時使用。
---

# SOP

## Phase 1 -- 列好取捨和推薦的方案、記好「階段」的 feature 檔，和發展的階段檢查

1. THINK 依照本 skill 的 `rules/方案的發散.md` 和同一層的 `../discover-problem/rules/試做的界線.md`，針對 feature 檔裡的 brief，連同需求方這次的話或要另想方案的原因，擬出方案、各自的取捨和推薦的那一個，讓需求方選得出來。
2. THINK 依照同一層的 `../discover-problem/rules/深淺的判斷.md` 和 `../define-problem/rules/收斂點的拍板.md`，判斷方案選定要交給需求方選，還是用告知代替等待，作為「方案」和「階段」要記的樣子。
3. WRITE 參照同一層的 `../define-problem/templates/feature檔.example.feature`，照 `../define-problem/templates/feature檔.feature` 的結構，在 feature 檔記好 Phase 1 Step 2 判斷的「方案」和「階段」，讓下一個 session 照「階段」接著做。
   - 如果用告知代替等待，或需求方事先選了，就寫上選定的「方案」，「階段」改成交付。
   - 如果要等需求方選，就拿掉「方案」，「階段」記成發展。
4. WRITE 參照同一層的 `../report-stage/templates/階段檢查.example.md`，照 `../report-stage/templates/階段檢查.md` 寫出發展的階段檢查，讓需求方看到每個方案的取捨和推薦的那一個。
5. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，和 Phase 1 Step 1、2、3、4 點名的同一層檔案，逐條檢查方案、feature 檔和發展的階段檢查。
   - 如果擬方案時發現 brief 的問題定義錯了或漏了，就把要重新界定問題的原因交回給交辦它的 skill，到此結束。
   - 如果有不符合的，就回到點名那份檔案的步驟。
