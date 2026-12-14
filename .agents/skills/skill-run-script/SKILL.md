---
name: skill-run-script
description: 執行 skill 的 `scripts/` 底下的 Python 腳本，交回腳本的輸出與結束碼，或腳本無法開始執行的原因。任何 skill 的步驟以 `uv run` 執行該 skill `scripts/` 底下的腳本，腳本卻無法開始執行，或這台電腦無 uv 時，使用此 skill。
---

# SOP

## Phase 1 -- 腳本交回的輸出與結束碼，或腳本無法開始執行的原因

1. THINK 替交辦它的 skill 交來的腳本選定執行方式。
   - 目的：
     - 使這台電腦可以安裝腳本的依賴
     - 使腳本開始執行
   - 依照：本 skill 的 [`rules/腳本的執行方式.md`](rules/腳本的執行方式.md)
2. DELEGATE 以 Phase 1 Step 1 選定的執行方式，執行交辦它的 skill 交來的腳本。
   - 輸入：交辦它的 skill 交來的參數
   - 交回：
     - stdout
     - stderr
     - 結束碼
3. THINK 檢查 Phase 1 Step 2 的執行是否因執行環境失敗。
   - 依照：本 skill 的 [`rules/執行環境的失敗.md`](rules/執行環境的失敗.md)
   - 對照：Phase 1 Step 1 選定的執行方式
   - if：`uv run` 因執行環境失敗
     - then：帶著本次的失敗回到 Phase 1 Step 1。
   - if：退路因執行環境失敗
     - then：將試過的每種執行方式的指令與 stderr，作為腳本無法開始執行的原因，交回給交辦它的 skill，到此結束。
   - if：腳本已開始執行
     - then：將 Phase 1 Step 2 交回的 stdout、stderr 與結束碼原樣交回給交辦它的 skill。
