# 02 Conventional Commits

> 來源：conventionalcommits.org 的 1.0.0 規格頁、About 頁，以及 1.0.0 之前的五個 beta 版規格頁，2026-11-27 讀，見文末的資料來源和收錄對照。方括號標的是原文的段落：[摘要]、[範例]、[規格 N]（1.0.0 規格的第 N 條）、[用途]、[FAQ]、[About]、[beta]、[beta.N]。
> 授權：原文以 CC BY 3.0 授權。本篇用自己的話改寫。commit 範例不是原文的：有的取自本 repo，其他是本篇寫的示意；原文的範例只描述它在說什麼。

## 本篇重點

**Conventional Commits 是加在 commit 訊息上的一套輕量約定。照固定的結構寫，歷史就清楚明確，工具也讀得懂；它和 SemVer 搭配，在訊息裡說出這次是加了功能、修了 bug，還是有破壞性變更。** [摘要]

1. **規格**：一則訊息分成標頭、內文、頁尾三部分，只有標頭必填。型別說明改動的性質：fix 對應 SemVer 的 PATCH，feat 對應 MINOR；任何型別只要帶了破壞性變更，就對應 MAJOR。原文用七則範例示範這些寫法。
2. **採用**：結構化的歷史讓工具能自動產出 CHANGELOG、決定版號、觸發發布，也讓人看懂改了什麼。About 頁列了 40 個工具和 23 個採用的專案；FAQ 回答怎麼寫、寫錯或撤回時怎麼辦、團隊怎麼開始用。
3. **來歷**：規格以 Angular 的 commit 準則為基礎，和幾個 commit 工具的作者一起起草。從 1.0.0-beta 到 1.0.0 改了五次，破壞性變更的標法和頁尾的格式改得最多。

```mermaid
mindmap
  root((Conventional Commits))
    規格
      訊息的三個部分
      型別與版本
      破壞性變更
      七個範例
    採用
      拿來做什麼
      工具
      誰在用
      常見問題
    來歷
      由來
      版本沿革
```

## 關鍵字

本篇常出現的詞，照閱讀順序排；「見」是講到它的那一部分。

| 關鍵字 | 原文 | 意思 | 見 |
|---|---|---|---|
| 慣例式提交 | Conventional Commits | 加在 commit 訊息上的輕量約定，讓人和工具都讀得懂歷史 | 規格 |
| 標頭 | header | 訊息的第一行，唯一必填：型別、可選的範圍和 !、冒號加空格、描述 | 規格 |
| 型別 | type | 說明改動性質的名詞，例如 feat、fix | 規格 |
| 範圍 | scope | 寫在型別後面的括號裡，說明改到程式的哪一區 | 規格 |
| 描述 | description | 冒號加空格之後，簡短總結這次的改動 | 規格 |
| 內文 | body | 標頭空一行之後的自由文字，補充背景 | 規格 |
| 頁尾 | footer | 內文之後空一行，token 加分隔符號再加值，例如 Refs: #123 | 規格 |
| feat | feat | 加了新功能，對應 SemVer 的 MINOR | 規格 |
| fix | fix | 修了 bug，對應 SemVer 的 PATCH | 規格 |
| 破壞性變更 | BREAKING CHANGE | 現有的使用者必須跟著改；標頭加 ! 或頁尾寫 BREAKING CHANGE:，對應 MAJOR | 規格 |
| 語意化版號 | SemVer | MAJOR.MINOR.PATCH 的版號規則，Conventional Commits 和它搭配 | 規格 |
| 變更紀錄 | CHANGELOG | 每一版改了什麼；工具可以從結構化的歷史自動產出 | 採用 |
| commitlint | commitlint | 檢查訊息合不合格式的 linter，About 頁列的工具之一 | 採用 |
| 撤回 | revert | 規格刻意不定義；FAQ 建議用 revert 型別，頁尾用 Refs 列出被撤回的 commit | 採用 |
| Angular 準則 | Angular commit guidelines | 規格的基礎；規格和幾個 commit 工具的作者一起起草 | 來歷 |

## 一、規格

### 訊息的三個部分

**標頭必填，內文和頁尾選填，三部分之間各空一行。** [摘要][規格 1–10]

```mermaid
flowchart TB
  H["標頭（必填）<br/>type(scope)!: description"] -->|"空一行"| B["內文（選填）<br/>自由格式，可分多段"]
  B -->|"空一行"| F["頁尾（選填，可多則）<br/>token、分隔符號、值"]
```

| 部分 | 元素 | 規則 |
|---|---|---|
| 標頭 | type | 必須以型別開頭，型別是名詞，例如 feat、fix [規格 1] |
| | scope | 可以加在型別後面，是描述程式碼哪一區的名詞，用括號包住，例如 `fix(parser):`。用來補充背景 [摘要][規格 4] |
| | `!` | 可以加，表示破壞性變更，緊接在冒號前 [規格 1][規格 13] |
| | `: ` | 冒號加空格，必須有 [規格 1] |
| | description | 緊接在冒號和空格之後，簡短總結這次的改動。原文的例子是修正字串裡有多個空格時陣列解析的問題 [規格 5] |
| 內文 | | 可以加，必須在 description 之後空一行開始，補充這次改動的背景；格式自由，可以有任意多段 [規格 6–7] |
| 頁尾 | token | 可以有一則或多則，在內文之後空一行。token 裡的空白要換成 `-`，例如 `Acked-by`，這樣才分得出頁尾和多段的內文；`BREAKING CHANGE` 例外 [規格 8–9] |
| | 分隔符號 | `: ` 或 ` #`，仿照 git trailer 的格式 [規格 8] |
| | 值 | 可以有空白和換行，讀到下一組合法的 token 加分隔符號就結束 [規格 10] |

本 repo 的一則 commit，三部分都有，頁尾的 token 是 `Co-Authored-By`：

```text
feat(site): colour diamond halves and mark timeline dates

The Double Diamond is drawn as polygons split into diverging and
converging halves, which the shell styled only as rectangles, and
its history is a timeline with dates beside the axis.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```

- **規則的強度**：MUST、MUST NOT、REQUIRED、SHALL、SHALL NOT、SHOULD、SHOULD NOT、RECOMMENDED、MAY、OPTIONAL 這些詞照 RFC 2119 的定義讀 [規格]。上表的「必須」是 MUST，「可以」是 MAY。
- **大小寫**：實作工具不能把任何部分當成區分大小寫，只有 `BREAKING CHANGE` 必須大寫 [規格 15]。型別要大寫或小寫都可以，但要一致 [FAQ]。
- **寫給誰看**：摘要說，這些結構元素是要把意圖傳達給函式庫的使用者 [摘要]。

### 型別與版本

**fix 和 feat 是規格定義的兩個型別，分別對應 SemVer 的 PATCH 和 MINOR。其他型別可以用，但不影響版本；任何型別帶了破壞性變更，都對應 MAJOR。** [摘要][規格 2–3、14][FAQ]

```mermaid
flowchart TD
  C["一則 commit"] --> Q{"有破壞性變更？"}
  Q -->|"有，不論型別"| MA["MAJOR"]
  Q -->|"沒有"| T{"型別"}
  T -->|"feat 新功能"| MI["MINOR"]
  T -->|"fix 修 bug"| PA["PATCH"]
  T -->|"其他型別"| NO["不影響版本"]
```

| 型別 | 什麼時候用 | SemVer |
|---|---|---|
| feat | 替應用程式或函式庫加了新功能，必須用 feat [規格 2] | MINOR |
| fix | 修了應用程式的 bug，必須用 fix [規格 3] | PATCH |
| 其他 | 可以用，例如 `docs:` [規格 14]。規格不強制有哪些；@commitlint/config-conventional（以 Angular 慣例為基礎）建議 build、chore、ci、docs、style、refactor、perf、test 等 [摘要] | 沒有影響，除非帶了破壞性變更 [摘要] |

- **其他型別的意思**：原文只列出這些名字，沒有說明各自用在哪裡。
- **FAQ 的說法**：fix 應該轉成 PATCH 版，feat 轉成 MINOR 版，帶 `BREAKING CHANGE` 的不論型別都轉成 MAJOR 版 [FAQ]。

### 破壞性變更

**破壞性變更有兩種標法：標頭的冒號前加 `!`，或在頁尾寫 `BREAKING CHANGE:`。兩種可以並用，任何型別都能帶。** [摘要][規格 11–13、16]

```mermaid
flowchart LR
  A["任何型別的 commit"] --> X["標頭：冒號前加 !"]
  A --> Y["頁尾：BREAKING CHANGE: 說明"]
  X --> M["MAJOR"]
  Y --> M
```

- **一定要標**：破壞性變更必須標在標頭，或寫成頁尾的一則 [規格 11]。
- **頁尾**：大寫的 `BREAKING CHANGE`，接冒號、空格和說明。原文的例子是環境變數現在優先於設定檔 [規格 12]；當作 token 時，`BREAKING-CHANGE` 和它同義 [規格 16]。
- **標頭的 `!`**：緊接在冒號前。用了 `!`，頁尾可以不寫 `BREAKING CHANGE:`，這時 description 要說明破壞了什麼 [規格 13]。
- **範例**：原文有四則示範這些標法，見[七個範例](#七個範例)。

示意（不是本 repo 的 commit）：

```text
feat(site)!: rename the note ids

BREAKING CHANGE: links to the old note ids no longer open a note.
```

### 七個範例

**原文用七則 commit 示範規格：四則示範破壞性變更的標法，三則示範 scope、內文和頁尾的有無。** [範例]

```mermaid
flowchart TB
  E["七個範例"] --> BR["標破壞性變更"]
  E --> OT["其他寫法"]
  BR --> B1["① 只寫頁尾"]
  BR --> B2["② 只加 !"]
  BR --> B3["③ scope 後加 !"]
  BR --> B4["④ ! 和頁尾並用"]
  OT --> O1["⑤ 沒有內文"]
  OT --> O2["⑥ 有 scope"]
  OT --> O3["⑦ 多段內文、多則頁尾"]
```

| # | 示範什麼 | 原文的例子在說 |
|---|---|---|
| ① | description 加上頁尾的 `BREAKING CHANGE` | feat：讓設定物件可以繼承其他設定；頁尾說明設定檔的 `extends` 鍵現在用來繼承其他設定檔 |
| ② | 只用 `!` 標出破壞性變更 | `feat!:`：商品出貨時寄信給客戶 |
| ③ | scope 之後加 `!` | 同 ②，加了 scope `api` |
| ④ | `!` 和頁尾並用 | `feat!:`：不再支援 Node 6；頁尾說明改用了 Node 6 沒有的 JavaScript 功能 |
| ⑤ | 只有標頭，沒有內文 | `docs:`：修正 CHANGELOG 的拼字 |
| ⑥ | 有 scope | `feat(lang):`：加入波蘭語 |
| ⑦ | 多段內文和多則頁尾 | `fix:`：避免請求互相競爭。內文第一段說明加了請求 id、只接受最新請求的回應；第二段說移除了原本用來緩解的 timeout。頁尾有 `Reviewed-by` 和 `Refs` 兩則 |

本篇的示意，依序對應 ① 到 ⑦（⑥ 取自本 repo，其他不是本 repo 的 commit）：

```text
① feat: let a note link to a note on another page

   BREAKING CHANGE: note links now start with the page id.

② feat!: drop the print stylesheet

③ feat(site)!: drop the print stylesheet

④ feat!: require a template for every note

   BREAKING CHANGE: a node without a matching template no longer renders.

⑤ docs: fix a typo in the README

⑥ docs(notes): add the Trunk-Based Development page

⑦ fix(site): keep the open note after a resize

   Resizing the window re-ran the layout and closed the open note.
   Remember the selected note and reopen it after the layout.

   Remove the delay that used to hide the problem; it is no longer needed.

   Reviewed-by: Z
   Refs: #12
```

- **② 和 ③ 沒有頁尾**：只用 `!` 時，description 本身就要說明破壞了什麼 [規格 13]。

## 二、採用

### 拿來做什麼

**結構化的 commit 歷史，一邊給工具讀，一邊給人讀。** [摘要][用途]

```mermaid
flowchart LR
  H["結構化的 commit 歷史"] --> T["給工具"]
  H --> P["給人"]
  T --> T1["自動產出 CHANGELOG"]
  T --> T2["依型別決定版號"]
  T --> T3["觸發建置與發布"]
  P --> P1["讓別人知道改了什麼"]
  P --> P2["讓別人更容易參與"]
```

- **給工具**：規則簡單，目的就是讓工具好寫 [摘要]。版號依這次合進來的 commit 型別決定 [用途]。
- **給人**：讓隊友、大眾和其他利害關係人知道改動的性質；歷史有結構，別人更容易看懂、參與專案 [用途]。
- **分成兩組**是本篇的整理，原文是五點並列。

### 工具

**About 頁列了 40 個支援這份規格的工具：有的幫人寫訊息、有的檢查訊息、有的解析訊息，最多的是依 commit 決定版號和發布、產出 CHANGELOG。** [About]

```mermaid
flowchart LR
  W["寫訊息<br/>8 個"] --> C["照規範的 commit"]
  L["檢查訊息<br/>8 個"] --> C
  C --> P["解析<br/>4 個"]
  C --> V["決定版號、發布<br/>14 個"]
  C --> G["產出 CHANGELOG<br/>7 個"]
```

分類是本篇的整理，原文是一份清單；EasyBuild 是一組工具，拆成兩個分別歸類，所以合計 41 個。

| 類別 | 工具 | 做什麼 |
|---|---|---|
| 寫訊息 | commitizen/cz-cli | Node.js 工具，產生符合規格的訊息 |
| | commitizen-tools/commitizen | Python 工具：訂 commit 規則，也自動升版號、產出 changelog |
| | php-commitizen | PHP 工具；可當 composer 依賴，也可全域裝給非 PHP 專案用 |
| | cz-git | 可自訂的 CLI，產生訊息 |
| | Turbogit | CLI，幫人照規範的流程做 |
| | Conventional Commit（JetBrains 外掛） | 在所有 JetBrains IDE 的 commit 對話框裡補全、套範本、檢查 |
| | Git Commit Template | 讓 JetBrains 的編輯器（IntelliJ IDEA、PyCharm、PhpStorm 等）支援規格 |
| | VSCode Conventional Commits | 讓 VS Code 支援規格 |
| 檢查訊息 | commitlint | linter，檢查訊息是否符合格式 |
| | gitlint | Python 寫的訊息 linter，可設定成強制這份規格 |
| | conform | 對 git repo 強制政策，包括這份規格 |
| | commitsar | Go 工具，檢查分支上的 commit 是否合規；附 Docker image 給 CI 用 |
| | Conventional Commits Linter | 不限工具和語言的 git commit linter |
| | sh-conventional-commits | 在本機驗證訊息的 hook，另附一支用 commit 算語意化版號的 shell script |
| | EasyBuild.CommitLinter | .NET CLI，檢查訊息 |
| | ramsey/conventional-commits | PHP 函式庫，建立和驗證訊息 |
| 解析 | go-conventionalcommits | Go 的解析器 |
| | go-conventional-commit | Go 函式庫，解析訊息 |
| | detect-next-version | 解析訊息、判斷下一版，取得更多中繼資料 |
| | git-commits-since | 取出某段時間以來、或預設從最新的 SemVer tag 以來的所有 commit，支援外掛 |
| 決定版號、發布 | semantic-release | 自動化整個套件發布流程：決定下一版號、產出 release notes、發布套件 |
| | python-semantic-release | semantic-release 的 Python 版，給 Python 專案自動語意化版號 |
| | standard-version | 自動升版號、管理 CHANGELOG，搭配 GitHub 的 squash 按鈕和建議的流程 |
| | fastlane-plugin | 照規格管理版本、自動產出 changelog |
| | recommended-bump | 依訊息算出建議的版號升級 |
| | git-mkver | 依訊息自動替 git repo 套用語意化版號 |
| | git-semver | CLI，依最新的訊息算出下一個語意化版號，把 changelog 印到 stdout |
| | Conventional Commits Next Version | 不限工具和語言，依上一版以來的訊息算下一版號；支援 monorepo |
| | Versio | 支援 monorepo，依訊息和專案間的依賴更新版號，也能產生 tag 和 changelog |
| | Uplift | 用訊息做語意化版號，為 CI 設計 |
| | Pyhist | Python 工具，從 git 歷史自動更新套件版號並產出 changelog |
| | sv4git | CLI：驗證訊息、升版號、建立 tag、產出 changelog |
| | Cocogitto | 一組給這份規格和 SemVer 用的 CLI |
| | Monopub | 給 monorepo 的發布工具：版號和 changelog |
| 產出 CHANGELOG | go-conventional-commits | 把訊息解析成 changelog |
| | chglog | 從 git 歷史解析訊息，轉成可套範本的 changelog |
| | php-conventional-changelog | 從 commit 歷史和中繼資料產出 changelog，並用 SemVer 自動化版號；用法同 php-commitizen |
| | change | 產生和更新 changelog |
| | git-cliff | Rust 寫的 changelog 產生器，可高度自訂 |
| | Git Changelog Lib | Java 函式庫，用 Handlebars helper 產出 changelog；用在 Gradle、Maven、Jenkins 的外掛，也有命令列、Docker 和 GitHub Action 版 |
| | EasyBuild.ChangelogGen | .NET CLI，依 git 歷史產出 changelog |

### 誰在用

**About 頁列了 23 個採用這份規格的專案，從 Electron、Jenkins X、freeCodeCamp 到個人履歷範本都有。想列進去，就送 PR。** [About]

```mermaid
flowchart LR
  U["採用的專案<br/>23 個"] --> D["開發工具與函式庫<br/>16 個"]
  U --> A["應用與網站<br/>5 個"]
  U --> T["範本<br/>2 個"]
```

| 類別 | 專案 | 是什麼 |
|---|---|---|
| 開發工具與函式庫 | electron | 用 JavaScript、HTML、CSS 做跨平台桌面應用程式 |
| | Jenkins X | pipeline 自動化、內建 GitOps 和預覽環境 |
| | Uno Platform | 用 C# 和 XAML 做行動、桌面和 WebAssembly 應用程式 |
| | Tina CMS | 替網站加上前端內容管理的開源工具組 |
| | NFPM | Go 寫的 deb、rpm、apk 打包工具 |
| | yargs | 命令列參數解析器，主題是海盜 |
| | istanbuljs | 替 JavaScript 測試加上覆蓋率的工具和函式庫 |
| | massive.js | Node 和 PostgreSQL 的資料存取函式庫 |
| | scroll-utility | 捲動工具：把元素捲到中間、平滑動畫 |
| | Blaze UI | 不依賴框架的開源 UI 工具組 |
| | mhy | 零設定、多用途的工具箱和開發環境 |
| | @tandil/diffparse | 解析 unified diff 格式 |
| | @tandil/diffsplit | 把 .diff、.patch 依檔案拆開 |
| | @thi.ng/umbrella | 約 185 個 TypeScript 專案的 monorepo |
| | Changeloguru | Go 寫的工具，依訊息自動產出 changelog |
| | GearLock | 給 Android-x86 的自訂 recovery 替代品 |
| 應用與網站 | freeCodeCamp | 非營利社群，靠做專案學寫程式 |
| | Monica | 開源的個人人際關係管理系統 |
| | Nintex Forms | 建立動態的線上表單 |
| | Belajarpython | 開源的印尼文 Python 教學網站 |
| | uPortal-home、uPortal-application-framework | 選用的補充介面，加強 Apereo uPortal 的使用者介面 |
| 範本 | yii2-basic-firestarter | 加強版的 Yii2 應用程式範本 |
| | dcyou/resume | 快速做線上履歷的範本 |

- **徽章**：清單最後附了一個「Conventional Commits 1.0.0」的徽章，連回規格網站 [About]。
- **分類**是本篇的整理；uPortal 兩個專案原文寫在同一項，算一個。

### 常見問題

**FAQ 的問題可以分成三類：寫法與擴充、寫錯或撤回時怎麼辦、團隊怎麼開始用。** [FAQ]（分類是本篇的整理；和 SemVer 的關係見[型別與版本](#型別與版本)。）

| 類別 | 問題 | 原文的回答 |
|---|---|---|
| 寫法與擴充 | 一則 commit 符合好幾種型別 | 盡量拆成好幾個 commit。這份規範的好處之一，就是促使 commit 和 PR 更有條理 |
| | 會不會限制大家只做那幾種 | 它鼓勵多做某些型別，例如修正。除此之外很有彈性，團隊可以自訂型別，日後再改 |
| | 型別要大寫還是小寫 | 都可以，但要一致 |
| | 擴充這份規格要怎麼編版號，例如 `@jameswomack/conventional-commit-spec` | 用 SemVer 發布自己的擴充，原文也鼓勵大家擴充 |
| 寫錯或撤回 | 用了規格內、但不對的型別，例如該用 feat 卻用 fix | 合併或發布前，用 `git rebase -i` 修改歷史；發布後怎麼清理，看用的工具和流程 |
| | 用了規格外的型別，例如把 feat 打成 feet | 最壞也不是世界末日，只是依規格運作的工具會漏掉這則 |
| | revert 怎麼處理 | 撤回很複雜：是撤回好幾個 commit 嗎？撤回一個功能，下一版該改發 patch 嗎？規格刻意不定義，留給工具作者用型別和頁尾自己設計。一個建議是用 `revert` 型別，頁尾用 `Refs:` 列出被撤回的 commit SHA |
| 團隊怎麼開始 | 還在初期開發 | 當作已經發布：總有人在用，就算只是其他開發者，他們也想知道修了什麼、哪裡會壞 |
| | 會不會拖慢開發 | 它阻止的是沒有條理的快；長期來看，跨專案、跨貢獻者也能快 |
| | 每個貢獻者都要照做嗎 | 不用。用 squash 合併的話，主要維護者在合併時整理訊息就好，一般貢獻者不必多做事。常見做法是 PR 自動 squash，再讓維護者填合併的訊息 |

## 三、來歷

### 由來

**這份規格以 Angular 的 commit 準則為基礎，初稿是和五個 commit 工具的貢獻者一起寫的。最早的版本還寫了動機：bug 多半出在應用程式之間的邊界，可讀的 commit 歷史和 CHANGELOG 能幫忙追查。** [About][beta]

```mermaid
flowchart LR
  NG["Angular 的<br/>commit 準則"] -->|"受啟發，大量沿用"| CC["Conventional Commits<br/>初稿"]
  T["五個工具的貢獻者"] -->|"一起起草"| CC
  M["動機：跨專案<br/>追查 bug"] --> CC
```

- **Angular**：規格受 Angular Commit Guidelines 啟發，大量以它為基礎 [About]。
- **一起起草的工具**：conventional-changelog（從 git 歷史解析訊息的一組工具）、parse-commit-message（解析、轉回字串、驗證訊息）、bumped（發布工具，方便在發布新版前後執行動作）、unleash（Netflix 的工具，自動化發布和上架流程）、lerna（管理 monorepo，從 Babel 專案長出來） [About]。
- **最早的動機**：1.0.0-beta 的 Introduction 說 [beta]：
  - 作者的經驗是，bug 最常出在應用程式之間的邊界。
  - 單元測試能測維護者知道的互動，卻抓不到社群各種意想不到的用法。
  - 升級某個依賴的 patch 版，應用程式就開始不斷回 500 錯誤；這時要追查，可讀的 commit 歷史很重要，最好還有維護良好的 CHANGELOG（原文連到 Keep a Changelog 0.3.0）。
  - 所以提議在 commit 訊息上加一層標準化的輕量約定，和 SemVer 搭配，讓開發者在訊息裡寫出功能、修正和破壞性變更。
  - 有了共同語言，跨專案邊界除錯更容易。
- **最早的對象**：1.0.0-beta 的摘要是寫給開源維護者的：把 feature branch squash 到 `master` 時，順便寫標準化的訊息 [beta]。

### 版本沿革

**1.0.0 之前有五個 beta 版。破壞性變更從只能在 fix、feat 上，擴大到任何型別，標法也多了 `!`；頁尾從一段放中繼資訊的文字，變成仿照 git trailer 的多則 token。** [beta–beta.4][摘要][規格]

```mermaid
flowchart LR
  B0["1.0.0-beta"] --> B1["beta.1"] --> B2["beta.2"] --> B3["beta.3"] --> B4["beta.4"] --> V1["1.0.0"]
```

| 版本 | 和前一版比，改了什麼 |
|---|---|
| 1.0.0-beta | 第一版。摘要寫給開源維護者，附一段 Introduction 說明動機（見[由來](#由來)）。`BREAKING CHANGE:` 寫在內文或頁尾的開頭，只能出現在 fix 或 feat；其他型別引 Angular 慣例的 docs、style、refactor、perf、test、chore；description 描述的是 PR；頁尾放 PR 的其他資訊，例如修了哪些 issue [beta] |
| beta.1 | 破壞性變更可以出現在任何型別，例如 fix、feat、chore [beta.1] |
| beta.2 | 加上 Examples，共四則：內文帶破壞性變更、沒有內文、有 scope、用 issue 編號的 fix。其他型別改引 @commitlint/config-conventional。description 改成描述程式碼的改動，內文要補充背景。頁尾放 issue 參照，例如 `Fixes #13`，而且只能放 `BREAKING CHANGE`、外部連結、issue 參照和其他中繼資訊；沒有內文時，頁尾直接接在 description 後面 [beta.2] |
| beta.3 | 摘要改成現在的寫法：輕量約定、讓工具好寫、和 SemVer 搭配。拿掉 Introduction。建議加一個 `improvement` 型別，給改善既有實作、但不是新功能也不是修 bug 的 commit。頁尾的規則拿掉「沒有內文時接在 description 後面」這句。FAQ 加上大小寫一題 [beta.3] |
| beta.4 | 加上 `!`：可以加在冒號前強調破壞性變更，但內文或頁尾仍必須寫 `BREAKING CHANGE:` 和說明，範例也加了一則。scope 必須是名詞。工具不能區分大小寫，只有 `BREAKING CHANGE` 要大寫。頁尾可以多行，一行一則中繼資訊，例如相關的 PR、審查者、破壞性變更；`BREAKING CHANGE` 可以寫在內文開頭，或頁尾某一行的開頭 [beta.4] |
| 1.0.0 | 頁尾改成 git trailer 格式的多則 token：空白換成 `-`、分隔符號 `: ` 或 ` #`、值可以跨行。只用 `!` 時可以不寫 `BREAKING CHANGE`，`BREAKING-CHANGE` 和它同義；破壞性變更只能標在標頭或頁尾，不再寫在內文開頭。內文明訂可以多段。拿掉 `improvement` 的建議。範例改成七則。FAQ 加上 revert 一題 [摘要][規格][範例][FAQ] |

- **從頭到尾沒變的**：feat 對應 MINOR、fix 對應 PATCH、破壞性變更對應 MAJOR；`BREAKING CHANGE` 後面必須有說明；FAQ 的大部分題目 [beta–1.0.0]。
- **比較的方法**：本篇逐段比對相鄰兩版的原文整理出來，原站沒有版本說明。

## 資料來源

| 代號 | 來源 | 讀取日 |
|---|---|---|
| S1 | conventionalcommits.org — [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) | 2026-11-27 |
| S2 | conventionalcommits.org — [About](https://www.conventionalcommits.org/en/about/) | 2026-11-27 |
| S3 | conventionalcommits.org — [1.0.0-beta](https://www.conventionalcommits.org/en/v1.0.0-beta/)、[beta.1](https://www.conventionalcommits.org/en/v1.0.0-beta.1/)、[beta.2](https://www.conventionalcommits.org/en/v1.0.0-beta.2/)、[beta.3](https://www.conventionalcommits.org/en/v1.0.0-beta.3/)、[beta.4](https://www.conventionalcommits.org/en/v1.0.0-beta.4/) | 2026-11-27 |

原站頁尾註明以 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) 授權。比對用的是網站原始碼 [conventional-commits/conventionalcommits.org](https://github.com/conventional-commits/conventionalcommits.org) 的 commit 7d293dc。

## 收錄對照

原站導覽列的每一頁、每一節，對應到本篇哪裡。

| 原站 | 段落 | 本篇 | 狀態 |
|---|---|---|---|
| 1.0.0 | Summary | 本篇重點、訊息的三個部分、型別與版本、破壞性變更 | 已收 |
| | Examples（七則） | 七個範例 | 已收 |
| | Specification（16 條） | 訊息的三個部分、型別與版本、破壞性變更 | 已收 |
| | Why Use Conventional Commits | 拿來做什麼 | 已收 |
| | FAQ（10 題） | 常見問題；和 SemVer 的關係在型別與版本 | 已收 |
| About | 開頭：Angular、起草的工具 | 由來 | 已收 |
| | Tooling for Conventional Commits | 工具 | 已收 |
| | Projects Using Conventional Commits | 誰在用 | 已收 |
| 1.0.0-beta 到 beta.4 | 全文 | 由來、版本沿革 | 已收：只收和下一版不同的地方 |
| 其他語言的 1.0.0 | 全文 | — | 略過：是英文版的翻譯 |
| 1.0.0-next | 全文 | — | 略過：原始碼標為草稿，網站沒有發布 |
