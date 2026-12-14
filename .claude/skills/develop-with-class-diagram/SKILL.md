---
name: develop-with-class-diagram
description: 交出 Mermaid 類別圖，以及依照這張類別圖寫好的程式。開發新功能，或改動會新增、修改、刪除類別時使用。
---

# SOP

## Phase 1 -- 涵蓋每項需求的類別圖

1. DELEGATE 執行本 skill 的 [`skills/design-class-diagram/SKILL.md`](skills/design-class-diagram/SKILL.md)。
   - 目的：使寫程式之前，先定好本次的類別如何組織
   - 輸入：需求
   - 交回：寫好的類別圖檔
2. THINK 檢查 Phase 1 Step 1 交回的類別圖。
   - 對照：
     - 需求
     - 從 Phase 2 Step 2 帶回的行不通的地方
   - 檢查項目：
     - 每項需求都有類別負責。
     - 每一處行不通的地方都已解決。
   - if：有需求無類別負責，或有行不通的地方未解決
     - then：帶著這些需求與行不通的地方回到 Phase 1 Step 1。

## Phase 2 -- 類別圖，以及與類別圖一致的程式

1. DELEGATE 執行本 skill 的 [`skills/build-from-class-diagram/SKILL.md`](skills/build-from-class-diagram/SKILL.md)。
   - 目的：使類別圖的設計落實到程式中
   - 輸入：Phase 1 Step 1 交回的類別圖檔
   - 交回：
     - 與類別圖一致的程式
     - 判斷過每一項的比對結果
     - 做不下去時，改為交回原因
2. THINK 檢查 Phase 2 Step 1 交回的比對結果。
   - 檢查項目：
     - 比對結果中仍列出的每一項，都寫明了理由。
   - if：交回行不通的地方與類別圖的修改建議
     - then：帶著它們回到 Phase 1 Step 1。
   - if：交回行不通的地方與修改類別圖也無法解決的原因
     - then：將它們交給使用者，到此結束。
   - if：交回找不到類別圖檔，或類別圖檔中無類別圖
     - then：回到 Phase 1 Step 1 重新寫出類別圖檔。
   - if：比對結果有未寫明理由的項目
     - then：帶著那幾項回到 Phase 2 Step 1。
