---
name: merge-into-trunk
description: 交出依照專案的方式進主幹、主幹是綠的、分支已清理的改動，與補上進主幹後結果的整合紀錄。送審的改動審查通過、需求方判定這個階段做完可以進主幹，或不需送審的改動要進主幹時使用。
---

# SOP

## Phase 1 -- 同步到最新主幹、每個 commit 都建置通過的改動

1. WRITE 將交來的改動同步到最新的主幹。
   - 目的：使進主幹的，是在主幹最新狀態上建置過的改動
   - 依照：同一層的 [`../prepare-change-for-trunk/rules/和主幹同步.md`](../prepare-change-for-trunk/rules/和主幹同步.md)
2. DELEGATE 以 `git rebase --exec '<交來的完整建置指令>' <Phase 1 Step 1 同步到的主幹 commit>`，在要進主幹的每個 commit 上執行完整建置。
   - 前提：主幹在交來的改動建置之後前進了
   - 交回：每個 commit 的建置結果
   - if：rebase 停在建置失敗的 commit
     - then：執行 `git rebase --abort` 使分支恢復為 rebase 前的狀態，交回該 commit 與失敗的輸出。
3. THINK 檢查要進主幹的每個 commit 在同步後都建置通過。
   - 前提：主幹在交來的改動建置之後前進了
   - 依照：同一層的 [`../prepare-change-for-trunk/rules/建置的結果.md`](../prepare-change-for-trunk/rules/建置的結果.md)
   - if：有 commit 建置失敗
     - then：將該 commit 與失敗的輸出交回給交辦它的 skill，到此結束。

## Phase 2 -- 已進主幹、主幹是綠的、分支已清理、附上整合紀錄的改動

1. WRITE 使 Phase 1 同步過、每個都建置過的 commit 進主幹。
   - 目的：使主幹停在建置過的狀態
   - 輸入：交來的進主幹方式
   - 依照：本 skill 的 [`rules/進主幹的方式.md`](rules/進主幹的方式.md)
2. THINK 檢查進主幹的正是 Phase 1 同步過、每個都建置過的 commit。
   - if：快轉合併失敗或推送被拒
     - then：回到 Phase 1 Step 1。
3. WRITE 依照 Phase 2 Step 5 帶回的做法，revert 或修正使主幹變紅的 commit。
   - 前提：使主幹變紅的是本次的 commit
   - 目的：使主幹先恢復為綠的
4. DELEGATE 以交來的完整建置指令，在主幹最新的 commit 上執行一次。
   - 交回：建置的結果
   - if：CI 已經執行完主幹最新的 commit
     - then：改看 CI 的結果。
5. THINK 檢查主幹是綠的。
   - 依照：同一層的 [`../prepare-change-for-trunk/rules/主幹是紅的時.md`](../prepare-change-for-trunk/rules/主幹是紅的時.md)
   - if：使主幹變紅的是本次的 commit
     - then：帶著該 commit 與使主幹恢復為綠的做法回到 Phase 2 Step 3。
6. WRITE 清理合回主幹的短命分支與用完的 worktree。
   - 目的：使下一件事從最新的主幹開新的分支
   - 依照：本 skill 的 [`rules/收分支和worktree.md`](rules/收分支和worktree.md)
7. WRITE 在交來的整合紀錄補上同步、進主幹與進主幹後的結果。
   - 目的：使需求方不需重看整段 session，即可確認每一步確實做了
   - 樣板：同一層的 [`../prepare-change-for-trunk/templates/整合紀錄.md`](../prepare-change-for-trunk/templates/整合紀錄.md)
   - 範例：同一層的 [`../prepare-change-for-trunk/templates/整合紀錄.example.md`](../prepare-change-for-trunk/templates/整合紀錄.example.md)
8. THINK 逐條檢查進主幹的改動與整合紀錄。
   - 對照：
     - 本 skill [`rules/`](rules/) 與 `templates/` 底下的全部檔案
     - 同一層的 [`../prepare-change-for-trunk/rules/和主幹同步.md`](../prepare-change-for-trunk/rules/和主幹同步.md)
     - 同一層的 [`../prepare-change-for-trunk/rules/主幹是紅的時.md`](../prepare-change-for-trunk/rules/主幹是紅的時.md)
     - 同一層的 [`../prepare-change-for-trunk/templates/整合紀錄.md`](../prepare-change-for-trunk/templates/整合紀錄.md)
     - 同一層的 [`../prepare-change-for-trunk/templates/整合紀錄.example.md`](../prepare-change-for-trunk/templates/整合紀錄.example.md)
   - if：只有整合紀錄不符合
     - then：回到 Phase 2 Step 7。
   - if：前面以外、有不符合的
     - then：將不符合的地方、進主幹的 commit 與整合紀錄交回給交辦它的 skill，留給需求方決定，到此結束。
