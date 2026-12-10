---
name: skill-derive-script
description: 把已寫好的 SOP 的步驟裡不必靠判斷的工作，改交給 scripts/ 底下的腳本。就已撰寫好的SOP skill，使用者想要把某步驟交給腳本加速、自動執行，或者想知道哪些工作適合寫成腳本時，就必須要使用此skill。
---

> 狀態：**未驗證**（2026-12-10）。

# SOP

## Phase 1 -- 接手目標步驟機械工作的腳本

1. THINK 依照本 skill 的 `rules/腳本的抽取.md`，從目標步驟找出要寫成腳本的工作，作為 Phase 1 Step 2 要寫的範圍；一項都找不到時，向使用者說明這一步靠的是哪些判斷，不往下做。
2. WRITE 把找出的工作寫成目標 skill `scripts/` 底下的 Python 腳本，接手目標步驟裡的機械工作。
3. THINK 對照 Phase 1 Step 1 找出的工作，檢查寫好的腳本都接手了、輸入輸出對得上目標步驟；有漏掉或對不上的，回到 Phase 1 Step 2。

## Phase 2 -- 通過檢查的腳本，和改為交給它的步驟

1. WRITE 依照本 skill 的 `rules/步驟的改寫.md`，把目標步驟改為 DELEGATE 給寫好的腳本，讓這一步改由程式碼執行。
2. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查找出的工作和改寫後的步驟；有不符合的，回到點名那份檔案的步驟。
