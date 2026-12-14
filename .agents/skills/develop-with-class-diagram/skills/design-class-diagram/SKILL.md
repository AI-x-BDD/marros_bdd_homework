---
name: design-class-diagram
description: 依照需求設計本次要新增、修改、刪除的類別，畫成 Mermaid 類別圖，寫入 docs/。寫程式之前，須先決定類別如何組織時使用。
---

# SOP

## Phase 1 -- 通過檢查的類別圖

1. THINK 決定本次要新增、修改、刪除的類別，以及各類別的屬性、操作與類別間的關係。
   - 目的：作為類別圖要畫的設計
   - 輸入：
     - 需求
     - 相關的程式
     - 交辦時附上的行不通的地方
   - 依照：本 skill 的 [`rules/類別職責與關係.md`](rules/類別職責與關係.md)
2. WRITE 將 Phase 1 Step 1 的設計，以類別圖寫入 `docs/` 底下以本次功能命名的類別圖檔。
   - 目的：使按圖施工的人依照的、最後交出的，都是這一份類別圖
   - 樣板：本 skill 的 [`templates/類別圖.md`](templates/類別圖.md)
   - 範例：本 skill 的 [`templates/類別圖.example.md`](templates/類別圖.example.md)
   - if：類別圖檔尚不存在
     - then：複製樣板新增。
   - if：類別圖檔已經存在
     - then：依照樣板的結構改寫。
3. THINK 逐條檢查類別圖。
   - 對照：
     - 需求
     - 本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
   - if：有不符合的
     - then：回到點名那份檔案的步驟。
