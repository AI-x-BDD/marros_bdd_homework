---
name: skill-derive-script
description: 從已寫好的 SOP 的步驟找出不需判斷的工作，寫成或修改腳本，再將步驟改為交給腳本。已寫好 SOP 的 skill，使用者要將某一步交給腳本加快執行或自動執行，或要知道哪些工作適合寫成腳本時，必須使用此 skill。
---

# SOP

## Phase 1 -- 目標步驟中要交給腳本的工作，各自標明服務的步驟

1. THINK 從目標步驟與使用者對它的要求，找出要交給新腳本或要修改既有腳本的工作。
   - 目的：劃定要新寫與要修改的腳本的範圍
   - 輸入：交辦時附上的、使用者對目標步驟的要求
   - 依照：本 skill 的 [`rules/腳本的抽取.md`](rules/腳本的抽取.md)
   - if：找不到任何一項工作
     - then：將「這一步無要交給腳本的工作」交回給交辦它的 skill，到此結束。

## Phase 2 -- 執行過、通過檢查的腳本

1. DELEGATE 執行同一層的 [`../skill-form-script/SKILL.md`](../skill-form-script/SKILL.md)。
   - 輸入：
     - Phase 1 找出的工作
     - 每項工作服務的步驟
   - 交回：
     - 寫入目標 skill `scripts/`、執行過的腳本
     - 每支腳本的輸入、輸出與結束碼
2. THINK 檢查 Phase 2 Step 1 交回的腳本。
   - 對照：Phase 1 找出的工作
   - 檢查項目：
     - 每項工作都寫成了腳本。
     - 每支腳本的輸入與輸出，對得上它服務的步驟。
   - if：有遺漏或對不上的工作
     - then：帶著那幾項回到 Phase 2 Step 1。

## Phase 3 -- 改為交給寫好的腳本的目標步驟

1. WRITE 將目標步驟改寫為交給寫好的腳本的 DELEGATE。
   - 目的：使這一步改由腳本執行
   - 依照：
     - 本 skill 的 [`rules/步驟的改寫.md`](rules/步驟的改寫.md)
     - 同一層的 [`../skill-form-sop/rules/SOP-步驟寫法.md`](../skill-form-sop/rules/SOP-步驟寫法.md)
2. THINK 逐條檢查 Phase 1 找出的工作與改寫後的步驟。
   - 對照：
     - 本 skill [`rules/`](rules/) 與 `templates/` 底下的全部檔案
     - 同一層的 [`../skill-form-sop/rules/SOP-步驟寫法.md`](../skill-form-sop/rules/SOP-步驟寫法.md)
   - if：有不符合的
     - then：回到點名那份檔案的步驟。
