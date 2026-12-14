---
name: develop-with-class-diagram
description: 交出 Mermaid 類別圖，和照這張圖寫好的程式碼。開發新功能，或改動會新增、修改、刪除類別時使用。
---

# SOP

## Phase 1 -- 涵蓋每項需求的類別圖

1. DELEGATE 執行本 skill 的 `skills/design-class-diagram/SKILL.md`，把需求交給它，交回寫好的類別圖檔案，讓寫程式前先定好這次的類別怎麼組織。
2. THINK 檢查 Phase 1 Step 1 交回的類別圖，解掉了從 Phase 2 Step 2 帶回的每一處行不通的地方。
   - 如果有行不通的地方沒解掉，就帶著那幾處回到 Phase 1 Step 1。

## Phase 2 -- 類別圖，和與它一致的程式碼

1. DELEGATE 執行本 skill 的 `skills/build-from-class-diagram/SKILL.md`，把 Phase 1 Step 1 交回的類別圖交給它，交回和類別圖一致的程式碼，連同比對的結果和裡面還列著的每一項不算不一致的理由，或照圖寫不出能運作的程式時，行不通的地方，和建議的類別圖改法或改類別圖也解不了的原因，讓類別圖的設計落到程式裡。
2. THINK 檢查 Phase 2 Step 1 交回的比對結果，還列著的每一項都寫明了理由。
   - 如果交回行不通的地方和建議的類別圖改法，就帶著它們回到 Phase 1 Step 1，讓類別圖改成寫得出能運作的程式的設計。
   - 如果交回行不通的地方和改類別圖也解不了的原因，就把它們交給使用者，到此結束。
   - 如果交回找不到類別圖檔，或檔案裡沒有類別圖，就回到 Phase 1 Step 1 重新寫出類別圖檔。
   - 如果比對結果有沒寫明理由的項目，就帶著那幾項回到 Phase 2 Step 1。
