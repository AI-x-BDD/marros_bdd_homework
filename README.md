# marros_bdd_homework

## 關於這個 repo

我在這個 repo 整理了雙鑽石、Conventional Commits、主幹開發三個主題的 skills，用來解決 AI agent 開發時常見的三個問題：還沒弄清楚問題就動手寫、commit 訊息各寫各的、改動在分支上放太久才合回主幹。

## 結構說明

| 路徑 | 內容 |
|---|---|
| `.claude/skills/` | Claude Code 格式的 skills |
| `.agents/skills/` | Codex／.agents 格式的 skills |
| `VERSION` | template 版本 |
| `重點摘要/` | 三個主題的重點摘要：Markdown，圖用 Mermaid；每篇開頭有關鍵字表，結尾附資料來源 |
| `知識典藏/` | 同一份摘要做成的網頁，從本機直接開 `double-diamond.html` 等三頁，不從網路載入任何東西；`skill-picks.html` 說明哪些內容收進 skill |
| `docs/` | skill 收錄報告、skill-creator 評測紀錄、觀察紀錄 |
| `stock-watch/` | 用這三個 skill 開發的看盤網站，先做盤後；每個功能的 brief 和 scenario 在 `features/`，完整建置是 `make check` |
| `CLAUDE.md`、`AGENTS.md` | 給 AI agent 的 repo 規範 |

> `.claude/skills/`、`.agents/skills/`、`VERSION` 是《AI x BDD》課程平台抓取與展示 skills 的固定位置，請勿更名、搬移或刪除。

## 道館作業

本 repo 用於繳交道館「立刻組合三支很有幫助的 Skills - git/TBD/雙菱形流程」：

1. 我依《AI x BDD》課程平台道館頁列出的題目與完成條件，完成該館要求的 skills。
2. 我錄製了一支 3 分鐘內的 demo 影片，呈現 skill 的實際執行過程。
3. 我在《AI x BDD》課程平台的道館頁貼上本 repo 連結與影片連結，完成繳交。

## Skills 與設計想法

以下說明這個 repo 收錄的 skills，以及我設計時的考量。

### `double-diamond-principle`

- **用途**：用雙鑽石（發現、定義、發展、交付）當流程閘門，判斷 agent 在一個需求上該發散、收斂，還是回頭；確認過的問題定義和驗收的例子寫進 Gherkin feature 檔。
- **使用時機**：新需求進來、寫 scenario 或程式之前；做到一半發現問題和當初想的不一樣，或收到回饋時。
- **設計想法**：agent 最常犯的錯是太早收斂：把需求原文當成問題，或只想一個解法就動手。所以它不教設計方法，只在每個關口檢查；brief 寫在 feature 檔的描述段，換 session 也接得上；問題定義和方案這兩個收斂點，留給需求方拍板。
- **驗證狀態**：已驗證（2026-12-01）。在本 repo 的 stock-watch 寫了 9 個需求的 feature 檔，交付 8 個，也走過回頭；需求方逐一確認 brief 和方案的情況還沒遇過。

### `git-conventional-commit`

- **用途**：照 Conventional Commits 1.0.0 寫 commit 訊息：選型別和 scope、標破壞性變更、決定要不要拆成好幾個 commit，以及寫錯或要 revert 時怎麼辦。
- **使用時機**：每次 commit、amend、squash、revert 之前；檢查別人寫的 commit 訊息時。
- **設計想法**：型別決定 CHANGELOG 和版號，選錯就跟著錯，所以一行小改動也走一遍。專案的規定和規格衝突、又沒寫明照哪一邊時，停下來問，不自己挑；規格的 footer 和 `Co-Authored-By` 這類 git trailer 寫在一起時，用兩邊都認得的寫法。
- **驗證狀態**：已驗證（2026-12-01）。本 repo 在 template 之後的 commit 都照它寫，用過 7 種型別；破壞性變更和 revert 還沒遇過。

### `trunk-based-development`

- **用途**：照主幹開發把改動整合進主幹：開工前同步、切成小步，每一步都在本機跑完整建置才進主幹；一天做不完的藏在功能旗標或抽象後面，修已發布版本的 bug 先修主幹再 cherry-pick。
- **使用時機**：開分支、commit、合併、推送之前；改動一天做不完、要修發布分支的 bug，或好幾個 agent 同時在改時。
- **設計想法**：目的是縮短手上還沒進主幹的改動。agent 寫得再快也照樣切小步，因為限制改動大小的是一次能安全審查、整合多少。它常在 session 一開始載入、幾十步後才用到，所以一接到任務就把三個檢查點寫進計畫；合回主幹用 `git merge --ff-only`，主幹又前進了就失敗，不會合出一個沒建置過的結果；最後附一段整合紀錄，需求方不用重看整段 session。
- **驗證狀態**：已驗證（2026-12-01）。在本 repo 的 stock-watch，每個功能都在 `feature/` 短命分支上做，本機 `make check` 通過才快轉合回；功能旗標、抽象分支、發布分支、多個 agent 同時改還沒遇過，CI 也還沒架。

## 交流

這些 skills 歡迎直接取用，或依你的專案調整。如果有使用上的問題或改進建議，歡迎開 issue 與我討論。

---

## 官方宣告（以下區塊請保留）

本 repo 為[水球軟體學院](https://world.waterballsa.tw)《AI x BDD：規格驅動全自動化開發術》課程的學員產出，用於公告課程中道館作業的展示，並依[官方 Template](https://github.com/AI-x-BDD/aixbdd-skill-homework-template) 建立。

《AI x BDD：規格驅動全自動化開發術》課程四大特色：

1. **【軟工方法論＋結果導向】**
   只談 AI coding 不談軟工方法論，是不學無術！課程中強調結果導向的開發方法：只要訂好驗收標準，就可以 One-Shot 開發到位！
2. **【最完整的 SDD 概念與實作】**
   市面上最完整的 SDD 課程，一次教你 Skills、SDD、TDD、BDD 的知識與實踐，輕鬆實踐高效可靠全自動開發。
3. **【企業級實戰導入】**
   用企業級實踐導入高規格，不只學會工具，更知道如何舉一反三完全客製化企業專案需求。
4. **【課程教學方式與物超所值】**
   這是一堂理論、實務跟實戰三者兼具的 SDD 線上課程，用工作坊級別的學習體驗，不是只是教概念，而是直接帶著做！

[了解更多課程內容說明](https://waterballs.tw/Ghl6O)

## 開源專案：AI x BDD

水球老師把這套 AI x BDD 的方法論做成開源 pipeline skill：把產品迭代寫成 Gherkin，再一路帶到 RED → GREEN → REFACTOR。

覺得有幫助，歡迎給它一顆 Star：

[![Star Waterball-Software-Academy/aixbdd](https://img.shields.io/github/stars/Waterball-Software-Academy/aixbdd?style=social)](https://github.com/Waterball-Software-Academy/aixbdd)

## 相關問題洽詢管道

1. [水球軟體學院 LINE 官方帳號](https://lin.ee/STIsOLZ)
2. 客服信箱：[support@waterballsa.tw](mailto:support@waterballsa.tw)
3. [水球軟體學院（社群）Discord](https://discord.gg/Ymjz7NmZXn)

---

© 2026 水球球特務有限公司版權所有，侵害必究。
