---
name: draw-research
description: 將 research.md 的每個決定貼在它影響的畫面上，畫成使用者審閱的 research.html。research.md 寫好或改動之後使用。
---

# SOP

## Phase 1 -- 每個決定都有位置的版面

1. THINK 替每個決定找出它影響的每一個地方。
   - 目的：使使用者看著畫面，即知道每個決定改變了什麼
   - 輸入：
     - `research.md`
     - 規格
     - 畫面中的內容：專案的真實資料；無時，規格的例子
   - 依照：本 skill 的 [`rules/決定的位置.md`](rules/決定的位置.md)
2. THINK 安排每一塊畫面上的說明、括號與連線。
   - 目的：使使用者不需自行尋找編號
   - 依照：本 skill 的 [`rules/說明的安排.md`](rules/說明的安排.md)

## Phase 2 -- 給使用者審閱、通過檢查的 research.html

1. WRITE 將版面寫成與 `research.md` 同一個資料夾的 `research.html`。
   - 目的：使用者只讀這一份，不讀 `research.md`
   - 樣板：本 skill 的 [`templates/research.html`](templates/research.html)
   - 範例：本 skill 的 [`templates/research.example.html`](templates/research.example.html)
   - if：`research.html` 不存在
     - then：複製骨架檔，樣式與程式的部分維持原樣，只填寫其他部分。
   - else
     - then：只改寫決定有改動的那幾塊。
2. DELEGATE 執行本 skill 的 [`scripts/renumber_decisions.py`](scripts/renumber_decisions.py)。
   - 前提：本次執行之前尚無 `research.html`，也無 `techstack.md` 以外的檔案引用 `research.md` 的編號
   - 目的：使編號由上到下遞增，並使引用編號的檔案一起改
   - 輸入：
     - `research.html`
     - `research.md`
     - `techstack.md`，以 `--techstack` 交付；尚無時省略
   - 交回：
     - 舊編號與新編號的對照
     - 結束碼
3. DELEGATE 執行本 skill 的 [`scripts/add_decision_bubbles.py`](scripts/add_decision_bubbles.py)。
   - 目的：使使用者滑到或點到標號、說明時，以泡泡視窗讀到該決定在 `research.md` 的全文
   - 輸入：
     - `research.html`
     - `research.md`
   - 交回：
     - 放入全文的決定
     - 結束碼
4. DELEGATE 執行本 skill 的 [`scripts/check_page.py`](scripts/check_page.py)。
   - 輸入：
     - `research.html`
     - `research.md`
     - 圖片的檔案路徑：repo 以外的暫存資料夾中，一個 `.png` 檔
   - 交回：
     - 不符合的地方
     - 整頁的圖片
     - 結束碼
5. THINK 看著 Phase 2 Step 4 交回的圖片，逐條檢查 `research.html`。
   - 對照：
     - Phase 2 Step 2 交回的結束碼；未執行時省略
     - Phase 2 Step 3 交回的結束碼
     - Phase 2 Step 4 交回的不符合的地方與結束碼
     - `research.md`
     - 本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
   - 檢查項目：
     - 每一段說明的意思，都與 `research.md` 的決定相同。
     - 等使用者決定的事，每一段說明都標出「⚠️ 等你決定」，並在「等你決定的事項」列出選項。
     - 圖片中無重疊、被切掉或看不清楚的地方。
   - if：任一個結束碼表示讀不到檔案
     - then：回到 Phase 2 Step 1。
   - else if：Phase 2 Step 4 的結束碼表示找不到瀏覽器，或瀏覽器執行失敗
     - then：交回 `research.html`，並寫明線與文字未經檢查，到此結束。
   - else if：有不符合的
     - if：`research.md` 有寫錯的地方
       - then：將寫錯的地方交回給交辦它的 skill，到此結束。
     - else if：有決定未出現或貼錯位置
       - then：帶著那幾個決定回到 Phase 1 Step 1。
     - else if：連線碰到文字、互相交叉，或說明擺放的方式不符合
       - then：帶著那幾處回到 Phase 1 Step 2。
     - else
       - then：回到 Phase 2 Step 1。
