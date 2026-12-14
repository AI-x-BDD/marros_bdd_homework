---
name: summarize-user-interviews
description: 將使用者訪談的逐字稿整理成給產品團隊的洞察報告。拿到一批訪談逐字稿，要使產品團隊知道使用者卡在哪裡時使用。
---

# SOP

## Phase 1 -- 每場訪談標好出處的中文痛點

1. THINK 標出每一份逐字稿中，受訪者說自己卡住或抱怨的段落。
   - 目的：作為報告要歸納的痛點
   - 輸入：`interviews/` 底下的每一份逐字稿
   - 依照：本 skill 的 [`rules/痛點的判斷.md`](rules/痛點的判斷.md)
2. THINK 替每個痛點記下受訪者與逐字稿的行號。
   - 目的：使報告的每個結論都查得到出處
3. DELEGATE 執行同一層的 [`../translate-doc/SKILL.md`](../translate-doc/SKILL.md)。
   - 前提：有英文訪談的痛點
   - 輸入：英文訪談的痛點
   - 交回：每個痛點的中文譯文
4. THINK 檢查每個英文痛點都交回了中文譯文。
   - 前提：有英文訪談的痛點
   - 對照：英文訪談的痛點
   - if：有痛點未交回譯文
     - then：帶著這些痛點回到 Phase 1 Step 3。

## Phase 2 -- 給產品團隊的訪談洞察報告

1. THINK 將各場訪談的痛點，依背後相同的問題歸成主題。
   - 目的：使產品團隊看到的是問題，而非零散的抱怨
2. WRITE 將每個主題與該主題的痛點、出處寫入 `reports/訪談洞察.md`。
   - 目的：供產品團隊排定下一季的優先順序
   - 樣板：本 skill 的 [`templates/訪談洞察.md`](templates/訪談洞察.md)
   - 範例：本 skill 的 [`templates/訪談洞察.example.md`](templates/訪談洞察.example.md)
3. THINK 逐條檢查報告。
   - 對照：
     - Phase 1 標出的痛點與出處
     - 本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
   - 檢查項目：
     - 每個痛點都歸入一個主題。
     - 每個痛點都寫了出處。
   - if：有痛點未歸入主題
     - then：回到 Phase 2 Step 1。
   - if：前面以外、有不符合的
     - then：回到點名那份檔案的步驟。
