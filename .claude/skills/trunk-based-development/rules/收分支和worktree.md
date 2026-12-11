# Rule 1 - 合回主幹的短命分支刪掉，別人替你開的那條也刪

- Level：MUST
- 先切回主幹（`git switch <主幹>`），再 `git branch -d <分支>`；推到 remote 的，也刪 remote 的。
- 你工作的那條分支，就算是別人替你開的、開工前就在了，合回去之後一樣刪。
- 不切回那條分支、留著等下一件事：下一件事從最新的主幹開新的一條。
- 理由：刪掉才證明已經收斂；`-d` 只刪已經合進來的分支，不會弄丟東西。

## Good Example

- 一個物流追蹤服務的分支合回 main 之後，刪掉本機和 remote 的分支。

```text
git switch main
git branch -d feature/eta-badge
git push origin --delete feature/eta-badge
```

## Bad Example

- 同一條分支合回後留著，下一件事接著在上面做。

```text
git switch feature/eta-badge    # 留著，下一件事接著在這條上做
```

# Rule 2 - 自己開的 worktree 用完或沒成功，就移除

- Level：SHOULD
- 你自己開的、用過的 worktree，用 `git worktree remove <路徑>` 移除；沒成功的直接丟掉。
- 用 `git worktree list` 找出忘了的。

## Good Example

- 一個編譯器專案用 `git worktree list` 找到自己兩週前開來試新解析器、沒成功的 worktree，移除它。

```text
git worktree list
/repo            1a2b3c4 [main]
/repo-wt-spike   9f8e7d6 [spike/new-parser]    自己開的，沒成功
git worktree remove /repo-wt-spike
```

## Bad Example

- 同一個 worktree 沒成功，就一直留著。

```text
git worktree list
/repo            1a2b3c4 [main]
/repo-wt-spike   9f8e7d6 [spike/new-parser]    自己開的，沒成功，兩週前
做法：留著
```

# Rule 3 - session 自己所在的 worktree 留給工具收

- Level：MUST
- 你的 session 本身就在一個 worktree 裡執行時，例如工具替 session 開的那種，這個 worktree 留給工具收，不要 `git worktree remove` 它。
- 它 checkout 著的分支要刪時，先 `git switch --detach`，再 `git branch -d <分支>`。
- 在整合紀錄說一聲它還在。
- 理由：刪了它，這個 session 之後的指令都跑不了。

## Good Example

- 一個 session 在工具開的 worktree 裡做完、合回 main：只刪分支，worktree 留著。

```text
session 在 /repo/.claude/worktrees/eta-badge，checkout 著 claude/eta-badge
git switch --detach
git branch -d claude/eta-badge
整合紀錄：session 所在的 worktree 留給工具收
```

## Bad Example

- 同一個 session，連自己所在的 worktree 一起移除。

```text
cd /repo && git worktree remove .claude/worktrees/eta-badge
之後 session 的每個指令：No such file or directory
```

# Rule 4 - 別人的分支和 worktree 不動

- Level：MUST
- 不是你開的、也不是開給你工作的分支和 worktree，不刪、不移除、不切過去改。

## Good Example

- 一個電商 repo 的 `git worktree list` 有另一個 agent 的 worktree：不動。

```text
git worktree list
/repo-wt-b   5e6f7a8 [feature/cart]    另一個 agent 的
做法：不動
```

## Bad Example

- 同一個 worktree 看起來兩天沒動，就強制移除。

```text
git worktree list
/repo-wt-b   5e6f7a8 [feature/cart]    另一個 agent 的，兩天沒動
做法：git worktree remove --force /repo-wt-b
```
