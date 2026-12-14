---
name: report-stage
description: 依需求的 feature 檔寫出雙鑽石的階段檢查，使需求方知道需求走到哪個階段、還缺什麼。需求方問需求做到哪個階段，或接著做的需求已經交付完成、需求方未帶來回饋時使用。
---

# SOP

## Phase 1 -- 回覆給需求方的階段檢查

1. WRITE 依需求的 feature 檔的「階段」與「待確認的假設」，寫出階段檢查。
   - 目的：使需求方知道需求走到哪個階段、還缺什麼
   - 輸入：需求的 feature 檔
   - 樣板：本 skill 的 [`templates/階段檢查.md`](templates/階段檢查.md)
   - 範例：本 skill 的 [`templates/階段檢查.example.md`](templates/階段檢查.example.md)
   - if：需求尚無 feature 檔
     - then：以發現階段寫。
2. THINK 逐條檢查階段檢查的階段、已有與還缺。
   - 對照：
     - 需求的 feature 檔
     - 本 skill `rules/` 與 [`templates/`](templates/) 底下的全部檔案
   - if：有與 feature 檔或樣板不符的地方
     - then：回到 Phase 1 Step 1。
