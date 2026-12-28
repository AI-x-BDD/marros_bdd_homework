# CLAUDE.md — stock-watch

- **完整建置**：在 `stock-watch/` 下跑 `make check`。進主幹前跑的就是這個指令，之後架 CI 也呼叫它。
- 每個功能的 brief 和 scenario 在 `features/`，照 `double-diamond-principle` skill 的格式寫。
- 正式的規格在 `specs/`，一次開發一份，每一份大約 3 個故事以內，各放一個資料夾，再依模組分：現在有 `導覽/` 和 `看盤/`。資料夾用中文名稱，中間不留空格；資料夾和標題都不加編號（使用者，2026-12-28）。有哪幾份、怎麼看，寫在 [specs/README.md](specs/README.md)。Spec-kit 產生的 `plan.md`、`tasks.md` 放在同一份規格的資料夾。
- 每一份規格都要一起讀[共用規格](specs/共用規格.md)。Spec-kit 只會讀那一份的 `spec.md`，不會自己讀它。
- `docs/` 放參考資料，依主題分資料夾，最外層不放檔案：`decisions/` 決定、`data-sources/` 接資料的研究、`indicators/` 指標的算法、`previous/` 以前的版本、`original/` 最初的規劃文件。後面兩個不照著實作。
- `docs/` 每份檔案的用途、討論的決定和以後再做的事，都寫在 [docs/decisions/決策紀錄.md](docs/decisions/決策紀錄.md)。

## 什麼時候要先讀哪一份

Spec-kit 的 plan 只會讀規格和專案憲法，不會自己讀下面這些，所以要照這張表先讀。

| 要做的事 | 先讀 |
|---|---|
| 寫或改規格 | [決策紀錄](docs/decisions/決策紀錄.md)的第 2 節和第 3 節、[領域草稿](specs/領域草稿.md) |
| 寫 plan 或做技術評估 | [技術草稿](specs/技術草稿.md)、[領域草稿](specs/領域草稿.md)、[技術選型](docs/decisions/0001-技術選型.md)、[網站前後端](docs/decisions/0002-網站前後端.md) |
| 接資料、改抓資料的程式 | [接真實資料的研究](docs/data-sources/接真實資料的研究.md)。不夠再看 `docs/data-sources/` 的其他幾份 |
| 寫或改指標 | [領域草稿](specs/領域草稿.md)、[資料來源研究](docs/data-sources/資料來源研究.md)第四節的公式、[沒有成交那天的指標作法研究](docs/indicators/沒有成交那天的指標作法研究.md) |
| 改現有的程式 | `features/` 裡對應的檔案、[審查報告](docs/previous/程式與測試審查報告.md)的「最該先處理的事」 |

寫 plan 以前，先拿那一份規格和使用者說過的話對一次，沒說過的列進「AI 的假設」，再請使用者看那張表。以前漏標過（使用者，2026-12-28 發現）。

plan 寫完以後，拿技術草稿的每一個 T 和 Q 逐條核對。每一條都要在 plan 裡找得到，或寫明為什麼這次不做。

領域草稿的一條比對過、也寫進自動測試以後，就刪掉那一條。全部刪完，檔案也刪掉。
