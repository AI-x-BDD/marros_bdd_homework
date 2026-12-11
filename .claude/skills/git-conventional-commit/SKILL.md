---
name: git-conventional-commit
description: 照 Conventional Commits 1.0.0 寫好 git commit 訊息再提交，讓工具照型別算出 CHANGELOG 和版號。每次要 git commit、寫或修改 commit 訊息、squash、amend、revert 之前都先用；檢查別人寫的 commit 訊息合不合規格時也用。型別決定 CHANGELOG 和版號，所以就算只是一行小改動也要用。
---

# 入口

| 使用者要 | 照這份 SOP 做 |
|---|---|
| 先載入這個 skill，還沒有要提交的改動，例如 session 一開始就載入 | `sops/載入.md` |
| 把改動提交成 commit，包括 squash 成一則、別的流程走到提交的那一步 | `sops/提交.md` |
| 改掉已經提交、型別或訊息寫錯的 commit | `sops/修正.md` |
| 撤回之前的 commit | `sops/撤回.md` |
| 檢查已經提交的 commit 訊息合不合規格 | `sops/檢查.md` |

# 依據

改寫自 [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)，以 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) 授權。

- RuleFile 的理由標了「出處：規格」的，來自規格和它的 FAQ；沒標的是這個 skill 自己的做法。git 怎麼讀 trailer，照 `git interpret-trailers` 的實際行為。
- RuleFile 的示範說明寫了「規格原文的範例」的 commit 訊息，照規格原文的英文保留；其他示範是這個 skill 自己寫的。
