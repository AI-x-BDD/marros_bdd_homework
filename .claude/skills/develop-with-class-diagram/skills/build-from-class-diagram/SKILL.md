---
name: build-from-class-diagram
description: 把確認過的 Mermaid 類別圖寫成和它一致的程式碼。已有確認過的類別圖、要按圖寫程式時使用。
---

# SOP

## Phase 1 -- 和類別圖一致的程式碼

1. WRITE 依照本 skill 的 `rules/按圖施工.md`，照使用者確認過的類別圖，在程式裡新增、修改、刪除類別，讓使用者確認的設計落到程式裡。
2. DELEGATE 執行本 skill 的 `scripts/check_code_against_diagram.py`，傳入使用者確認過的類別圖檔和程式所在的資料夾，交回程式和類別圖不一致的類別、屬性、操作，和沒檢查的其他語言檔案。
3. THINK 連同 Phase 1 Step 2 交回的不一致，對照使用者確認過的類別圖，以及本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查腳本比不到的類別間關係和沒檢查的檔案，讓交出的程式只帶使用者確認過的設計。
   - 如果照類別圖寫不出能運作的程式，就把行不通的地方和建議的類別圖改法交回，到此結束。
   - 如果有其他不符合的，就回到 Phase 1 Step 1。
