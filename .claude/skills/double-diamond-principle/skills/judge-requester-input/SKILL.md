---
name: judge-requester-input
description: 判斷需求方對一個已有 feature 檔的需求帶來的回覆、新資訊或回饋，記下需求方拍板的 brief 或方案，或交回要回頭的原因。需求方回覆了交給他拍板的 brief 或方案，或帶來新資訊、回饋時使用。
---

# SOP

## Phase 1 -- 記好需求方拍板的 feature 檔、只有需求方這次的話，或需求方這次的話和要回頭的原因

1. THINK 依照本 skill 的 `rules/回頭的時機.md`，對照這個需求的 feature 檔，判斷需求方這次的話是拍板，還是要改的地方、新資訊或回饋，讓接著走的階段照的是需求方最新的話。
   - 如果「階段」不是交付完成，brief 的問題定義錯了或漏了，或需求方要改 brief 或 scenario，就把要重新界定問題的原因和需求方這次的話交回給交辦它的 skill，到此結束。
   - 如果「階段」不是交付完成，brief 和 scenario 都不改，需求方要調整方案或對選定的方案有異議，就把要另想方案的原因和需求方這次的話交回給交辦它的 skill，到此結束。
   - 如果「階段」不是交付完成，需求方沒有拍板，這次的話也不改 brief、scenario 和方案，就只把需求方這次的話交回給交辦它的 skill，到此結束。
   - 如果「階段」是交付完成，回饋還是同一個問題，就把要另想方案的原因和需求方這次的話交回給交辦它的 skill，到此結束。
   - 如果「階段」是交付完成，回饋顯示問題本身不同，就把要開新的一輪的原因和需求方這次的話交回給交辦它的 skill，到此結束。
2. WRITE 依照同一層的 `../define-problem/rules/收斂點的拍板.md` 和 `../define-problem/rules/feature檔的寫法.md`，參照 `../define-problem/templates/feature檔.example.feature`，照 `../define-problem/templates/feature檔.feature` 的結構，把需求方的拍板記進 feature 檔，讓接著走的階段和下一個 session 照的是需求方拍板的結果。
   - 如果「階段」是定義或回頭時的發現，需求方確認了 brief 或交代不用問、直接做，就把「階段」改成發展。
   - 如果「階段」是發展，需求方選定了方案或交代不用問、直接做，就寫上選定的或推薦的「方案」，「階段」改成交付。
3. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，和 Phase 1 Step 2 點名的同一層檔案，逐條檢查 feature 檔。
   - 如果有不符合的，就回到點名那份檔案的步驟。
