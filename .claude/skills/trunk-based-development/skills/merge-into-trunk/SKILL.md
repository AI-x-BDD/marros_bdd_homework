---
name: merge-into-trunk
description: 交出照專案的方式進了主幹、主幹是綠的、分支收好的改動，和補好進主幹之後結果的整合紀錄。送審的改動審查通過、需求方說這個階段做完可以進主幹，或不必送審的改動要進主幹時使用。
---

# SOP

## Phase 1 -- 同步到最新主幹、每個 commit 都建置通過的改動

1. WRITE 依照同一層的 `../prepare-change-for-trunk/rules/和主幹同步.md`，把交來的改動同步到最新的主幹，讓進主幹的是在主幹最新狀態上建置過的改動。
2. DELEGATE 主幹在交來的改動建置之後前進了時，交給 `git rebase --exec '<交來的完整建置指令>' <Phase 1 Step 1 同步到的主幹 commit>`，在要進主幹的每個 commit 上跑完整建置，交回每個 commit 的結果。
   - 如果 rebase 停在建置失敗的 commit，就 `git rebase --abort`，讓分支恢復成 rebase 前的樣子，交回那個 commit 和失敗的輸出。
3. THINK 主幹前進了時，依照同一層的 `../prepare-change-for-trunk/rules/建置的結果.md`，檢查要進主幹的每個 commit 在同步之後都建置通過。
   - 如果有 commit 建置失敗，就把那個 commit 和失敗的輸出交回給交辦它的 skill，到此結束。

## Phase 2 -- 進了主幹、主幹是綠的、分支收好、附上整合紀錄的改動

1. WRITE 依照本 skill 的 `rules/進主幹的方式.md`，照交來的進主幹的方式，把 Phase 1 同步過、每個都建置過的 commit 進主幹，讓主幹停在建置過的狀態。
2. THINK 檢查進主幹的正是 Phase 1 同步過、每個都建置過的那些 commit。
   - 如果快轉合併失敗，或推不上去，就回到 Phase 1 Step 1。
3. WRITE 主幹是這次的 commit 弄壞時，照 Phase 2 Step 5 帶回的做法 revert 或修好那個 commit，讓主幹先回綠。
4. DELEGATE 交給交來的完整建置指令，在主幹最新的 commit 上跑一次，交回建置的結果。
   - 如果 CI 已經跑完主幹最新的 commit，就改看 CI 的結果。
5. THINK 依照同一層的 `../prepare-change-for-trunk/rules/主幹是紅的時.md`，檢查主幹是綠的。
   - 如果主幹是這次的 commit 弄壞的，就帶著那個 commit 和讓主幹回綠的做法回到 Phase 2 Step 3。
6. WRITE 依照本 skill 的 `rules/收分支和worktree.md`，收掉合回主幹的短命分支和用完的 worktree，讓下一件事從最新的主幹開新的分支。
7. WRITE 參照同一層的 `../prepare-change-for-trunk/templates/整合紀錄.example.md`，照 `../prepare-change-for-trunk/templates/整合紀錄.md` 的結構，在交來的整合紀錄補上同步、進主幹和之後的結果，讓需求方不必重看整段 session，就確認每一步真的做了。
8. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，和前面步驟依照它們決定或寫出產出的 `../prepare-change-for-trunk/rules/和主幹同步.md`、`../prepare-change-for-trunk/rules/主幹是紅的時.md`、`../prepare-change-for-trunk/templates/整合紀錄.md` 和 `../prepare-change-for-trunk/templates/整合紀錄.example.md`，逐條檢查進主幹的改動和整合紀錄。
   - 如果只有整合紀錄不符合，就回到 Phase 2 Step 7。
   - 如果整合紀錄以外有不符合的，就把不符合的地方、進了主幹的 commit 和整合紀錄交回給交辦它的 skill，留給需求方決定，到此結束。
