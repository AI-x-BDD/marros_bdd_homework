---
name: write-research
description: 將決定清單寫成給代理讀取的 research.md，無要問使用者的問題時，並更新整個專案共用的 techstack.md。決定清單整理好或改動之後使用。
---

# SOP

## Phase 1 -- 通過檢查的 research.md，與無問題時更新好的 techstack.md

1. WRITE 將決定清單寫成 `research.md`。
   - 目的：使之後設計與寫程式的代理，查得到選了什麼與為什麼
   - 輸入：
     - 決定清單
     - `research.md` 寫錯的地方；無時省略
     - 存放的資料夾：規格所在的資料夾
   - 依照：本 skill 的 [`rules/決定的寫法.md`](rules/決定的寫法.md)
   - 樣板：本 skill 的 [`templates/research.md`](templates/research.md)
   - 範例：本 skill 的 [`templates/research.example.md`](templates/research.example.md)
   - if：該資料夾已有 `research.md`
     - then：依照骨架檔的結構改寫，既有決定的編號維持不變，新的決定接在最後。
2. WRITE 將本次改變的技術寫入整個專案共用的 `techstack.md`。
   - 前提：無要問使用者的問題，而且本次改變了技術或專案尚無 `techstack.md`
   - 目的：使之後每一份規格都沿用同一組技術
   - 輸入：
     - `research.md` 的「這次技術改了什麼」
     - 存放的位置：專案已有 `techstack.md` 時，使用原本的位置；尚無時，放在共用規格旁的 `技術堆疊/`；無共用規格時，放在專案的 `specs/技術堆疊/`
   - 依照：本 skill 的 [`rules/技術的記錄.md`](rules/技術的記錄.md)
   - 樣板：本 skill 的 [`templates/techstack.md`](templates/techstack.md)
   - 範例：本 skill 的 [`templates/techstack.example.md`](templates/techstack.example.md)
   - if：專案已有 `techstack.md`
     - then：只改動本次改變的那幾列。
   - else
     - then：複製骨架檔新增，將專案已經決定的技術全部列入。
3. DELEGATE 執行本 skill 的 [`scripts/check_research.py`](scripts/check_research.py)。
   - 輸入：
     - `research.md`
     - 規格
     - `techstack.md`，以 `--techstack` 交付；尚無時省略
     - 專案既有的技術草稿，以 `--draft` 交付；無時省略
   - 交回：
     - 不符合的地方
     - 結束碼
4. THINK 逐條檢查 `research.md` 與 `techstack.md`。
   - 對照：
     - 決定清單
     - Phase 1 Step 3 交回的不符合的地方與結束碼
     - 本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
   - 檢查項目：
     - 決定清單的每一件事都寫進了 `research.md`。
     - 等使用者決定的事，在總表與內文都標出「⚠️ 等使用者決定」。
     - 更新了 `techstack.md` 時，「這次技術改了什麼」的每一列都反映在其中，等使用者決定的除外。
   - if：結束碼表示讀不到 `research.md`
     - then：回到 Phase 1 Step 1。
   - else if：結束碼表示讀不到 `techstack.md`，或 `techstack.md` 有不符合的
     - then：帶著那幾處回到 Phase 1 Step 2。
   - else if：有不符合的
     - then：帶著那幾處回到 Phase 1 Step 1。
