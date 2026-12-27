---
name: marros-sdd-specify
description: 將使用者的原話、文件與截圖寫成使用者可以審閱的規格（spec.md），系統的做法與延後的事另外寫進技術草稿與決策紀錄；有須由使用者決定的事時，先交出問題。使用者要將想法、對話紀錄或零散的材料寫成規格，或回答了本 skill 交出的問題時，必須使用此 skill。不處理既有規格的修改。
---

# SOP

## Phase 1 -- 可審閱的規格與另外寫的技術草稿和決策紀錄，或須由使用者決定的問題

1. DELEGATE 依 Phase 1 Step 2 帶回的成果，執行本 skill 底下對應的子 skill。
   - 目的：使須由使用者決定的事，在寫規格之前問完
   - 輸入：
     - 需求原文
     - 先前交出問題時整理好的需求清單
     - 使用者對問題的回答
     - Phase 1 Step 2 帶回的需求清單或缺的成果
   - 交回：子 skill 的成果
   - if：未帶回成果，包含使用者剛回答了問題
     - then：執行 [`skills/clarify-request/SKILL.md`](skills/clarify-request/SKILL.md)，交回需求清單，與有問題時要問使用者的問題。
   - if：帶回需求清單
     - then：執行 [`skills/write-spec/SKILL.md`](skills/write-spec/SKILL.md)，交回規格，與有內容時的技術草稿與決策紀錄。
   - if：帶回缺的成果
     - then：再執行應交回該成果的子 skill，交回補好的成果。
2. THINK 檢查子 skill 交回了 Phase 1 Step 1 寫明的成果。
   - 對照：Phase 1 Step 1 各子情境寫明的交回內容
   - if：缺了 Phase 1 Step 1 寫明的成果
     - then：帶著缺的成果回到 Phase 1 Step 1。
   - if：前面以外、clarify-request 交回了要問使用者的問題
     - then：將問題交給使用者，需求清單附在問題之後，供下一次執行使用，到此結束。
   - if：前面以外、clarify-request 只交回需求清單
     - then：帶著需求清單回到 Phase 1 Step 1。
   - if：前面以外、write-spec 交回了規格
     - then：將檔案的路徑、請使用者先看的「原本要問」的補充與它的編號、標了「補充」的條目數（細項算在所屬的條目內）、延後的事與不屬於規格的事交給使用者，到此結束。
