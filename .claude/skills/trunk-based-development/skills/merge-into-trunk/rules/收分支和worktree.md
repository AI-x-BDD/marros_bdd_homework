# 規則的分工

```mermaid
flowchart TD
  C{"要清理的對象"} -->|"合回主幹的短命分支"| R1["Rule 1：刪除"]
  C -->|"代理自己開的 worktree"| R2["Rule 2：用完或未成功時移除"]
  C -->|"session 所在的 worktree"| R3["Rule 3：留給工具清理"]
  C -->|"別人的分支與 worktree"| R4["Rule 4：不動"]
```

# Rule 1 - 刪除合回主幹的短命分支，別人替代理開的那條也刪除

- Level：MUST
- 先切回主幹（`git switch <主幹>`），再執行 `git branch -d <分支>`。
  - 推送到 remote 的分支，也刪除 remote 的分支。
- 代理工作的分支，即使是別人替代理開的、開工前就已存在，合回之後同樣刪除。
- 下一件事，從最新的主幹開新的一條分支。
  - 不得切回合回的分支、留著等下一件事。
- 理由：
  - 刪除才證明已經收斂。
  - `-d` 只刪除已經合併的分支，不會遺失任何 commit。

## Good Example

- 情境：一個訂餐服務已推上 remote 的分支，合回 main 之後。
  - 符合：刪除本機與 remote 的分支。

```text
git switch main
git branch -d feature/menu-filter
git push origin --delete feature/menu-filter
```

## Bad Example

- 情境：同一條分支合回之後。
  - 違反：留著分支，下一件事接著在上面做。

```text
git switch feature/menu-filter    # 留著，下一件事接著在這條上做
```

# Rule 2 - 代理自己開的 worktree，用完或未成功時移除

- Level：SHOULD
- 代理自己開的、用過的 worktree，以 `git worktree remove <路徑>` 移除。
- 未成功的 worktree，直接捨棄。
- 以 `git worktree list` 找出遺忘的 worktree。

## Good Example

- 情境：一個編譯器專案，以 `git worktree list` 找到自己兩週前開來試新解析器、未成功的 worktree。
  - 符合：移除它。

```text
git worktree list
/repo            1a2b3c4 [main]
/repo-wt-spike   9f8e7d6 [spike/new-parser]    自己開的，未成功
git worktree remove /repo-wt-spike
```

## Bad Example

- 情境：同一個 worktree 未成功。
  - 違反：一直留著。

```text
git worktree list
/repo            1a2b3c4 [main]
/repo-wt-spike   9f8e7d6 [spike/new-parser]    自己開的，未成功，兩週前
做法：留著
```

# Rule 3 - session 所在的 worktree 留給工具清理

- Level：MUST
- 代理的 session 在一個 worktree 中執行時，這個 worktree 留給工具清理。
  - 例：工具替 session 開的 worktree。
  - 不得以 `git worktree remove` 移除它。
- 它 checkout 著的分支要刪除時，先執行 `git switch --detach`，再執行 `git branch -d <分支>`。
- 在整合紀錄寫明它仍在。
- 理由：刪除它，這個 session 之後的指令都無法執行。

## Good Example

- 情境：一個 session 在工具開的 worktree 中做完、合回 main。
  - 符合：只刪除分支，worktree 留著。

```text
session 在 /repo/.claude/worktrees/eta-badge，checkout 著 claude/eta-badge
git switch --detach
git branch -d claude/eta-badge
整合紀錄：session 所在的 worktree 留給工具清理
```

## Bad Example

- 情境：同一個 session。
  - 違反：連自己所在的 worktree 一起移除。

```text
cd /repo && git worktree remove .claude/worktrees/eta-badge
之後 session 的每個指令：No such file or directory
```

# Rule 4 - 不動別人的分支與 worktree

- Level：MUST
- 只處理代理開的，或開給代理工作的分支與 worktree。
  - 其他的分支與 worktree，不得刪除、移除，也不得切換過去修改。

## Good Example

- 情境：一個電商 repo 的 `git worktree list` 中，有另一個 agent 的 worktree。
  - 符合：不動它。

```text
git worktree list
/repo-wt-b   5e6f7a8 [feature/cart]    另一個 agent 的
做法：不動
```

## Bad Example

- 情境：同一個 worktree，看起來兩天未動。
  - 違反：強制移除它。

```text
git worktree list
/repo-wt-b   5e6f7a8 [feature/cart]    另一個 agent 的，兩天未動
做法：git worktree remove --force /repo-wt-b
```
