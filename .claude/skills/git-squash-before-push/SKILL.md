---
name: git-squash-before-push
description: 推送前把還沒推的 commit 依主題壓縮，並把壓縮後的 SHA 回寫進等著它的紀錄。要問使用者推不推，或使用者要推送 commit 之前，必須使用此 skill。
---

# SOP

## Phase 1 -- 使用者確認的壓縮方案

1. READ 用 `git log --reverse --format='%h %s' --name-status @{upstream}..HEAD` 讀出還沒推的 commit 和它們改到的檔案，作為分組的對象。
2. THINK 依照本 skill 的 `rules/壓縮的分組.md`，把還沒推的 commit 分組，替要合併的組擬好壓縮後的 commit 訊息，讓推上去的每個 commit 各是一件完整的事。
3. DELEGATE 執行本 skill 的 `scripts/squash_commits.py`，加上 `--check`，照 Phase 1 Step 2 的分組依序傳入每組的 commit，交回分組檢查通過，或失敗的原因和結束碼。
4. THINK 檢查分組檢查通過。
   - 如果結束碼是 `BAD_GROUPS`，就帶著分組不對的地方回到 Phase 1 Step 2。
   - 如果是 `BASE_NOT_FOUND` 或 `MERGE_COMMIT`，重新分組也解決不了，就先不推，把原因交給使用者。
5. ASK 參照本 skill 的 `templates/壓縮方案.example.md`，照 `templates/壓縮方案.md` 附上分組，請使用者選照方案壓縮後推、不壓縮直接推，或先不推。
   - 如果要調整分組，就回到 Phase 1 Step 2。
   - 如果不壓縮，就改成每個 commit 各自一組。
   - 如果先不推，就到此結束。
   - 如果這批 commit 使用者在這次對話已經選過怎麼推，就不再問，照選的往下，把分組列進交給使用者的結果。

## Phase 2 -- 壓縮好、內容和壓縮前一樣、建置通過的 commit

1. WRITE 把確認的方案裡要合併的組的 commit 訊息，各寫進 repo 以外的暫存檔，留給 Phase 2 Step 2 的腳本當訊息。
2. DELEGATE 執行本 skill 的 `scripts/squash_commits.py`，照確認的方案依序傳入每組的 commit 和訊息檔，交回壓縮後的 commit 和備份分支的名稱，或失敗的原因。
3. THINK 對照確認的方案，檢查壓縮後的 commit 照分組排好、訊息照方案。
   - 如果腳本回報失敗，它已經還原成壓縮前的 commit，就先不推，把原因交給使用者。
4. DELEGATE 執行專案的完整建置，例如 `make check`，交回結果。
5. THINK 檢查建置通過。
   - 如果建置失敗，壓縮不是原因，因為內容和壓縮前一樣，就先不推，把失敗的原因交給使用者。

## Phase 3 -- 回寫好 SHA、推上去的 commit

1. DELEGATE 執行本 skill 的 `scripts/fill_record_commits.py`，交回填上 SHA 的紀錄，和找不到 commit 的紀錄。
2. THINK 檢查每條紀錄填的是新增它的那個 commit。
   - 如果有紀錄找不到 commit，就讓它留著「待回寫」，列進交給使用者的結果。
3. WRITE 有填上 SHA 的紀錄時，照專案的 commit 規範把它們提交成新的 commit，不併進被它記下的 commit，免得那些 commit 的 SHA 又變。
4. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查要推的 commit 和回寫的紀錄。
   - 如果有不符合的，就回到點名那份檔案的步驟。
   - 如果都符合，就推上去，推成功後刪掉備份分支。
