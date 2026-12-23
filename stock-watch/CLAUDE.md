# CLAUDE.md — stock-watch

- **完整建置**：在 `stock-watch/` 下跑 `make check`。進主幹前跑的就是這個指令，之後架 CI 也呼叫它。
- 每個功能的 brief 和 scenario 在 `features/`，照 `double-diamond-principle` skill 的格式寫。
- 正式的規格只有一份：[specs/spec.md](specs/spec.md)，怎麼看寫在 [specs/README.md](specs/README.md)。之後照 Spec-kit 產生的 `plan.md`、`tasks.md` 也直接放在 `specs/`，不另外開 `001-…` 這種資料夾（使用者，2026-12-23）。
- `docs/` 放參考資料，依主題分資料夾，最外層不放檔案：`decisions/` 決定、`data-sources/` 接資料的研究、`indicators/` 指標的算法、`previous/` 以前的版本、`original/` 最初的規劃文件。後面兩個不照著實作。
- `docs/` 每份檔案的用途、討論的決定和以後再做的事，都寫在 [docs/decisions/決策紀錄.md](docs/decisions/決策紀錄.md)。
