---
name: design-class-diagram
description: 依需求設計這次要新增、修改、刪除的類別，畫成 Mermaid 類別圖寫進 docs/。寫程式前要先決定類別怎麼組織時使用。
---

# SOP

## Phase 1 -- 通過檢查的類別圖

1. THINK 依照本 skill 的 `rules/類別職責與關係.md`，對照需求、相關的程式碼，和交辦時附上的施工時行不通的地方，決定要新增、修改、刪除的類別，以及各類別的屬性、操作和類別間的關係，作為類別圖要畫的設計。
2. WRITE 參照本 skill 的 `templates/類別圖.example.md`，把 Phase 1 Step 1 的設計畫成類別圖，寫進 `docs/` 下以這次功能命名的類別圖檔，讓施工照的、最後交出的都是這一份圖。
   - 如果類別圖檔不存在，就複製 `templates/類別圖.md` 新增。
   - 如果類別圖檔已經存在，就照 `templates/類別圖.md` 的結構改寫。
3. THINK 對照需求，以及本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查類別圖。
   - 如果有不符合的，就回到點名那份檔案的步驟。
