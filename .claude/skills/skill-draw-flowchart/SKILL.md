---
name: skill-draw-flowchart
description: 把 skill 的 SOP 畫成一份 HTML 流程圖。要看某個 skill 的 SOP 怎麼走，或要看 SOP 和某個 commit 比起來改了哪些步驟時使用。
---

# SOP

## Phase 1 -- 使用者要看的 skill 的 SOP 流程圖

1. DELEGATE 執行本 skill 的 `scripts/draw_sop_flowchart.py`，傳入使用者要看的 skill 和它每個子 skill 的 SKILL.md，把它們畫成一份流程圖，交回流程圖的路徑，或畫不出來的行。
   - 如果使用者給了對照的 commit，就加上 `--base` 指到它，讓新增和改寫的步驟上色。
   - 如果使用者給了流程圖要放的路徑，就加上 `--output` 指到它；沒給，就指到 repo 以外的暫存資料夾。
2. THINK 依 Phase 1 Step 1 交回的結束碼，檢查每份 SOP 都畫成了流程圖，讓使用者不必讀 SOP，就從交回的路徑看得到它怎麼走。
   - 如果腳本說整份認不出 Phase 或步驟，就告訴使用者那份不是 SOP 格式、要先優化成 SOP 才畫得出來。
   - 如果腳本列出畫不出來的行，就把那幾行連同流程圖的路徑告訴使用者。
