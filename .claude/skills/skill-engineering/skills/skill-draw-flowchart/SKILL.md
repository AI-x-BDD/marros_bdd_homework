---
name: skill-draw-flowchart
description: 把 skill 的 SOP 畫成一份 HTML 流程圖。要看某個 skill 的 SOP 怎麼走，或建立、優化 skill 之後要讓使用者看改好的 SOP 時使用。
---

# SOP

## Phase 1 -- 目標 skill 的 SOP 流程圖

1. DELEGATE 執行本 skill 的 `scripts/draw_sop_flowchart.py`，傳入目標 skill 和它每個子 skill 的 SKILL.md，把它們畫成一份流程圖，交回流程圖的路徑或畫不出來的行，和結束碼。
   - 如果交來了對照的 commit，就加上 `--base` 指到它，讓新增和改寫的步驟上色。
   - 如果交來了流程圖要放的路徑，就加上 `--output` 指到它。
   - 如果沒交來流程圖要放的路徑，就加上 `--output` 指到 repo 以外的暫存資料夾裡的 `流程圖.html`。
2. THINK 依 Phase 1 Step 1 交回的結束碼，檢查每份 SOP 都畫成了流程圖，讓看的人不必讀 SOP，就從交回的路徑看得到它怎麼走。
   - 如果腳本說整份認不出 Phase 或步驟，或那份是入口表，就把那份不是 SOP 格式、要先優化成 SOP 才畫得出來的原因交回給交辦它的 skill，到此結束。
   - 如果結束碼說有畫不出來的行，就只把那幾行交回給交辦它的 skill；腳本沒寫出圖檔，沒有路徑可交。
   - 如果結束碼說讀不到 SKILL.md，就把讀不到的檔案交回給交辦它的 skill，到此結束。
   - 如果結束碼說讀不到對照的 commit，就拿掉 `--base` 回到 Phase 1 Step 1，畫不上色的流程圖。
   - 如果結束碼說寫不進交來的路徑，就改指到 repo 以外的暫存資料夾裡的 `流程圖.html`，回到 Phase 1 Step 1。
   - 如果結束碼說寫不進暫存資料夾，就把寫不進的原因交回給交辦它的 skill，到此結束。
