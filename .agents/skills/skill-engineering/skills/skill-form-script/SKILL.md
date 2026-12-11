---
name: skill-form-script
description: 把交來的自動化工作，寫成 skill 的 scripts/ 底下跑過、輸入輸出明確的單檔 Python 腳本。撰寫 skill 之 scripts/ 底下的腳本時，必須使用此 skill。
---

# SOP

## Phase 1 -- 跑過、通過檢查的腳本

1. THINK 依照本 skill 的 `rules/腳本的範圍.md`，把交來的自動化工作，依它服務的步驟分配到目標 skill `scripts/` 底下已有或要新開的腳本，決定要寫哪幾支。
2. THINK 依照本 skill 的 `rules/腳本的介面.md`，擬定每支腳本的輸入、輸出和結束碼，讓交給它的步驟知道要傳什麼、會拿回什麼。
3. WRITE 依照本 skill 的 `rules/腳本的依賴與跨平台.md`，參照 `templates/腳本.example.py`，把設計寫成目標 skill `scripts/` 底下的 Python 腳本，讓步驟交給它執行。
   - 如果腳本不存在，就複製 `templates/腳本.py` 新增。
   - 如果已經存在，就照樣板的結構改寫。
4. DELEGATE 執行寫好的每支腳本，傳入目標步驟實際會遇到的輸入，交回輸出和結束碼。
5. THINK 對照 Phase 1 Step 2 擬定的輸入、輸出和結束碼，檢查 Phase 1 Step 4 交回的結果。
   - 如果有不符合的，就回到 Phase 1 Step 3。
6. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查寫好的腳本。
   - 如果有不符合的，就回到點名那份檔案的步驟。
