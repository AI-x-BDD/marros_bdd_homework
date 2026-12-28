---
name: marros-sdd-specify
description: 將使用者的原話、文件與截圖寫成使用者可以審閱的規格（spec.md），算法、系統的做法與延後的事另外寫進領域草稿、技術草稿與決策紀錄；有須由使用者決定的事時，先交出問題。使用者要將想法、對話紀錄或零散的材料寫成規格，或回答了本 skill 交出的問題時，必須使用此 skill。不處理既有規格的修改。
compatibility: 必須與 clarify 放在同一個 skills 資料夾；須由使用者決定的事，由 clarify 寫成問題。
---

# SOP

## Phase 1 -- 可審閱的規格與另外寫的領域草稿、技術草稿和決策紀錄，或須由使用者決定的問題

1. THINK 檢查需要的外面的 skill 都在。
   - 對照：本 skill 最上面的 `compatibility`
   - 檢查項目：
     - 同一層的 [`../clarify/SKILL.md`](../clarify/SKILL.md) 讀得到。
   - if：有讀不到的
     - then：告訴使用者缺了 clarify、應放在與本 skill 相同的 skills 資料夾、從取得本 skill 的地方一併取得，到此結束。
2. DELEGATE 依 Phase 1 Step 3 帶回的成果，執行本 skill 底下對應的子 skill。
   - 目的：使須由使用者決定的事，在寫規格之前問完
   - 輸入：
     - 需求原文
     - 先前交出問題時整理好的需求清單
     - 使用者對問題的回答
     - 專案既有的領域草稿：專案的 `specs/領域草稿.md`，尚未建立時略過
     - Phase 1 Step 3 帶回的需求清單或缺的成果
   - 交回：子 skill 的成果
   - if：未帶回成果，包含使用者剛回答了問題
     - then：執行 [`skills/organize-request/SKILL.md`](skills/organize-request/SKILL.md)，交回需求清單，與有問題時要問使用者的問題。
   - if：帶回需求清單
     - then：執行 [`skills/write-spec/SKILL.md`](skills/write-spec/SKILL.md)，交回規格，與有內容時的領域草稿、技術草稿與決策紀錄。
   - if：帶回缺的成果
     - then：再執行應交回該成果的子 skill，交回補好的成果。
3. THINK 檢查子 skill 交回了 Phase 1 Step 2 寫明的成果。
   - 對照：Phase 1 Step 2 各子情境寫明的交回內容
   - if：缺了 Phase 1 Step 2 寫明的成果
     - then：帶著缺的成果回到 Phase 1 Step 2。
   - if：前面以外、organize-request 交回了要問使用者的問題
     - then：將問題交給使用者，需求清單附在問題之後，供下一次執行使用，到此結束。
   - if：前面以外、organize-request 只交回需求清單
     - then：帶著需求清單回到 Phase 1 Step 2。
   - if：前面以外、write-spec 交回了規格
     - then：將檔案的路徑、規格「AI 的假設」的列數與其中「原本要問」的每一列、延後的事、不屬於規格的事、領域草稿中還沒確認的條目，與技術草稿中留到規劃技術時才討論的做法和提醒交給使用者，到此結束。
