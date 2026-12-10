---
name: develop-with-class-diagram
description: 寫程式前先用 Mermaid 類別圖提案這次要開發的類別怎麼組織，使用者確認後按圖施工。開發新功能，或改動會新增、修改、刪除類別時使用。
---

> 狀態：**未驗證**（2026-12-04）。

# SOP

## Phase 1 -- 使用者確認過的類別圖

1. DELEGATE 把需求交給 design-class-diagram，交回寫好的類別圖檔案。
2. THINK 對照需求檢查交回的類別圖；有需求沒有類別負責的，帶著缺的需求回到 Phase 1 Step 1。
3. ASK 附上類別圖，請使用者確認；確認就進入 Phase 2，要修改就帶著使用者的意見回到 Phase 1 Step 1。

## Phase 2 -- 按圖施工完成的程式碼

1. DELEGATE 把確認過的類別圖交給 build-from-class-diagram，交回和類別圖一致的程式碼。
2. THINK 對照確認過的類別圖，檢查交回的程式碼；有和圖不一致的，帶著不一致的地方回到 Phase 2 Step 1。
