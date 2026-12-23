---
name: write-spec
description: 將需求清單寫成使用者可以審閱的規格，系統的做法與延後的事另外寫進技術草稿與決策紀錄。須由使用者決定的問題都有答案之後使用。
---

# SOP

## Phase 1 -- 切好的故事，與歸好位置的需求

1. THINK 將需求清單切成故事。
   - 目的：使每個故事可以單獨開發、單獨驗收
   - 輸入：需求清單
   - 依照：本 skill 的 [`rules/故事的切分.md`](rules/故事的切分.md)
2. THINK 將需求清單的每一項，歸到規格、技術草稿或決策紀錄中的一處。
   - 目的：使審閱規格的使用者，只讀到他能判斷的內容
   - 依照：本 skill 的 [`rules/需求的歸位.md`](rules/需求的歸位.md)

## Phase 2 -- 可審閱的規格，與有內容時的技術草稿與決策紀錄

1. WRITE 將歸到規格的需求寫成 `spec.md`。
   - 目的：交給使用者審閱
   - 輸入：存放的資料夾：使用者指定的資料夾；未指定時，專案的 `specs/<2 到 4 個英文單字的名稱>/`
   - 依照：本 skill 的 [`rules/條目的寫法.md`](rules/條目的寫法.md)
   - 樣板：本 skill 的 [`templates/規格.md`](templates/規格.md)
   - 範例：本 skill 的 [`templates/規格.example.md`](templates/規格.example.md)
   - if：該資料夾已有 `spec.md`
     - then：另開一個資料夾，不改動既有的規格。
2. WRITE 將歸到技術草稿的需求，寫入與 `spec.md` 同一個資料夾的 `技術草稿.md`。
   - 前提：有歸到技術草稿的需求，或規劃技術時才需要確認的事
   - 目的：使使用者說過的系統做法，規劃技術時仍查得到
   - 樣板：本 skill 的 [`templates/技術草稿.md`](templates/技術草稿.md)
   - 範例：本 skill 的 [`templates/技術草稿.example.md`](templates/技術草稿.example.md)
3. WRITE 將歸到決策紀錄的內容，寫入與 `spec.md` 同一個資料夾的 `決策紀錄.md`。
   - 前提：有歸到決策紀錄的內容
   - 目的：使延後的事與決定的理由不遺失
   - 樣板：本 skill 的 [`templates/決策紀錄.md`](templates/決策紀錄.md)
   - 範例：本 skill 的 [`templates/決策紀錄.example.md`](templates/決策紀錄.example.md)
4. THINK 逐條檢查規格、技術草稿與決策紀錄。
   - 對照：
     - 需求清單
     - 本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
   - 檢查項目：
     - 需求清單的每一項，都寫進三份檔案中的一份。
       - 例外：寫明「不屬於規格」的項目。
     - 三份檔案的每一項，在需求清單中都找得到，或標了「補充」。
     - 產品的使用者的網路中斷，與產品自己出問題時，規格寫明了畫面的說明。
     - 同一種編號依照出現的順序排列，不跳號、不重複。
     - 引用的編號與連結都對得到內容。
     - 檔案中無填位符號。
   - if：需求清單有未寫進檔案的項目，或檔案有找不到出處、未標「補充」的內容
     - then：帶著這些項目回到 Phase 1 Step 2。
   - if：前面以外、編號或連結有錯，或留有填位符號
     - then：帶著有錯的地方回到 Phase 2 Step 1。
   - if：前面以外、有不符合的
     - then：回到點名那份檔案的步驟。
