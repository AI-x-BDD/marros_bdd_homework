---
name: trunk-based-development
description: 照主幹開發（Trunk-Based Development）把程式碼改動小步整合進隨時能發布的主幹，每個進主幹的 commit 都不弄壞建置。每次要開分支、commit、push、合併、把分支合回 main 之前都先用；改動大到一天做不完、要修發布分支或 production 的 bug、要切發布分支或打 tag、好幾個 agent 或 worktree 同時在改、CI 紅了、或想推上去看 CI 結果時也用，就算只是一行小改動也要用。
---

# 入口

| 使用者要 | 照這份 SOP 做 |
|---|---|
| 先載入這個 skill，還沒交代要改什麼 | `sops/待命.md` |
| 把程式碼改動整合進主幹：開分支、commit、合併、push，包括一天做不完的改動、大規模改名、好幾個 agent 同時在改，或主幹、CI 紅了 | `sops/整合改動.md` |
| 修已發布版本的 bug，修正要帶到發布分支，或從舊版的 tag 發修正版 | `sops/修發布版本.md` |
| 切發布分支，或打發布用的 tag | `sops/切發布.md` |
