# Rule 1 - 步驟只交代動作，規則寫在 RuleFile

- Level：MUST
- 做好這一步要遵守的規則寫在 RuleFile，步驟只點名 RuleFile。
- 步驟不重述 RuleFile 的內容。
- 理由：規則只有一份，改規則不必改 SOP；步驟也短，一眼看得出流程。

## Good Example

- 一個整理 bug 回報的 skill 標嚴重度的步驟只點名 RuleFile，判斷的規則寫在 RuleFile 裡。

```markdown
2. THINK 依照本 skill 的 `rules/嚴重度的判斷.md`，替每個 bug 回報標上嚴重度。
```

## Bad Example

- 同一步把判斷的規則寫進描述；規則一改，SOP 也得跟著改。

```markdown
2. THINK 替每個 bug 回報標上嚴重度：資料會遺失的標 P0，功能不能用的標 P1，其他標 P2。
```

# Rule 2 - 要讀的檔案在用到它的步驟才點名

- Level：MUST
- RuleFile 只在套用它的 THINK 或 WRITE 步驟點名；每一步只點名它要套用的 RuleFile。
- 目標 skill 的 SKILL.md、需求這類輸入檔，也在用到它的步驟點名。
- 點名就表示在這一步讀取；不設只為了讓後面的步驟有資料可用的 READ 步驟或 Phase。
- 理由：走到那一步才讀，context 裡只有這一步要用的內容，也分得清哪一步該套用哪些規則。

## Good Example

- 一個寫發布說明的 skill 分類改動的步驟，自己點名要套用的 RuleFile 和要讀的輸入。

```markdown
1. THINK 依照本 skill 的 `rules/改動的分類.md`，把上次發布後的 commit 分成新功能、修正和破壞性變更。
```

## Bad Example

- 同一步前面多了一個 READ，一次讀進全部 RuleFile 和輸入；分類的那一步沒點名 RuleFile，看不出要套用哪一份。

```markdown
1. READ 讀本 skill 的 `rules/` 和上次發布後的 commit，掌握所有規則。
2. THINK 把讀到的 commit 分成新功能、修正和破壞性變更。
```
