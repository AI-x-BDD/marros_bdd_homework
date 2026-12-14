---
name: prepare-change-for-trunk
description: 交出同步到最新主幹、每個 commit 都建置通過、可以送審或進主幹的改動，與記下每一步結果的整合紀錄。要使改動進主幹時使用，包括改動一天做不完、大規模改名、多個 agent 同時在改、主幹或 CI 是紅的，或要修改送審過的改動。
---

# SOP

## Phase 1 -- 依照專案的規定切好、寫入工作計畫的整合方式

1. THINK 找出本次整合依照的專案規定。
   - 目的：作為切分改動、建置與進主幹時依照的規定
   - 輸入：
     - 專案的 `CLAUDE.md`
     - 專案的 `AGENTS.md`
     - 專案的 `CONTRIBUTING.md`
     - 專案的 README
     - 專案 CI 的設定檔
   - 依照：本 skill 的 [`rules/專案的規定.md`](rules/專案的規定.md)
2. THINK 將本次的改動切成依序進主幹的增量與 commit。
   - 目的：作為之後修改程式與進主幹的單位
   - 依照：
     - 本 skill 的 [`rules/改動的切法.md`](rules/改動的切法.md)
     - 本 skill 的 [`rules/和別人同時開發.md`](rules/和別人同時開發.md)
   - if：工作計畫中已經切好增量
     - then：依照工作計畫接著做尚未進主幹的下一個增量。
3. THINK 找出須先詢問需求方的地方。
   - 目的：需求方尚未決定的做法，不先動手
   - 輸入：
     - 需求方本次的要求
     - Phase 1 Step 1 找到的規定
     - Phase 1 Step 2 的切法
   - 依照：本 skill 的 [`rules/要先問需求方的情況.md`](rules/要先問需求方的情況.md)
   - if：有須先詢問需求方的地方
     - then：在開分支、修改檔案之前，將找到的風險與替代做法交回給交辦它的 skill，不附整合紀錄，到此結束。
4. WRITE 將整合的三個檢查點寫入工作計畫，排在寫程式的步驟前後。
   - 前提：工作計畫中尚無整合的檢查點
   - 目的：使幾十步之後要進主幹時，依照工作計畫做，不依賴記憶
   - 輸入：
     - 開工前：本 skill 的 Phase 2
     - 進主幹前：本 skill 的 Phase 4
     - 審查通過後：合回主幹

## Phase 2 -- 與最新主幹同步、確認過建置結果的起點

1. WRITE 依照 Phase 2 Step 6 帶回的做法，revert 或修正使主幹變紅的 commit。
   - 前提：使主幹變紅的是本 session 進主幹的 commit
   - 目的：使主幹先恢復為綠的
2. WRITE 將工作副本同步到最新的主幹。
   - 目的：使改動從最新的主幹開始
   - 依照：本 skill 的 [`rules/和主幹同步.md`](rules/和主幹同步.md)
3. WRITE 從同步好的主幹開一條短命分支。
   - 前提：改動須使用短命分支，且尚無分支
   - 目的：使改動有自己的分支
   - 依照：本 skill 的 [`rules/短命分支.md`](rules/短命分支.md)
4. WRITE 新增一個建置入口。
   - 前提：專案尚無完整建置指令
   - 目的：使起點與之後的每次建置，都執行同一個指令
   - 依照：本 skill 的 [`rules/建置入口.md`](rules/建置入口.md)
5. DELEGATE 以 Phase 1 Step 1 找到的完整建置指令，在起點執行一次。
   - 交回：建置的結果
   - if：CI 已經執行完起點的 commit
     - then：改看 CI 的結果。
6. THINK 檢查起點的建置是綠的。
   - 依照：本 skill 的 [`rules/主幹是紅的時.md`](rules/主幹是紅的時.md)
   - if：使主幹變紅的是本 session 進主幹的 commit
     - then：帶著該 commit 與使主幹恢復為綠的做法回到 Phase 2 Step 1。
   - if：前面以外、分支上原有的 commit 在同步後建置失敗
     - then：帶著該 commit 與失敗的輸出往下，在 Phase 3 Step 1 修好。
   - if：失敗都是別人的 commit 使主幹變紅造成的
     - then：往下只在本機修改。

## Phase 3 -- 一個增量的 commit 都已寫好、本機完整建置通過的改動

1. WRITE 將程式與測試的修改寫成往前一小步的 commit。
   - 前提：尚有要修改的地方
   - 目的：使這個 commit 單獨建置也通過
   - 輸入：
     - Phase 1 Step 2 切好的下一個 commit
     - 前面的步驟帶來的失敗
     - 需求方要修改的地方
   - 依照：
     - 本 skill 的 [`rules/寫改動.md`](rules/寫改動.md)
     - 本 skill 的 [`rules/功能旗標.md`](rules/功能旗標.md)
     - 本 skill 的 [`rules/和別人同時開發.md`](rules/和別人同時開發.md)
2. DELEGATE 以 Phase 1 Step 1 找到的完整建置指令，在剛寫好的 commit 上執行一次。
   - 前提：有新的 commit
   - 交回：建置的結果
3. THINK 檢查剛寫好的 commit 的完整建置結果。
   - 前提：有新的 commit
   - 依照：本 skill 的 [`rules/建置的結果.md`](rules/建置的結果.md)
   - if：建置出現起點未出現的失敗，且有失敗不是看似有誤的測試造成
     - then：帶著這些失敗的輸出回到 Phase 3 Step 1。
   - if：前面以外、建置出現起點未出現的失敗
     - then：不再寫下一個 commit，往下將造成失敗的測試留給需求方決定。
   - if：建置無起點未出現的失敗、這個增量還有尚未寫的 commit
     - then：回到 Phase 3 Step 1。

## Phase 4 -- 同步到最新主幹、每個 commit 都建置通過、決定好送審方式、附上整合紀錄的改動

1. WRITE 將改動再同步到最新的主幹。
   - 目的：使送審與進主幹的，是在主幹最新狀態上建置過的改動
   - 依照：本 skill 的 [`rules/和主幹同步.md`](rules/和主幹同步.md)
2. DELEGATE 以 `git rebase --exec '<Phase 1 Step 1 找到的完整建置指令>' <Phase 4 Step 1 同步到的主幹 commit>`，在要進主幹的每個 commit 上執行完整建置。
   - 交回：每個 commit 的建置結果
   - if：rebase 停在建置失敗的 commit
     - then：執行 `git rebase --abort` 使分支恢復為 rebase 前的狀態，交回該 commit 與失敗的輸出。
3. THINK 檢查要進主幹的每個 commit 在同步後都建置通過。
   - 依照：本 skill 的 [`rules/建置的結果.md`](rules/建置的結果.md)
   - if：有失敗是本次的改動造成、且不是看似有誤的測試造成
     - then：帶著該 commit 與失敗的輸出回到 Phase 3 Step 1。
   - if：失敗都來自原本就是紅的主幹，或看似有誤的測試
     - then：往下將這些失敗留給需求方決定。
4. THINK 決定進主幹前是否送審，與送審的方式。
   - 目的：使交辦它的 skill 知道接著交給誰
   - 輸入：Phase 3 Step 3 與 Phase 4 Step 3 留給需求方決定的事
   - 依照：本 skill 的 [`rules/進主幹前的審查.md`](rules/進主幹前的審查.md)
5. WRITE 寫好到這一步為止的整合紀錄。
   - 目的：使需求方與審查者看得到每一步的結果
   - 樣板：本 skill 的 [`templates/整合紀錄.md`](templates/整合紀錄.md)
   - 範例：本 skill 的 [`templates/整合紀錄.example.md`](templates/整合紀錄.example.md)
   - if：本次對話尚無整合紀錄
     - then：複製樣板新增。
   - if：本次對話已經有整合紀錄
     - then：依照樣板的結構改寫。
6. WRITE 附上 Phase 4 Step 5 的整合紀錄送審。
   - 前提：要送審，且專案規定了送審的方式
   - 目的：使審查者審的是建置過的改動
   - 輸入：
     - Phase 4 Step 4 決定的送審方式
       - 例：發 PR
     - Phase 1 Step 1 找到的推送權限
7. THINK 逐條檢查要送審或進主幹的改動與整合紀錄。
   - 對照：本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
   - if：有不符合的、本次已經送審
     - then：將不符合的地方、送審的改動與整合紀錄交回給交辦它的 skill，留給需求方決定，到此結束。
   - if：前面以外、有不符合的
     - then：回到點名那份檔案的步驟。
