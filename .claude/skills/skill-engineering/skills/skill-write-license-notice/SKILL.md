---
name: skill-write-license-notice
description: 在 skill 的 SKILL.md 旁寫好授權宣告，列出該 skill 改寫自哪些外部來源、每個來源的授權，與不出自來源的自己的做法。skill 的內容改寫自外部的規格、標準或文章時使用。
---

# SOP

## Phase 1 -- 列齊外部來源與自己的做法的授權宣告

1. RESEARCH 尋訪每個外部來源的作者與授權條款。
   - 目的：作為授權宣告要標示的內容
   - 輸入：交來的外部來源
2. WRITE 將每個來源與目標 skill 自己的做法，寫入目標 skill 中與 SKILL.md 同一層的 `授權宣告.md`。
   - 目的：
     - 使重用或散布目標 skill 的人依照授權標示來源
     - 使讀者分得出哪些內容不出自來源
   - 輸入：
     - Phase 1 Step 1 尋訪到的外部來源
     - 目標 skill 的全部檔案
   - 樣板：本 skill 的 [`templates/授權宣告.md`](templates/授權宣告.md)
   - 範例：本 skill 的 [`templates/授權宣告.example.md`](templates/授權宣告.example.md)
   - if：`授權宣告.md` 已有該來源的一段
     - then：改寫那一段。
   - if：前面以外、`授權宣告.md` 已經存在
     - then：依照樣板的結構加入該來源的一段。
3. THINK 逐條檢查寫好的授權宣告與目標 skill 保留的原文。
   - 對照：
     - Phase 1 Step 1 尋訪到的授權條款
     - 本 skill `rules/` 與 [`templates/`](templates/) 底下的全部檔案
   - if：標示的方式不符合來源的授權條款
     - then：回到 Phase 1 Step 2。
     - 例：少了作者。
   - if：前面以外、「本 skill 自己的做法」與目標 skill 的內容對不上
     - then：回到 Phase 1 Step 2。
     - 例：目標 skill 的規則有一項不出自來源的做法，宣告中未列出。
   - if：前面以外、目標 skill 保留了來源不允許的大段原文
     - then：將那幾段與所在的檔案交回給交辦它的 skill，到此結束。
     - 例：原站只允許簡短摘錄。
   - if：前面以外、有不符合的
     - then：回到點名那份檔案的步驟。
