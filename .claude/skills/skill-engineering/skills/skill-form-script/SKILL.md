---
name: skill-form-script
description: 將交來的自動化工作，寫成 skill 的 scripts/ 底下執行過、輸入與輸出明確的單檔 Python 腳本。撰寫 skill 的 scripts/ 底下的腳本時，必須使用此 skill。
---

# SOP

## Phase 1 -- 執行過、通過檢查的腳本

1. THINK 將交來的自動化工作，依服務的步驟分配到目標 skill `scripts/` 底下已有或新開的腳本。
   - 目的：決定要寫哪幾支腳本
   - 依照：本 skill 的 [`rules/腳本的範圍.md`](rules/腳本的範圍.md)
2. THINK 擬定每支腳本的輸入、輸出與結束碼。
   - 目的：使交給腳本的步驟知道要傳入什麼、腳本會交回什麼
   - 依照：本 skill 的 [`rules/腳本的介面.md`](rules/腳本的介面.md)
3. WRITE 將設計寫成目標 skill `scripts/` 底下的 Python 腳本。
   - 目的：使目標 skill 的步驟將工作交給腳本執行
   - 依照：本 skill 的 [`rules/腳本的依賴與跨平台.md`](rules/腳本的依賴與跨平台.md)
   - 樣板：本 skill 的 [`templates/腳本.py`](templates/腳本.py)
   - 範例：本 skill 的 [`templates/腳本.example.py`](templates/腳本.example.py)
   - if：腳本尚不存在
     - then：複製樣板新增。
   - if：腳本已經存在
     - then：依照樣板的結構改寫。
4. DELEGATE 執行寫好的每支腳本。
   - 輸入：目標步驟實際會遇到的輸入
   - 交回：輸出、結束碼
5. THINK 檢查 Phase 1 Step 4 交回的輸出與結束碼。
   - 對照：Phase 1 Step 2 擬定的輸入、輸出與結束碼
   - if：有不符合的
     - then：回到 Phase 1 Step 3。
6. THINK 逐條檢查寫好的腳本。
   - 對照：本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
   - if：有不符合的
     - then：回到點名那份檔案的步驟。
