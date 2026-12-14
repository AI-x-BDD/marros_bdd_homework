---
name: skill-draw-flowchart
description: 將 skill 的 SOP 畫成一份 HTML 流程圖。要查看某個 skill 的 SOP 流程圖，或建立、優化 skill 之後要向使用者呈現改好的 SOP 時使用。
---

# SOP

## Phase 1 -- 目標 skill 的 SOP 流程圖

1. DELEGATE 以本 skill 的 [`scripts/draw_sop_flowchart.py`](scripts/draw_sop_flowchart.py) 將 SKILL.md 畫成一份流程圖。
   - 輸入：目標 skill 與它每個子 skill 的 SKILL.md
   - 交回：
     - 流程圖的路徑，或畫不出來的行
     - 結束碼
   - 目的：使讀者不需讀 SOP，從流程圖即可看出 SOP 的走向
   - 如果交來了對照的 commit，就加上 `--base` 指到該 commit，使新增或改寫的步驟與子情境上色。
   - 如果交來了流程圖的存放路徑，就加上 `--output` 指到該路徑。
   - 如果未交來流程圖的存放路徑，就加上 `--output` 指到 repo 以外的暫存資料夾中的 `流程圖.html`。
2. THINK 檢查每份 SOP 都畫成了流程圖。
   - 對照：Phase 1 Step 1 交回的結束碼
   - 如果腳本表示某一份整份認不出 Phase 或步驟，或是入口表，就將「該份不是 SOP 格式，須先優化成 SOP 才畫得出來」交回給交辦它的 skill，到此結束。
   - 如果前面以外、結束碼表示有畫不出來的行，就只將那幾行交回給交辦它的 skill，到此結束。
   - 如果結束碼表示讀不到 SKILL.md，就將讀不到的檔案交回給交辦它的 skill，到此結束。
   - 如果結束碼表示讀不到對照的 commit，就刪除 `--base`，回到 Phase 1 Step 1 畫不上色的流程圖。
   - 如果結束碼表示寫不進交來的路徑，就將 `--output` 改指到 repo 以外的暫存資料夾中的 `流程圖.html`，回到 Phase 1 Step 1。
   - 如果結束碼表示寫不進暫存資料夾，就將寫不進的原因交回給交辦它的 skill，到此結束。
