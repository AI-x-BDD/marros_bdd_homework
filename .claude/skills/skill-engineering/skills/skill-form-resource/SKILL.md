---
name: skill-form-resource
description: 把建立或優化 skill 時定下的決定，連同為什麼、來源和誰確認，寫成 skill 之 resources/ 底下的決定紀錄，並從它產生第二級網頁。建立或優化 skill 時定下了決定、要記下它的來由，或撰寫 skill 之 resources/ 底下的檔案時，必須使用此 skill。
---

# SOP

## Phase 1 -- 通過格式檢查的決定紀錄，和從它產生的第二級網頁

1. THINK 把交來的決定擬成決定紀錄的條目，讓之後建立、優化目標 skill 時，不必翻當初的對話就知道每個決定為什麼這樣定、誰確認的、寫進了哪裡。
2. WRITE 參照本 skill 的 `templates/決定紀錄.example.md`，把條目寫進目標 skill 的 `resources/決定紀錄.md`，留給之後建立、優化目標 skill 時讀。
   - 如果 `resources/決定紀錄.md` 不存在，就複製 `templates/決定紀錄.md` 新增。
   - 如果已經存在、同一個決定還沒有一條，就照樣板的結構加進去。
   - 如果同一個決定已經有一條，就改寫那一條。
3. WRITE 專案寫明了第二級網頁放在哪個資料夾、那個網站還沒登記目標 skill 的網頁時，照網站頁面清單裡現有的寫法，把目標 skill 的網頁登記進去，讓網站的書架連得到它。
4. DELEGATE 專案寫明了第二級網頁放在哪個資料夾時，執行本 skill 的 `scripts/render_resources_page.py`，傳入目標 skill 的資料夾，加上 `--site` 指到那個資料夾，讓給人讀的網頁從決定紀錄產生、不另寫一份，交回寫好的網頁，或點名了卻不存在的檔案、看不懂的行、還沒登記的網頁。
5. THINK 依 Phase 1 Step 4 交回的結束碼，對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查寫好的決定紀錄和網頁。
   - 如果有點名了卻不存在的檔案，就帶著那幾條決定回到 Phase 1 Step 1，改正它們的「落在」。
   - 如果有看不懂的行，就回到 Phase 1 Step 2。
   - 如果網頁還沒登記，就回到 Phase 1 Step 3。
   - 如果有其他不符合的，就回到點名那份檔案的步驟。
