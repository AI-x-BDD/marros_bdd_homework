---
name: skill-write-license-notice
description: 在 skill 的 SKILL.md 旁寫好授權宣告，列出它改寫自哪些外部來源，和各自的授權。skill 的內容改寫自外部的規格、標準或文章時使用。
---

# SOP

## Phase 1 -- 列齊外部來源的授權宣告

1. RESEARCH 尋訪交來的每個外部來源的作者和授權條款，作為授權宣告要標示的內容。
2. WRITE 參照本 skill 的 `templates/授權宣告.example.md`，照 `templates/授權宣告.md` 把每個來源寫進交來的 skill 的 `授權宣告.md`，和它的 SKILL.md 放在同一層，讓重用或散布這個 skill 的人照授權標示來源。
   - 如果 `授權宣告.md` 已經存在，就照樣板的結構加進去，同一個來源已經有一段的，改寫那一段。
3. THINK 對照 Phase 1 Step 1 尋訪到的授權條款，和本 skill `rules/`、`templates/` 底下的全部檔案，逐條檢查寫好的授權宣告，和交來的 skill 保留的原文。
   - 如果標示的方式不符合來源的授權條款，例如少了作者，就回到 Phase 1 Step 2。
   - 如果交來的 skill 保留了來源不允許的大段原文，例如原站只允許簡短摘錄，就把那幾段和它們所在的檔案交回給交辦它的 skill。
   - 如果有其他不符合的，就回到點名那份檔案的步驟。
