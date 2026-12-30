---
name: marros-sdd-technical-research
description: 替一份規格做技術研究：將查證過的技術決定寫成 research.md，更新整個專案共用的 techstack.md，並畫成使用者審閱的 research.html；有須由使用者決定的事時，先交出問題。規格寫好、要開始規劃如何實作，或使用者回答了本 skill 交出的問題時，必須使用此 skill。不寫程式，也不設計資料表與 API。
compatibility: 必須與 clarify 放在同一個 skills 資料夾；須由使用者決定的事，由 clarify 寫成問題。
---

# SOP

## Phase 1 -- 給使用者審閱的 research.html、給代理讀取的 research.md 與更新好的 techstack.md，或須由使用者決定的問題

1. THINK 檢查需要的外面的 skill 與規格都在。
   - 對照：本 skill 最上面的 `compatibility`
   - 檢查項目：
     - 同一層的 [`../clarify/SKILL.md`](../clarify/SKILL.md) 讀得到。
     - 使用者指定的那一份規格讀得到。
   - if：讀不到 clarify
     - then：告訴使用者缺了 clarify、應放在與本 skill 相同的 skills 資料夾、從取得本 skill 的地方一併取得，到此結束。
   - if：前面以外、使用者未指定規格，或讀不到指定的規格
     - then：告訴使用者須指定一份規格的資料夾，並列出專案中找得到的規格，到此結束。
2. DELEGATE 依 Phase 1 Step 3 帶回的成果，執行本 skill 底下對應的子 skill。
   - 目的：使須由使用者決定的事，在更新 techstack.md 與畫網頁之前問完
   - 輸入：
     - 規格所在的資料夾，與其中既有的 `research.md`
     - 使用者對問題的回答
     - Phase 1 Step 3 帶回的決定清單、問題、research.md、research.md 寫錯的地方或缺的成果
   - 交回：子 skill 的成果
   - if：未帶回成果，包含使用者剛回答了問題
     - then：執行 [`skills/decide-technology/SKILL.md`](skills/decide-technology/SKILL.md)，交回決定清單，與有問題時要問使用者的問題。
   - if：帶回決定清單，或 research.md 寫錯的地方
     - then：執行 [`skills/write-research/SKILL.md`](skills/write-research/SKILL.md)，交回 research.md，與無問題時更新好的 techstack.md。
   - if：帶回 research.md
     - then：執行 [`skills/draw-research/SKILL.md`](skills/draw-research/SKILL.md)，交回 research.html，或 research.md 寫錯的地方。
   - if：帶回缺的成果
     - then：再執行應交回該成果的子 skill，交回補好的成果。
3. THINK 檢查子 skill 交回了 Phase 1 Step 2 寫明的成果。
   - 對照：Phase 1 Step 2 各子情境寫明的交回內容
   - if：缺了 Phase 1 Step 2 寫明的成果
     - then：帶著缺的成果回到 Phase 1 Step 2。
   - if：前面以外、decide-technology 交回了決定清單
     - then：帶著決定清單，與有問題時的問題回到 Phase 1 Step 2。
   - if：前面以外、write-research 交回了 research.md，有要問使用者的問題
     - then：只將問題與 research.md 的路徑交給使用者，不附上其他的決定，到此結束。
   - if：前面以外、write-research 交回了 research.md 與 techstack.md
     - then：帶著 research.md 回到 Phase 1 Step 2。
   - if：前面以外、draw-research 交回了 research.md 寫錯的地方
     - then：帶著這些地方回到 Phase 1 Step 2。
   - if：前面以外、draw-research 交回了 research.html
     - then：以這台電腦的瀏覽器打開 research.html，將三份檔案的路徑、規格未寫清楚而代理先採用的做法、寫程式以前要先試的事，與須先取得同意的安裝交給使用者，到此結束。
