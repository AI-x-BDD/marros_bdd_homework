---
name: skill-run-script
description: 執行 skill 的 scripts/ 底下的 Python 腳本，交回輸出和結束碼，或腳本跑不起來的原因。任何 skill 的步驟用 `uv run` 執行它 scripts/ 底下的腳本卻跑不起來，或這台電腦沒有 uv 時，使用此 skill。
---

# SOP

## Phase 1 -- 腳本交回的輸出和結束碼，或腳本跑不起來的原因

1. THINK 依照本 skill 的 `rules/腳本的執行方式.md`，看這台電腦有沒有 uv、哪些方式已經因執行環境失敗過、腳本開頭的 PEP 723 區塊有沒有第三方依賴，選定還沒失敗過的執行方式，讓腳本在這台電腦上裝得到依賴、跑得起來。
2. DELEGATE 用 Phase 1 Step 1 選定的方式執行腳本，傳入交辦它的 skill 交來的參數，交回標準輸出、標準錯誤和結束碼。
3. THINK 依照本 skill 的 `rules/執行環境的失敗.md`，對照 Phase 1 Step 1 選定的方式，檢查 Phase 1 Step 2 的執行是不是因執行環境失敗。
   - 如果因執行環境失敗、還有沒失敗過的方式，就帶著這次的失敗回到 Phase 1 Step 1。
   - 如果因執行環境失敗、每種方式都失敗過，就把每種方式的指令和標準錯誤交回給交辦它的 skill，說明腳本跑不起來，到此結束。
   - 如果腳本跑起來了，就把 Phase 1 Step 2 交回的標準輸出、標準錯誤和結束碼原樣交回給交辦它的 skill。
