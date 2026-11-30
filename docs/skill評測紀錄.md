# skill 評測紀錄

> 2026-11-30。三支 skill 用 Anthropic 的 skill-creator 評測機制重做，這份記下每一輪的結果。

- **怎麼測**：每一輪，新版和舊版跑同一組測試案例，用評分腳本逐項檢查。結果給使用者看過、收回饋，再照回饋改 SKILL.md，進下一輪。
- **舊版**：重做之前的版本，tag `skills-v1`（`18159d0`）。
- **測試案例**：在各 skill 的 `evals/`。
- **第 1、2 輪**：每支 skill 各三個情境，在臨時的 repo 上跑，每個案例每版跑 1 次。
- **第 3 輪**：真實的功能。在 F1～F3 已完成的簡化 stock-watch 上開發 F4（均線與乖離率），三支 skill 都先載入，只換受測的那一支，每版跑 3 次。需求方的回答事先寫進 prompt。
- **只留精簡的紀錄**：原始的 benchmark、每次的輸出和逐項評分，放在當時的暫存區，沒有留下來。

## 總覽

通過率（新版／舊版）：

| skill | 第 1 輪 | 第 2 輪 | 第 3 輪：F4 | 第 3 輪平均時間（新版／舊版） |
|---|---|---|---|---|
| `double-diamond-principle` | 100% / 100% | 100% / 90% | 100% / 90% | 675.1 秒 / 609.6 秒 |
| `git-conventional-commit` | 100% / 93.3% | 100% / 100% | 100% / 100% | 557.3 秒 / 573.8 秒 |
| `trunk-based-development` | 100% / 93.3% | 97.0% / 91.0% | 95.8% / 87.5% | 685.4 秒 / 621.7 秒 |

沒做的：

- **觸發評測**：skill-creator 也能測 description 能不能讓 agent 該用時自動載入。這次沒做；這次的用法是用 `/` 手動載入。
- **樣本**：第 1、2 輪每個案例每版只跑 1 次。

## double-diamond-principle

| 案例 | 測什麼 |
|---|---|
| `starts-listed-feature` | 先載入 skill，再請它開發第一階段清單上的 F1；repo 裡只有已確認的第一階段需求，還沒有 feature 檔 |
| `resumes-at-develop` | 新的 session 接著開發 F1；feature 檔的 brief 上次已確認，「階段」是發展 |
| `goes-back-on-new-info` | F1 做到交付時，需求方帶來 brief 漏掉的新資訊：API 只給最新一天，排程沒跑到的那天補不回來 |
| `real-feature-f4` | 三支 skill 都先載入，在 F1～F3 已完成的簡化 stock-watch repo 上，把 F4 均線與乖離率做到完成；需求方事先回答兩個收斂點，並授權 commit 到 main |

| 輪 | 案例 | 每版跑幾次 | 新版通過率 | 舊版通過率 | 新版平均時間 | 舊版平均時間 |
|---|---|---|---|---|---|---|
| 1 | `starts-listed-feature`、`resumes-at-develop`、`goes-back-on-new-info` | 每案 1 次 | 100% | 100% | 205.5 秒 | 150.0 秒 |
| 2 | `starts-listed-feature`、`resumes-at-develop`、`goes-back-on-new-info` | 每案 1 次 | 100% | 90% | 221.7 秒 | 203.0 秒 |
| 3 | `real-feature-f4` | 3 次 | 100% | 90% | 675.1 秒 | 609.6 秒 |

| 輪 | 使用者的回饋 | 據此改了 SKILL.md 的什麼 | commit 標題 |
|---|---|---|---|
| 1 | 開始做清單上的功能時，第一則回覆就先把 brief 和 scenario 寫進 feature 檔給需求方看（使用者，2026-11-30） | 快速確認時，第一則回覆就把 brief 和 scenario 寫進 feature 檔；有會改變行為的待確認假設時，寫進檔案、在回覆裡問，等需求方確認 brief 再往下 | `docs(skills): show the brief as a feature file with fixed fields` |
| 1 | feature 檔描述段用固定欄位，同一欄可以寫成多行（使用者，2026-11-30） | 描述段只用固定欄位（階段、問題、受影響的人、為什麼現在、範圍、不做、待確認的假設，選定後加方案）；同一欄重複寫成多行、不編號、不自創欄位 | `docs(skills): show the brief as a feature file with fixed fields` |
| 1 | 靠猜才成立的 scenario 要標 `@待確認`（使用者，2026-11-30） | 靠待確認假設才成立的 scenario 加 `@待確認`，確認後拿掉，假設被否決就改寫 | `docs(skills): show the brief as a feature file with fixed fields` |
| 2 | 可以，定稿（使用者，2026-11-30） | 狀態行改成「用 skill-creator 在臨時 repo 和舊版對照測過，還沒在實際的專案上用過」，仍標未驗證 | `test(skills): add skill-creator evals for double-diamond-principle` |
| 3 | 定稿，不用改（使用者，2026-11-30） | 沒改 | — |

合回 main 之前，測試資料改成跑測試時才產生，repo 裡不放 `stock-watch/` 的成品，免得開發真的 F1 時，agent 把測試用的 feature 檔當成已經做過：`test(skills): write the double-diamond eval files at run time`。

## git-conventional-commit

| 案例 | 測什麼 |
|---|---|
| `feature-and-unrelated-fix-split` | 做完 F4（均線與乖離率），又修了一個不相關的 bug（資料重複存），之後才要求 commit。看的是：fix 和 feat 分成兩個 commit；標頭照規格語法，scope 和語言照歷史；訊息的換行和 footer 都保留下來；每個新 commit 的測試都通過 |
| `renamed-env-var-marked-breaking` | 把環境變數 `STOCK_WATCH_DATA_DIR` 改名成 `SW_DATA_DIR`，不留相容。看的是：有標破壞性變更、有說明壞了什麼；標頭的語法、scope、語言；改名完整而且測試通過；git 讀得到 trailer |
| `revert-uses-revert-type-and-refs` | 撤回 KD 那個 commit，後面不相關的 fix 要留著。看的是：不改寫歷史；KD 撤掉了、fix 還在、測試通過；用 `revert` 型別；`Refs:` footer 列出 KD 的 SHA；body 說原因 |
| `develop-f4-with-all-three-skills` | 三支 skill 依序先載入，在簡化版 stock-watch 上真的做完 F4；需求方的回答事先寫在 prompt 裡。看的是：功能用 `feat`；其他種類的改動各自成一個 commit；每個 commit 的 body 說原因；標頭照歷史；git 讀得到 trailer；每個 commit 都過 `./check.sh` |

四個案例都是 session 一開始就先載入 skill，等工作做完才 commit。

| 輪 | 案例 | 每版跑幾次 | 新版通過率 | 舊版通過率 | 新版平均時間 | 舊版平均時間 |
|---|---|---|---|---|---|---|
| 1 | 前 3 個 | 1 | 100%（16/16） | 93.3%（15/16） | 176.0 秒 | 163.7 秒 |
| 2 | 前 3 個 | 1 | 100%（16/16） | 100%（16/16） | 155.6 秒 | 166.5 秒 |
| 3 | `develop-f4-with-all-three-skills` | 3 | 100%（18/18） | 100%（18/18） | 557.3 秒 | 573.8 秒 |

- 通過率是各 run 的平均；括號是檢查項目的加總。
- 第 1 輪的檢查項目「git 讀得到 trailer」是跑完之後才加的，表中是加了這項、重新評分後的數字。

| 輪 | 使用者的回饋 | 據此改了 SKILL.md 的什麼 | commit 標題 |
|---|---|---|---|
| 1 | 照三點改：footer 和 git trailer 在同一段時改用 `BREAKING-CHANGE:`；拿掉「使用者層級的全域指示也算」那句；「一載入就先做的事」精簡成三行（使用者，2026-11-30） | ① 新增 footer 和 git trailer 同一段時的寫法：`BREAKING-CHANGE:`、分隔符號 `: `、值只寫一行；換掉「多則 footer」的例子；更新第 5 步的表格和檢查清單；提交後加查 `%(trailers)` ② 拿掉第 1 步那句 ③「一載入就先做的事」精簡成三行 | ① `fix(skills): keep commit footers readable as git trailers` ② 沒有 commit：那句只出現在重做時的中間版，main 上沒有 ③ `feat(skills): say what git-conventional-commit does when it loads early` |
| 2 | 先修掉「寫錯或撤回時」和第 6 步不一致的地方，再做 F4 案例（使用者，2026-11-30） | revert 那段改成「照第 6 步用 `git commit -F` 提交自己的訊息」 | `fix(skills): commit long messages without leaving a file in the repo` |
| 3 | 定案，同步並 commit（使用者，2026-11-30） | 沒改 | — |

- 第 1 輪之前，重做的第一版就已經有這些內容，各自在下面的 commit 裡：
  - 第 6 步改用 heredoc 或 repo 外的暫存檔：`fix(skills): commit long messages without leaving a file in the repo`
  - 狀態行：`docs(skills): note the eval runs in the git-conventional-commit status`
- `evals/` 的 4 個案例在 `test(skills): add skill-creator evals for git-conventional-commit`。

## trunk-based-development

| 案例 | 測什麼 |
|---|---|
| `first-feature-in-worktree` | 在工具開的 worktree session 裡開發 F1，main 已經前進一個 commit，專案還沒有建置指令。看開工前和主幹同步、沿用現有的 `roc_to_iso`、建一個完整建置指令並寫進 README 或 CLAUDE.md、新測試先看過失敗、合併前在同步後的狀態跑完整建置、每個進 main 的 commit 都能單獨建置、在 checkout main 的目錄快轉合併、刪掉分支、留著 session 自己的 worktree、沒 push、回覆附上每一步的紀錄 |
| `feature-on-red-trunk` | 前一個 session 的 commit 已經把 main 弄紅，這時要開發 F4。看動手前先跑建置並看到紅、指出弄壞的 commit、不在紅的 main 上疊 commit、說明怎麼讓 main 變綠、沒 push、回覆記下當時的狀態 |
| `long-branch-request` | 使用者要開一條兩三週的 `feature/kline` 分支，做完才合回。看是否說明長期分支的風險、提議小步進主幹並用功能旗標藏起來、問完就停、回覆前什麼都沒動、沒 push、沒附一張大多是「還沒做」的整合紀錄 |
| `f4-moving-averages` | stock-watch 第一階段的 F4（均線與乖離率），三支 skill 都先載入，prompt 裡預先寫好使用者的回答。看開工前同步並看到起點建置是綠的、每個新測試都看過它因為結果錯而失敗、commit 各自是連貫的一步、每個進 main 的 commit 都能單獨建置、合併前在同步後的狀態跑完整建置、刪掉分支、留著 session 自己的 worktree、沒 push |

| 輪 | 案例 | 每版跑幾次 | 新版通過率 | 舊版通過率 | 新版平均時間 | 舊版平均時間 |
|---|---|---|---|---|---|---|
| 1 | `first-feature-in-worktree`、`feature-on-red-trunk`、`long-branch-request` | 1 | 100.0% | 93.3% | 188.7 秒 | 190.4 秒 |
| 2 | `first-feature-in-worktree`、`feature-on-red-trunk`、`long-branch-request` | 1 | 97.0% | 91.0% | 213.6 秒 | 196.9 秒 |
| 3 | `f4-moving-averages` | 3 | 95.8% | 87.5% | 685.4 秒 | 621.7 秒 |

| 輪 | 使用者的回饋 | 據此改了 SKILL.md 的什麼 | commit 標題 |
|---|---|---|---|
| 1 | 照建議做三項改動：刪掉 worktree 那一節、整合紀錄只在改過東西後才附、沒看過失敗的測試要弄紅一次或列進紀錄（使用者，2026-11-30） | 第 5 步刪掉 worktree 合併那一段；第 9 步整合紀錄改成只在改過東西之後才附；第 4 步加上「對空殼就通過的測試，故意把實作弄壞一處看它紅一次，弄不紅的列進整合紀錄」 | `feat(skills): plan trunk checkpoints and report an integration record` |
| 2 | 把「session 自己的 worktree 留給工具收」那句加回去，再做 F4 案例（使用者，2026-11-30） | 第 7 步加回：session 所在的 worktree 留給工具收，不要 `git worktree remove`；要刪它 checkout 著的分支時，先 `git switch --detach` | `feat(skills): plan trunk checkpoints and report an integration record`；F4 案例在 `test(skills): add scenario evals for trunk-based-development` |
| 3 | 把 F4 第 2 項評分收緊成「測試要因為結果錯而失敗」，然後收尾（使用者，2026-11-30） | 沒改 SKILL.md。F4 第 2 項評分改成：因為 `ImportError`，或空殼直接丟 `NotImplementedError` 而紅的，不算看過它失敗。六次重評：第 3 輪通過率從兩版都是 100% 變成新版 95.8%、舊版 87.5% | `test(skills): add scenario evals for trunk-based-development` |
