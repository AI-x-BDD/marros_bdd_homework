# Rule 1 - 要讀的檔案在用到它的步驟才點名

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

# Rule 2 - 要照別的 skill 的標準時，點名那個 skill 的檔案，不另抄一份

- Level：MUST
- 步驟要照別的 skill 的規則或樣板做事時，點名那個 skill 的檔案，在這一步讀。
- 不把別的 skill 的規則或樣板抄進自己的 `rules/`、`templates/` 或步驟。
- 理由：抄來的標準不會跟著原本的改；兩份對不上時，代理照的是舊的那份。

## Good Example

- 一個起草租賃合約的 skill，條款要過審合約的 skill 那一關：寫條款的步驟直接點名審合約的 skill 的 RuleFile。

```markdown
2. WRITE 依照同一層的 `../review-contract/rules/條款的寫法.md`，寫出租賃合約的每一條條款，讓合約送審時不必退回重寫。
```

## Bad Example

- 同一步改點名自己抄來的一份；審合約的 skill 之後把違約金的上限從三個月租金改成兩個月，抄來的這份沒跟著改，寫出的合約送審就被退回。

```markdown
2. WRITE 依照本 skill 的 `rules/條款的寫法.md`，寫出租賃合約的每一條條款，讓合約送審時不必退回重寫。
```
