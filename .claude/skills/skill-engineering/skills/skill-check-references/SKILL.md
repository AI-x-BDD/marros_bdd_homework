---
name: skill-check-references
description: 列出 skill 點名了卻不存在的檔案、沒有步驟點名的檔案，和一個 skill 不只一份 SOP、點名了不該點名的 skill 的地方。建立或優化 skill 之後，要檢查它的引用時使用。
---

# SOP

## Phase 1 -- 交來的 skill 的引用問題

1. DELEGATE 執行本 skill 的 `scripts/check_skill_references.py`，傳入交來的每個 skill 資料夾，交回點名了卻不存在的檔案、沒有步驟點名的檔案、一個 skill 不只一份 SOP 和點名了不該點名的 skill 的地方，和結束碼。
2. THINK 依 Phase 1 Step 1 交回的結束碼，檢查交來的每個 skill 都檢查過了，讓交辦的 skill 照問題回到對應的步驟。
   - 如果結束碼說讀不到 SKILL.md，就把讀不到的資料夾交回，不往下做。
   - 如果列出了問題，就把問題原樣交回。
