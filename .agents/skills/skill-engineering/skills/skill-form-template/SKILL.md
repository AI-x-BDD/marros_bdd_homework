---
name: skill-form-template
description: 將交來的檔案格式或現成的產出檔，寫成骨架與範例成對的樣板。撰寫 skill 的 templates/ 底下的樣板檔案時，必須使用此 skill。
---

# SOP

## Phase 1 -- 通過格式檢查的樣板

1. THINK 將交來的檔案格式或現成的產出檔，依產出它的步驟分配到目標 skill `templates/` 底下已有或新開的樣板。
   - 目的：使每份樣板只管一種產出檔
   - 依照：本 skill 的 [`rules/樣板的範圍.md`](rules/樣板的範圍.md)
2. THINK 擬定每份樣板的骨架。
   - 目的：使依照樣板撰寫的人分得出哪些固定、哪些要填
   - 輸入：
     - 外觀 skill 的 `詞彙表.md`
     - skill-engineering 的 [`詞彙表.md`](../../詞彙表.md)
   - 依照：
     - 本 skill 的 [`rules/骨架的寫法.md`](rules/骨架的寫法.md)
     - 同一層的 [`../skill-form-sop/rules/文句的寫法.md`](../skill-form-sop/rules/文句的寫法.md)
3. THINK 替每份骨架設計範例。
   - 目的：使依照樣板撰寫的人看到填好的樣子
   - 依照：本 skill 的 [`rules/範例的寫法.md`](rules/範例的寫法.md)
4. WRITE 將設計寫成目標 skill `templates/` 底下的骨架檔與範例檔。
   - 目的：使產出檔案的步驟點名它們
5. WRITE 將樣板新用到的領域概念詞加入外觀 skill 的 `詞彙表.md`。
   - 前提：樣板用到外觀 skill 的詞彙表未收錄的領域概念詞
   - 目的：使外觀 skill 與它的子 skill 用同一個詞指同一個概念
   - 樣板：同一層的 [`../skill-form-sop/templates/詞彙表.md`](../skill-form-sop/templates/詞彙表.md)
   - 範例：同一層的 [`../skill-form-sop/templates/詞彙表.example.md`](../skill-form-sop/templates/詞彙表.example.md)
   - if：外觀 skill 尚無 `詞彙表.md`
     - then：依照樣板新增。
6. THINK 逐條檢查寫好的樣板與詞彙表。
   - 對照：
     - 本 skill [`rules/`](rules/) 與 `templates/` 底下的全部檔案
     - 同一層的 [`../skill-form-sop/rules/文句的寫法.md`](../skill-form-sop/rules/文句的寫法.md)
     - 同一層的 [`../skill-form-sop/templates/詞彙表.md`](../skill-form-sop/templates/詞彙表.md)
     - 外觀 skill 的 `詞彙表.md`
     - skill-engineering 的 [`詞彙表.md`](../../詞彙表.md)
   - if：有不符合的
     - then：回到點名那份檔案的步驟。
