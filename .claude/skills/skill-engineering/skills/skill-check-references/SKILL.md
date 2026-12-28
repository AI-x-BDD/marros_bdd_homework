---
name: skill-check-references
description: 列出 skill 點名但不存在的檔案、無步驟點名的檔案、用到卻未寫明的外面的 skill，與一個 skill 有多份 SOP 的地方。建立或優化 skill 之後，要檢查它的引用時使用。
---

# SOP

## Phase 1 -- 目標 skill 的引用問題

1. DELEGATE 執行本 skill 的 [`scripts/check_skill_references.py`](scripts/check_skill_references.py)。
   - 輸入：每個目標 skill 的資料夾
   - 交回：
     - 點名但不存在的檔案
     - 無步驟點名的檔案
     - 目標不存在的 Markdown 連結
     - 用到、但 `compatibility` 未寫明的外面的 skill
     - 一個 skill 有多份 SOP 的地方
     - 結束碼
2. THINK 檢查目標 skill 的引用。
   - 對照：
     - Phase 1 Step 1 交回的問題
     - Phase 1 Step 1 交回的結束碼
   - 檢查項目：
     - 每個目標 skill 都已檢查過。
     - 點名的檔案都存在。
     - 每個檔案都有步驟點名。
     - 每個 Markdown 連結的目標都存在。
     - 用到的外面的 skill，都寫在外觀 skill 的 `compatibility`。
     - 每個 skill 只有一份 SOP。
   - if：結束碼表示讀不到 SKILL.md
     - then：將讀不到的資料夾交回給交辦它的 skill，到此結束。
   - if：前面以外、有不符合的
     - then：將 Phase 1 Step 1 列出的問題原樣交回給交辦它的 skill。
