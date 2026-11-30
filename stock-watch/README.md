# stock-watch

自己的看盤網站，先做盤後。需求見 [第一階段需求](docs/第一階段需求.md)，技術選型見 [0001 技術選型](docs/decisions/0001-技術選型.md)。

## 完整建置

```bash
make check
```

第一次跑會建 `.venv` 並安裝相依套件，之後只跑測試。`features/` 下的 feature 檔由 pytest-bdd 直接執行。

需要的環境：

| 項目 | 版本 |
|---|---|
| Python | 3.12 以上 |
| PostgreSQL | 17，本機用 Homebrew 的常駐服務（`brew services start postgresql@17`） |
