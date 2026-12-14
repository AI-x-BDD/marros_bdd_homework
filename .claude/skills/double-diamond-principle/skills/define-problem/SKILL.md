---
name: define-problem
description: 把發現的結果寫成 feature 檔裡的 brief、驗收的 scenario 和「階段」，附上定義的階段檢查。發現的結果過了關，要把問題定義寫成需求方看得到的檔案時使用。
---

# SOP

## Phase 1 -- 寫好 brief、scenario 和「階段」的 feature 檔，和定義的階段檢查

1. THINK 依照本 skill 的 `rules/收斂點的拍板.md`，從發現的深淺、待確認的假設、需求方事先給的回答，和 feature 檔原本的「階段」，判斷 brief 定稿要交給需求方確認，還是用告知代替等待，作為「階段」要記的樣子。
2. WRITE 依照本 skill 的 `rules/feature檔的寫法.md`，參照 `templates/feature檔.example.feature`，把發現的結果和 Phase 1 Step 1 判斷的「階段」寫成這個需求的 feature 檔，讓需求方看著一份具體的檔案確認，下一個 session 也照「階段」接著做。
   - 如果 feature 檔不存在，就複製 `templates/feature檔.feature` 新增。
   - 如果已經存在，就照 `templates/feature檔.feature` 的結構改寫。
3. WRITE 參照同一層的 `../report-stage/templates/階段檢查.example.md`，照 `../report-stage/templates/階段檢查.md` 寫出定義的階段檢查，附上發現時挑出的問題，讓需求方知道 brief 寫在哪個 feature 檔、這一關要不要他確認。
4. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，和同一層的 `../report-stage/templates/階段檢查.md`，逐條檢查 feature 檔和定義的階段檢查。
   - 如果寫 brief 時發現問題還沒弄清楚，就把要重新界定問題的原因交回給交辦它的 skill，到此結束。
   - 如果問題已經弄清楚，有不符合的，就回到點名那份檔案的步驟。
