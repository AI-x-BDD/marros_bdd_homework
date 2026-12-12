---
name: reproduce-bug-on-trunk
description: 交出已發布版本的 bug 在最新主幹上重現的結果，或主幹上已經修好它的 commit。要修已發布版本的 bug，還不知道主幹上有沒有修好它時使用。
---

# SOP

## Phase 1 -- 主幹上重現得了的 bug，或主幹上修好它的 commit

1. THINK 在最新的主幹上照 bug 的重現步驟跑一次，確認主幹上也有這個 bug，作為先修主幹的依據。
2. THINK 主幹上重現不出來時，從主幹的 git 歷史找修好它的 commit，作為要帶到發布的修正。
   - 如果找不到，就把重現不出來的結果，和只在發布分支上修是例外、之後回歸的風險比較高，交回給交辦它的 skill，到此結束。
3. THINK 對照 bug 的重現步驟，檢查 Phase 1 Step 1 重現的結果和 Phase 1 Step 2 找到的 commit：主幹上重現的是同一個錯；找到的 commit，在它的前一個 commit 上重現得了，在它上面重現不出來。
   - 如果找到的 commit 對不上，就帶著它回到 Phase 1 Step 2，找其他的 commit。
