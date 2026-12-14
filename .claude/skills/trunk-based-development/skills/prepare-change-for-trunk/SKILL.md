---
name: prepare-change-for-trunk
description: 交出同步到最新主幹、每個 commit 都建置通過、可以送審或進主幹的程式碼改動，和記下每一步結果的整合紀錄。要把程式碼改動整合進主幹，包括一天做不完的改動、大規模改名、好幾個 agent 同時在改、主幹或 CI 紅了，或要改好送審過的改動時使用。
---

# SOP

## Phase 1 -- 照專案的規定切好、寫進工作計畫的整合方式

1. THINK 依照本 skill 的 `rules/專案的規定.md`，從專案的 `CLAUDE.md`、`AGENTS.md`、`CONTRIBUTING.md`、README 和 CI 的設定檔，找出這次整合要照的規定，作為切改動、建置和進主幹的依據。
2. THINK 依照本 skill 的 `rules/改動的切法.md` 和 `rules/和別人同時開發.md`，把這次的改動切成依序進主幹的增量和 commit，作為之後改程式和進主幹的單位。
   - 如果工作計畫裡已經切好增量，就照計畫接著做還沒進主幹的下一個增量。
3. THINK 依照本 skill 的 `rules/要先問需求方的情況.md`，對照需求方這次的要求、Phase 1 Step 1 找到的規定和 Phase 1 Step 2 的切法，找出要先問需求方的地方，讓需求方還沒決定的做法不先動手。
   - 如果有，就在開分支、改檔案之前，把找到的風險和替代做法交回給交辦它的 skill，不附整合紀錄，到此結束。
4. WRITE 工作計畫裡還沒有整合的檢查點時，把開工前的 Phase 2、進主幹前的 Phase 4，和審查通過後合回主幹三個檢查點，寫進工作計畫或待辦清單，排在寫程式的步驟前後，讓幾十步之後要進主幹時照計畫做，不靠記憶。

## Phase 2 -- 和最新主幹同步、確認過建置結果的起點

1. WRITE 主幹是這個 session 進主幹的 commit 弄壞時，照 Phase 2 Step 6 帶回的做法 revert 或修好那個 commit，讓主幹先回綠。
2. WRITE 依照本 skill 的 `rules/和主幹同步.md`，把工作副本同步到最新的主幹，讓改動從最新的主幹開始。
3. WRITE 改動要用短命分支、還沒有分支時，依照本 skill 的 `rules/短命分支.md`，從同步好的主幹開一條短命分支，讓改動有自己的分支。
4. WRITE 專案還沒有完整建置的指令時，依照本 skill 的 `rules/建置入口.md`，建一個建置入口，讓起點和之後每次建置都跑同一個指令。
5. DELEGATE 交給 Phase 1 Step 1 找到的完整建置指令，在起點跑一次，交回建置的結果。
   - 如果 CI 已經跑完起點的 commit，就改看 CI 的結果。
6. THINK 依照本 skill 的 `rules/主幹是紅的時.md`，檢查起點的建置是綠的。
   - 如果主幹是這個 session 進主幹的 commit 弄壞的，就帶著那個 commit 和讓主幹回綠的做法回到 Phase 2 Step 1。
   - 如果主幹不是這個 session 進主幹的 commit 弄壞的，這條分支上已經有的 commit 在同步之後壞了，就帶著那個 commit 和失敗的輸出往下，在 Phase 3 Step 1 修好。
   - 如果失敗都是別人弄壞主幹造成的，就往下只在本機做改動。

## Phase 3 -- 一個增量的 commit 都寫好、本機完整建置通過的改動

1. WRITE 還有要改的地方時，依照本 skill 的 `rules/寫改動.md`、`rules/功能旗標.md` 和 `rules/和別人同時開發.md`，照 Phase 1 Step 2 切好的下一個 commit、前面的步驟帶來的失敗，或需求方要改的地方，改程式和測試，commit 成往前的一小步，讓這一步單獨建置得過。
2. DELEGATE 有新的 commit 時，交給 Phase 1 Step 1 找到的完整建置指令，在剛 commit 的這一小步上跑一次，交回建置的結果。
3. THINK 有新的 commit 時，依照本 skill 的 `rules/建置的結果.md`，檢查這一小步的完整建置結果。
   - 如果建置出現起點沒有的失敗，其中有不是看起來是錯的測試造成的，就帶著那些失敗的輸出回到 Phase 3 Step 1。
   - 如果建置出現起點沒有的失敗，都是看起來是錯的測試造成的，就不再做下一個 commit，往下把那些測試留給需求方決定。
   - 如果建置沒有起點沒有的失敗，這個增量還有沒做的 commit，就回到 Phase 3 Step 1。

## Phase 4 -- 同步到最新主幹、每個 commit 都建置通過、決定好怎麼送審、附上整合紀錄的改動

1. WRITE 依照本 skill 的 `rules/和主幹同步.md`，把改動再同步到最新的主幹，讓送審和進主幹的是在主幹最新狀態上建置過的改動。
2. DELEGATE 交給 `git rebase --exec '<Phase 1 Step 1 找到的完整建置指令>' <Phase 4 Step 1 同步到的主幹 commit>`，在要進主幹的每個 commit 上跑完整建置，交回每個 commit 的結果。
   - 如果 rebase 停在建置失敗的 commit，就 `git rebase --abort`，讓分支恢復成 rebase 前的樣子，交回那個 commit 和失敗的輸出。
3. THINK 依照本 skill 的 `rules/建置的結果.md`，檢查要進主幹的每個 commit 在同步之後都建置通過。
   - 如果有失敗是這次的改動弄壞的，不是看起來是錯的測試造成的，就帶著那個 commit 和失敗的輸出回到 Phase 3 Step 1。
   - 如果失敗都是主幹本來就紅，或看起來是錯的測試造成的，就往下把它們留給需求方決定。
4. THINK 依照本 skill 的 `rules/進主幹前的審查.md`，連同 Phase 3 Step 3 和 Phase 4 Step 3 留給需求方決定的事，決定進主幹前要不要送審，和照什麼方式送審，讓交辦它的 skill 知道接著交給誰。
5. WRITE 參照本 skill 的 `templates/整合紀錄.example.md`，寫好到這一步的整合紀錄，讓需求方和審查的人看得到每一步的結果。
   - 如果這次對話還沒有整合紀錄，就複製 `templates/整合紀錄.md` 新增。
   - 如果已經有，就照 `templates/整合紀錄.md` 的結構改寫。
6. WRITE 要送審、專案規定了送審的方式時，照 Phase 4 Step 4 決定的方式和 Phase 1 Step 1 找到的推送權限，附上 Phase 4 Step 5 的整合紀錄送審，例如發 PR，讓審查的人審的是建置過的改動。
7. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查要送審或進主幹的改動和整合紀錄。
   - 如果有不符合的，這次還沒送審，就回到點名那份檔案的步驟。
   - 如果有不符合的，這次已經送審，就把不符合的地方、送審的改動和整合紀錄交回給交辦它的 skill，留給需求方決定，到此結束。
