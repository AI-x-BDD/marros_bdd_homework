---
name: deliver-option
description: 把 feature 檔裡選定的方案試做、做成正式的程式，scenario 全數通過後記成交付完成，附上交付完成的階段檢查。feature 檔的「階段」是交付時使用。
---

# SOP

## Phase 1 -- scenario 全數通過、記成交付完成的 feature 檔，和交付完成的階段檢查

1. WRITE 這個 session 從交付接手時，參照同一層的 `../report-stage/templates/階段檢查.example.md`，照 `../report-stage/templates/階段檢查.md` 寫出交付的階段檢查，讓需求方知道從哪裡接著做。
2. WRITE 小規模試做 feature 檔裡選定的方案，讓行不通的地方在做成正式的程式之前就看得出來。
3. THINK 依照同一層的 `../judge-requester-input/rules/回頭的時機.md`，檢查 Phase 1 Step 2 試做的結果行不行得通。
   - 如果選定的方案行不通，就把要另想方案的原因交回給交辦它的 skill，到此結束。
   - 如果行不通是因為問題本身沒弄清楚，就把要重新界定問題的原因交回給交辦它的 skill，到此結束。
4. DELEGATE 把選定的方案和 feature 檔的 scenario 交給專案自己的開發流程，做成正式的程式，scenario 以外的新點子不做，交回每個 scenario 的測試結果。
5. THINK 對照 feature 檔的 scenario，檢查 Phase 1 Step 4 交回的測試結果。
   - 如果有 scenario 沒有對應的測試、沒跑過或沒通過，就回到 Phase 1 Step 4。
   - 如果做的時候發現 brief 的問題定義錯了或漏了，就把要重新界定問題的原因交回給交辦它的 skill，到此結束。
6. WRITE 參照同一層的 `../define-problem/templates/feature檔.example.feature`，照 `../define-problem/templates/feature檔.feature` 的結構，把 feature 檔的「階段」改成交付完成，讓下一個 session 知道這個需求做完了。
7. WRITE 參照同一層的 `../report-stage/templates/階段檢查.example.md`，照 `../report-stage/templates/階段檢查.md` 寫出交付完成的階段檢查，讓需求方從「已有」看到 scenario 的測試結果。
8. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，和同一層的 `../judge-requester-input/rules/回頭的時機.md`、`../define-problem/templates/feature檔.feature`、`../report-stage/templates/階段檢查.md`，逐條檢查 feature 檔和交付的階段檢查。
   - 如果有不符合的，就回到點名那份檔案的步驟。
