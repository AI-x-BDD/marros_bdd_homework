---
name: judge-requester-input
description: 判斷需求方對已有 feature 檔的需求帶來的訊息，記下需求方拍板的 brief 或方案，或交回回頭的原因。需求方回答了交給他拍板的 brief 或方案，或帶來新資訊、回饋時使用。
---

# SOP

## Phase 1 -- 記下需求方拍板的 feature 檔、只有需求方本次的訊息，或需求方本次的訊息與回頭的原因

1. THINK 判斷需求方本次的訊息是拍板，或是要修改的地方、新資訊或回饋。
   - 目的：使接著走的階段依照需求方最新的訊息
   - 依照：本 skill 的 [`rules/回頭的時機.md`](rules/回頭的時機.md)
   - 對照：需求的 feature 檔
   - if：「階段」不是交付完成，且 brief 錯了、漏了，或需求方要修改 brief 或 scenario
     - then：將要重新界定問題的原因與需求方本次的訊息交回給交辦它的 skill，到此結束。
   - if：前面以外、「階段」不是交付完成、需求方要調整方案或對選定的方案有異議
     - then：將要另擬方案的原因與需求方本次的訊息交回給交辦它的 skill，到此結束。
   - if：前面以外、「階段」不是交付完成、需求方未拍板
     - then：只將需求方本次的訊息交回給交辦它的 skill，到此結束。
   - if：「階段」是交付完成、回饋仍是同一個問題
     - then：將要另擬方案的原因與需求方本次的訊息交回給交辦它的 skill，到此結束。
   - if：「階段」是交付完成、回饋顯示問題本身不同
     - then：將要開始新的一輪的原因與需求方本次的訊息交回給交辦它的 skill，到此結束。
2. WRITE 將需求方的拍板記進 feature 檔。
   - 目的：使接著走的階段與下一個 session 依照需求方拍板的結果
   - 依照：
     - 同一層的 [`../define-problem/rules/收斂點的拍板.md`](../define-problem/rules/收斂點的拍板.md)
     - 同一層的 [`../define-problem/rules/feature檔的寫法.md`](../define-problem/rules/feature檔的寫法.md)
   - 樣板：同一層的 [`../define-problem/templates/feature檔.feature`](../define-problem/templates/feature檔.feature)
   - 範例：同一層的 [`../define-problem/templates/feature檔.example.feature`](../define-problem/templates/feature檔.example.feature)
   - if：「階段」是定義或回頭時的發現、需求方確認了 brief 或交代「不用問，直接做」
     - then：將「階段」改成發展。
   - if：「階段」是發展、需求方選定了方案或交代「不用問，直接做」
     - then：寫上選定的或推薦的「方案」，並將「階段」改成交付。
3. THINK 逐條檢查 feature 檔。
   - 對照：
     - 本 skill [`rules/`](rules/) 與 `templates/` 底下的全部檔案
     - Phase 1 Step 2 點名的同一層檔案
   - if：有不符合的
     - then：回到點名那份檔案的步驟。
