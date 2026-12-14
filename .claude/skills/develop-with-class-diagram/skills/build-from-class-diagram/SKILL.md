---
name: build-from-class-diagram
description: 將 Mermaid 類別圖寫成與它一致的程式，附上判斷過的比對結果。已有類別圖、要依照類別圖寫程式時使用。
---

# SOP

## Phase 1 -- 與類別圖一致的程式，以及判斷過每一項的比對結果

1. WRITE 依照交來的類別圖，在程式中新增、修改、刪除類別。
   - 目的：使類別圖的設計落實到程式中
   - 依照：本 skill 的 [`rules/按圖施工.md`](rules/按圖施工.md)
2. DELEGATE 執行本 skill 的 [`scripts/check_code_against_diagram.py`](scripts/check_code_against_diagram.py)。
   - 輸入：
     - 交來的類別圖檔
     - 程式所在的資料夾
   - 交回：
     - 程式與類別圖不一致的類別、屬性與操作
     - 未檢查的檔案
     - 結束碼
3. THINK 檢查腳本已用交來的類別圖比對過程式。
   - 對照：Phase 1 Step 2 交回的結束碼
   - if：結束碼表示找不到類別圖檔，或類別圖檔中無類別圖
     - then：將該檔案與結束碼表示的原因交回給交辦它的 skill，到此結束。
   - if：結束碼表示找不到程式的資料夾或檔案
     - then：改傳 Phase 1 Step 1 修改的程式所在的資料夾，回到 Phase 1 Step 2。
4. THINK 逐條檢查 Phase 1 Step 2 交回的不一致、腳本比對不到的類別間的關係，與未檢查的檔案。
   - 對照：
     - 交來的類別圖
     - 本 skill [`rules/`](rules/) 與 `templates/` 底下的全部檔案
   - 檢查項目：
     - 交出的程式只包含類別圖上的設計。
     - 比對結果中仍列出的每一項，都寫明它其實與類別圖一致的理由。
   - if：依照類別圖寫不出能運作的程式、修改類別圖即可解決
     - then：將行不通的地方與類別圖的修改建議交回給交辦它的 skill，到此結束。
   - if：依照類別圖寫不出能運作的程式、修改類別圖也無法解決
     - then：將行不通的地方與原因交回給交辦它的 skill，到此結束。
     - 例：需求互相矛盾、要用的外部服務不存在。
   - if：有其他不符合的
     - then：回到 Phase 1 Step 1。
