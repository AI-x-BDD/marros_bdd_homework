---
name: skill-derive-script
description: 從已寫好的 SOP 的步驟找出不必靠判斷的工作，寫成腳本，再把步驟改為交給腳本。就已撰寫好的SOP skill，使用者想要把某步驟交給腳本加速、自動執行，或者想知道哪些工作適合寫成腳本時，就必須要使用此skill。
---

# SOP

## Phase 1 -- 目標步驟裡要寫成腳本的工作，各自標明服務的步驟

1. THINK 依照本 skill 的 `rules/腳本的抽取.md`，從目標步驟找出要寫成腳本的工作，作為要寫成腳本的範圍。
   - 如果一項都找不到，就向使用者說明這一步靠的是哪些判斷，不往下做。

## Phase 2 -- 跑過、通過檢查的腳本

1. DELEGATE 執行同一層的 `../skill-form-script/SKILL.md`，把 Phase 1 找出的工作連同服務的步驟交給它，交回寫進目標 skill `scripts/`、跑過的腳本，和每支的輸入、輸出和結束碼。
2. THINK 對照 Phase 1 找出的工作，檢查 Phase 2 Step 1 交回的腳本每項都寫了，輸入輸出也對得上它服務的步驟。
   - 如果有漏掉或對不上的，就帶著那幾項回到 Phase 2 Step 1。

## Phase 3 -- 改為交給寫好的腳本的目標步驟

1. WRITE 依照本 skill 的 `rules/步驟的改寫.md`，把目標步驟改為 DELEGATE 給寫好的腳本，讓這一步改由程式碼執行。
2. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查找出的工作和改寫後的步驟。
   - 如果有不符合的，就回到點名那份檔案的步驟。
