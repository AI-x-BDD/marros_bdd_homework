---
name: reproduce-bug-on-trunk
description: 交出已發布版本的 bug 在最新主幹上重現的結果，或主幹上已經修好該 bug 的 commit。要修已發布版本的 bug、尚不知道主幹上是否已修好時使用。
---

# SOP

## Phase 1 -- 主幹上重現得出的 bug，或主幹上修好該 bug 的 commit

1. THINK 在最新的主幹上，依照重現步驟重現已發布版本的 bug。
   - 目的：確認主幹上也有這個 bug，須先修主幹
   - 輸入：bug 的重現步驟
2. THINK 從主幹的 git 歷史找出修好這個 bug 的 commit。
   - 前提：主幹上重現不出這個 bug
   - 目的：作為要帶到發布的修正
   - if：找不到修好這個 bug 的 commit
     - then：將重現不出的結果交回給交辦它的 skill，並說明只在發布分支上修是例外、之後回歸的風險較高，到此結束。
3. THINK 檢查 Phase 1 Step 1 重現的結果與 Phase 1 Step 2 找到的 commit。
   - 對照：bug 的重現步驟
   - 檢查項目：
     - 主幹上重現的是同一個錯誤。
     - 在找到的 commit 的前一個 commit 上，重現得出這個 bug。
     - 在找到的 commit 上，重現不出這個 bug。
   - if：找到的 commit 不符合
     - then：帶著它回到 Phase 1 Step 2，找其他的 commit。
