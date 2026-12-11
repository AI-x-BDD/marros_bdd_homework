---
name: develop-with-class-diagram
description: 交出使用者確認過的 Mermaid 類別圖，和照這張圖寫好的程式碼。開發新功能，或改動會新增、修改、刪除類別時使用。
---

# SOP

## Phase 1 -- 使用者確認過的類別圖

1. DELEGATE 執行本 skill 的 `skills/design-class-diagram/SKILL.md`，把需求交給它，交回寫好的類別圖檔案，讓寫程式前先定好這次的類別怎麼組織。
2. THINK 對照需求，檢查 Phase 1 Step 1 交回的類別圖，讓施工時每項需求都有類別實作。
   - 如果有需求沒有類別負責，就帶著缺的需求回到 Phase 1 Step 1。
3. ASK 附上類別圖，請使用者確認這次的類別怎麼組織，讓施工照的是使用者同意的設計。
   - 如果要修改，就帶著使用者的意見回到 Phase 1 Step 1。

## Phase 2 -- 和使用者確認過的類別圖一致的程式碼

1. DELEGATE 執行本 skill 的 `skills/build-from-class-diagram/SKILL.md`，把 Phase 1 Step 3 使用者確認的類別圖交給它，交回和類別圖一致的程式碼，連同比對的結果和裡面還列著的每一項不算不一致的理由，或照圖寫不出能運作的程式時，行不通的地方和建議的類別圖改法，讓使用者確認的設計落到程式裡。
2. THINK 對照 Phase 1 Step 3 使用者確認的類別圖，檢查 Phase 2 Step 1 交回的比對結果，讓交出的程式碼照的每一處設計都經使用者確認。
   - 如果交回的是行不通的地方，就帶著它和建議的改法回到 Phase 1 Step 1，讓改過的類別圖也經使用者確認。
   - 如果比對結果列著沒附理由、或理由和類別圖對不上的項目，就帶著那幾項回到 Phase 2 Step 1。
