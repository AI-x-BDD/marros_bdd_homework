# Rule 1 - name 和 skill 的資料夾同名

- Level：MUST
- frontmatter 的 `name` 和 skill 所在的資料夾名稱一字不差。
- 理由：資料夾名稱和 `name` 不同，就對不上說的是哪一個 skill。

## Good Example

- 一個寫發布說明的 skill 放在 `.claude/skills/write-release-notes/`，`name` 也是 `write-release-notes`。

```markdown
---
name: write-release-notes
---
```

## Bad Example

- 同一個 skill，`name` 換了另一個名字，和資料夾對不上。

```markdown
---
name: release-helper
---
```

# Rule 2 - description 寫出 skill 做什麼、什麼時候用

- Level：MUST
- `description` 寫出兩件事：這個 skill 做什麼，以及遇到什麼情況要用它。
- 理由：agent 看 `description` 決定要不要載入 skill；少寫一件，不是該用時沒載入，就是載入了還不知道它做什麼。

## Good Example

- 一個審 PR 的 skill 的 `description`，前一句說做什麼，後一句說什麼時候用。

```markdown
---
description: 逐檔審查 pull request 的改動，把問題寫成行內留言。收到審查 PR 的要求時使用。
---
```

## Bad Example

- 同一個 skill，`description` 只說做什麼，沒說什麼時候用。

```markdown
---
description: 逐檔審查 pull request 的改動，把問題寫成行內留言。
---
```
