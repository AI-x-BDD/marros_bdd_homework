---
name: skill-run-script
description: 執行 skill 的 scripts/ 底下的 Python 腳本，交回輸出和結束碼。任何 skill 的步驟用 `uv run` 執行它 scripts/ 底下的腳本卻跑不起來，或這台電腦沒有 uv 時，使用此 skill。
---

# SOP

## Phase 1 -- 腳本交回的輸出和結束碼

1. THINK 依照本 skill 的 `rules/腳本的執行方式.md`，看這台電腦有沒有 uv、哪些方式已經因執行環境失敗過、腳本開頭的 PEP 723 區塊有沒有第三方依賴，選定還沒失敗過的執行方式，讓腳本在這台電腦上裝得到依賴、跑得起來。
2. DELEGATE 用 Phase 1 Step 1 選定的方式執行腳本，傳入呼叫它的步驟給的參數，交回標準輸出、標準錯誤和結束碼。
3. THINK 對照 Phase 1 Step 1 選定的方式，檢查 Phase 1 Step 2 的失敗是不是出在執行環境，例如找不到 uv、缺套件、pip 太舊。
   - 如果出在執行環境，就帶著這次的失敗回到 Phase 1 Step 1。
   - 如果不是出在執行環境，就把結果原樣交回呼叫它的步驟。
