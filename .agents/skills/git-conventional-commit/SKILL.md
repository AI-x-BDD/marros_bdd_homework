---
name: git-conventional-commit
description: 照 Conventional Commits 1.0.0 規格寫 git commit 訊息：選型別與 scope、標破壞性變更、決定要不要拆成好幾個 commit，以及寫錯或要 revert 時怎麼辦。每次要 git commit、寫或修改 commit 訊息、squash、amend、revert 之前都先用；檢查別人寫的 commit 訊息合不合規格時也用。型別決定 CHANGELOG 和版號，所以就算只是一行小改動也要用。
---

# Conventional Commits

> 狀態：**已驗證**（學員，2026-12-01）。在本 repo 實際用過：stock-watch、skills、notes 的 commit 都照這份規格寫，用過 `feat`、`fix`、`docs`、`test`、`refactor`、`build`、`chore`，body 寫原因、最後一段是 `Co-Authored-By` trailer。還沒遇過的：破壞性變更、revert。寫成時另用 skill-creator 在臨時的 repo 跑過測試案例。

## 這個 skill 做什麼

Conventional Commits 是加在 commit 訊息上的一套輕量約定：照固定的結構寫，工具就能從歷史自動產出 CHANGELOG、決定下一個版號。它和 SemVer 搭配，訊息要說出這次是加了功能、修了 bug，還是有破壞性變更。

所以**型別選錯，CHANGELOG 和版號就跟著錯**。這個 skill 在每次 commit 前，帶 agent 走一遍：要不要拆、選哪個型別、要不要標破壞性變更，然後照規格寫出訊息。

規格裡的「必須」「可以」照 RFC 2119 讀，分別是 MUST 和 MAY。下面寫「必須」的都是規格的硬性規定；沒寫「必須」的是這個 skill 的做法。

## 一載入就先做的事

這個 skill 常在 session 一開始就載入，到真正 commit 時已經隔了很久，所以：

- 還沒有要提交的改動時，什麼都不提交；只做第 1 步、看一眼 `git log --oneline -20`，用一句話說出之後的寫法，例如「小寫型別、scope 用 `api`、description 用英文」。
- 之後每次要 `git commit`，包括別的流程走到提交的那一步，都從第 2 步往下走。
- 這份 skill 已經不在眼前時（例如對話被壓縮過），提交前重讀這個資料夾裡的 `SKILL.md`。

## 訊息的結構

```
<type>[(<scope>)][!]: <description>

[body]

[footer(s)]
```

| 部分 | 規則 |
|---|---|
| type | 必須有，放在最前面，是一個名詞，例如 `feat`、`fix` |
| scope | 可以加，寫在型別後面、用圓括號包住，是描述程式碼哪一區的名詞，例如 `fix(parser):` |
| `!` | 有破壞性變更時可以加，必須緊接在冒號前，例如 `feat!:`、`feat(api)!:` |
| `: ` | 冒號加一個空格，必須有 |
| description | 必須緊接在冒號和空格之後，簡短總結這次的改動 |
| body | 可以加；必須在 description 之後空一行才開始。補充改動的背景，格式自由，可以分好幾段 |
| footer | 可以有一則或多則，在 body 之後空一行。每則是 token 加分隔符號再加值：`Refs: #12`、`Fixes #13`。分隔符號是 `: ` 或 ` #` |

- **footer 的 token**：裡面的空白必須換成 `-`，例如 `Reviewed-by`、`Acked-by`，這樣才分得出 footer 和 body 的段落。只有 `BREAKING CHANGE` 例外，可以有空白；`BREAKING-CHANGE` 和它同義。
- **footer 的值**：可以有空白和換行，讀到下一組「token 加分隔符號」才結束。
- **多則 footer**：一則接一則往下寫，例如 `Reviewed-by: Z` 的下一行接 `Refs: #123`。專案或工具要求的 trailer，例如 `Co-Authored-By`、`Signed-off-by`，也是 footer 的一則。
- **footer 和 git trailer 寫在一起時**：git 只把訊息的最後一段當 trailer 讀，而且要每一行都是它認得的樣子；只要夾了一行它不認得的，`Co-Authored-By` 這類 trailer 就跟著讀不到。所以最後一段的每一則 footer 都寫成兩邊都認得的樣子，這些寫法規格都允許：
  - 破壞性變更寫 `BREAKING-CHANGE:`，不寫有空白的 `BREAKING CHANGE:`；
  - 分隔符號用 `: `，寫 `Fixes: #13`，不寫 `Fixes #13`；
  - 值寫成一行，較長的說明放進 body。
- **大小寫**：工具不能把任何部分當成區分大小寫，只有 `BREAKING CHANGE` 必須大寫。型別用大寫或小寫都可以，但要一致：照專案歷史的寫法。

## 步驟

### 1. 先對照專案的規定

動手前，先找專案對 commit 訊息的規定：`CLAUDE.md`、`AGENTS.md`、`CONTRIBUTING.md`，或 commitlint 之類的設定檔。拿它和這個 skill 的標頭語法 `<type>[(<scope>)][!]: <description>` 對照：

| 專案的規定 | 怎麼做 |
|---|---|
| 沒有規定，或和規格一致 | 照這個 skill 做 |
| 比規格更嚴、但不衝突，例如限制 description 的長度 | 兩邊都照做 |
| 和規格衝突，但寫明了要照哪一邊，例如「這個 repo 是全域規則的例外」 | 照寫明的那一邊 |
| 和規格衝突，又沒寫明要照哪一邊，例如規定標頭寫成 `[type] subject`，或型別一律用 emoji | **不要提交，也不要自己挑一邊。**停在這裡，告訴需求方兩邊各要求什麼，問要照哪一個 |

最後一種一定要先問：需求方裝了這個 skill，專案又寫了另一套格式，兩個都是需求方給的指示，agent 分不出哪個才是需求方現在要的。挑錯一邊，事後要改寫歷史才修得回來。

### 2. 看這次要提交什麼

先看 `git diff --staged`；還沒暫存的話，看 `git status` 和 `git diff`。也看 `git log --oneline -20`，記下專案慣用的型別、scope，以及型別的大小寫：歷史寫 `Fix:`，這次也寫 `Fix:`。

### 3. 決定要不要拆

一則 commit 符合好幾種型別時，盡量拆成好幾個 commit，例如同一次改動裡有一個新功能，又順手修了一個不相關的 bug。拆開後，每則 commit 都有自己正確的型別，CHANGELOG 和版號也才算得對。

- 以檔案為單位分開暫存：`git add <檔案>`，提交一則，再暫存下一組。暫存區已經混了好幾件事時，先用 `git restore --staged <檔案>` 把不屬於這則的檔案移出來。
- 同一個檔案裡兩件事混在一起、拆不開時，照主要的那件選型別，在 body 說明另一件。
- 反過來，必須一起改才不會壞的，例如 API 和呼叫它的程式，放在同一則；拆開的話，單獨一則 commit 的程式會壞掉。
- agent 不能操作互動式的指令，例如 `git add -p`、`git rebase -i`；需要這些時，改用非互動的做法，或告訴需求方。

### 4. 選型別

| 改動 | 型別 | 對應的版號 |
|---|---|---|
| 加了新功能 | 必須用 `feat` | MINOR |
| 修了 bug | 必須用 `fix` | PATCH |
| 其他，例如文件、測試、建置設定 | 可以用其他型別 | 不影響版號 |
| 任何型別，只要帶了破壞性變更 | 照原本的型別，加上破壞性變更的標記 | MAJOR |

規格只定義 `feat` 和 `fix`，其他型別不強制、也沒定義各自的意思。

- 專案已經有慣用的型別（看 `git log`，或 commitlint 之類的設定檔），照用。
- 專案沒有慣例時，用 `@commitlint/config-conventional` 建議的那組名字：`build`、`chore`、`ci`、`docs`、`style`、`refactor`、`perf`、`test`，依字面意思選。
- 拿不準是 `feat` 還是其他型別時，問自己：用這個專案的人，會不會因為這次改動多了一件能做的事？會，就是 `feat`。
- 改了對外的行為，卻不是新功能、也不是修 bug，例如欄位改名、改單位：規格沒定義該用哪個型別。破壞性變更不論型別都對應 MAJOR，所以重點是第 5 步的標記，型別選專案慣例裡最接近的就好。

### 5. 判斷有沒有破壞性變更

破壞性變更是讓現有的使用者或呼叫端必須跟著改的變更。規格的範例有這幾種：

- 設定檔某個鍵的意思變了，例如 `extends` 改成用來繼承其他設定檔。
- 不再支援某個執行環境，例如不再支援 Node 6。
- 優先順序變了，例如環境變數現在優先於設定檔。

有破壞性變更時，必須標出來，兩種標法可以擇一或並用：

| 標法 | 寫法 | 什麼時候用 |
|---|---|---|
| 標頭加 `!` | `feat!: drop support for Node 6` | 一眼就要看得到；只用 `!` 時，description 必須說明破壞了什麼 |
| footer | `BREAKING CHANGE: <說明>`，必須大寫；最後一段還有 git trailer 時寫成 `BREAKING-CHANGE: <說明>` | 要告訴使用者該怎麼改 |

專案還在初期開發、還沒正式發布時，也照樣標：總有人在用，就算只是其他開發者，他們也想知道哪裡會壞。

### 6. 寫訊息、提交

- 型別的大小寫照第 2 步記下的歷史寫法。
- scope 可以不寫。專案歷史有用 scope，就沿用同一組名字，不要為了一則 commit 發明新的。
- description 寫這次改了什麼。規格沒規定長度和語氣，語言和寫法跟專案歷史一致。
- 需求方提到的 issue 編號、審查者等資訊，各寫成一則 footer，例如 `Refs: #42`、`Reviewed-by: Alice`。這些是 commit 的紀錄，只寫在回覆裡，歷史上就查不到。
- 訊息有 body 或 footer 時，用 `git commit -F`：從 heredoc 讀（`git commit -F - <<'EOF'`），或先寫進 repo 以外的暫存檔再 `-F <檔案>`。多段的訊息塞進好幾個 `-m`，或用 shell 續行拼起來，很容易被截斷或吃掉換行；暫存檔放在 repo 裡，下一次 `git add` 會把它一起提交。

### 7. 提交前後檢查

提交前：

- [ ] 第 1 步對照過專案的規定；衝突又沒寫明照哪一邊時，沒有提交，在問需求方
- [ ] 標頭是 `type`、可選的 `(scope)`、可選的 `!`，再接 `: ` 和 description，中間沒有多的空格
- [ ] 型別和 scope 的寫法，包括大小寫，和 `git log` 裡的一致
- [ ] 新功能用了 `feat`、修 bug 用了 `fix`
- [ ] 有破壞性變更就有 `!` 或 `BREAKING CHANGE:`；只有 `!` 時，description 說明了破壞了什麼
- [ ] body 和 footer 前面各空一行
- [ ] 需求方提到的 issue 編號、審查者，都寫成 footer 了
- [ ] footer 的 token 沒有空白（`BREAKING CHANGE` 除外），`BREAKING CHANGE` 是大寫
- [ ] 最後一段也有 git trailer 時，每一則 footer 都是 git 認得的樣子：`BREAKING-CHANGE:`、分隔符號 `: `、值只有一行
- [ ] 一則 commit 只做一種型別的事；做不到時，body 有說明

提交後，用 `git log -1 --format=%B` 看一次實際存進去的訊息：換行、空行、footer 都還在。有 trailer 時，再用 `git log -1 --format=%(trailers)` 確認 git 讀得到它們。兩個都對了，才算完成。

## 寫錯或撤回時

| 情況 | 怎麼辦 |
|---|---|
| 用了規格內、但不對的型別，例如該用 `feat` 卻用了 `fix` | 合併或發布前改寫歷史。最後一則用 `git commit --amend`；它會把暫存區的改動一起帶進去，先確認暫存區是空的。更早的，先告訴需求方再改。已經推上共用的分支、或已經發布的，不要自己改寫，照專案的工具和流程處理 |
| 用了規格外的型別，例如把 `feat` 打成 `feet` | 不是世界末日，只是依規格運作的工具會漏掉這則。還沒推的，一樣用 `git commit --amend` 改掉；已經推了，照上一列 |
| 要撤回之前的 commit | 規格刻意不定義 revert，留給工具自己設計。建議的做法是用 `revert` 型別，專案有用 scope 也可以加；footer 用 `Refs:` 列出被撤回的 commit SHA |

`git revert` 預設的訊息是 `Revert "..."`，不合規格。所以先用 `git revert --no-commit <SHA>`，再照第 6 步用 `git commit -F` 提交自己的訊息。撤回會不會影響版號，規格也刻意不定義；撤回的是已經發布、有人在用的功能時，照第 5 步判斷這次撤回是不是破壞性變更。

撤回的例子：

```
revert: let us never again speak of the noodle incident

Refs: 676104e, a215868
```

## 例子

只有標頭：

```
docs: correct spelling of CHANGELOG
```

有 scope 的新功能：

```
feat(lang): add Polish language
```

有 body 和多則 footer 的修正：

```
fix: prevent racing of requests

Introduce a request id and a reference to latest request. Dismiss
incoming responses other than from latest request.

Remove timeouts which were used to mitigate the racing issue but are
obsolete now.

Reviewed-by: Z
Refs: #123
```

只用 `!` 標破壞性變更，description 說明破壞了什麼；沒有 scope 和有 scope 各一則：

```
feat!: send an email to the customer when a product is shipped
```

```
feat(api)!: send an email to the customer when a product is shipped
```

`!` 和 footer 並用：

```
feat!: drop support for Node 6

BREAKING CHANGE: use JavaScript features not available in Node 6.
```

只用 footer 標破壞性變更：

```
feat: allow provided config object to extend other configs

BREAKING CHANGE: `extends` key in config file is now used for extending other config files
```

## 不在範圍內

| 不做 | 為什麼 |
|---|---|
| 設定 commitlint、semantic-release 這類工具 | 這個 skill 只管訊息怎麼寫；工具照專案自己的設定 |
| 開不開分支、什麼時候合併或推送 | 照專案的分支與推送規則 |
| 決定團隊要不要採用這份規格、要不要用 squash 合併 | 團隊的決定，不是寫一則 commit 時的事 |
| 擴充規格、自訂新的規則 | 規格以外的約定照專案自己的規定；和規格衝突時先問需求方 |

## 依據

改寫自 [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)，以 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) 授權。「例子」和「寫錯或撤回時」裡的 commit 訊息，都是規格原文的範例，照原文英文保留。

訊息的結構、型別與版號的對應、破壞性變更的標法、大小寫，以及拆 commit、用錯型別、revert、初期開發的處理，來自規格和它的 FAQ。一載入就先做的事、步驟的順序、和專案規定衝突時先問、怎麼判斷 `feat`、必須一起改的放同一則、需求方提到的 issue 和審查者寫成 footer、footer 和 git trailer 寫在一起時的寫法、多段訊息用 `git commit -F`、agent 不用互動式指令、用 `git revert --no-commit` 寫自己的訊息、已推的歷史不自己改寫，以及提交前後的檢查，是這個 skill 自己的做法。git 怎麼讀 trailer，照 `git interpret-trailers` 的實際行為。
