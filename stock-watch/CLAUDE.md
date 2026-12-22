# CLAUDE.md — stock-watch

- **完整建置**：在 `stock-watch/` 下跑 `make check`。進主幹前跑的就是這個指令，之後架 CI 也呼叫它。
- 每個功能的 brief 和 scenario 在 `features/`，照 `double-diamond-principle` skill 的格式寫。
- 切換週期與調整指標參數這個功能改用 Spec-kit 做，規格與規劃在 `specs/001-stock-kline-chart/`。
- `specs/001-stock-kline-chart/` 是 Claude 整理過的一組：需求由 Claude 整理，跑完 Spec-kit 後又由 Claude 修改。使用者會用原話另外跑一次 Spec-kit，放在這個 repo 以外的資料夾；兩組分開放，不得互相複製（使用者，2026-12-22）。
