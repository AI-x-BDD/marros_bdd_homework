# 規則的分工

```mermaid
flowchart TD
  L["步驟點名的檔案"] --> S["本 skill 的檔案與輸入"]
  L --> O["其他 skill 的標準"]
  S --> R1["Rule 1：在用到的步驟才點名"]
  O --> R2["Rule 2：點名原檔，不另抄"]
```

# Rule 1 - 要讀的檔案在用到它的步驟才點名

- Level：MUST
- RuleFile 只在套用它的 THINK 或 WRITE 步驟點名。
  - 每一步只點名它要套用的 RuleFile。
- 目標 skill 的 SKILL.md、需求這類輸入檔，也在用到它的步驟點名。
- 點名即表示在這一步讀取。
  - 不得設置只為了使後面的步驟有資料可用的 READ 步驟或 Phase。
- 理由：
  - 走到那一步才讀，context 中只有這一步要用的內容。
  - 每一步該套用哪些規則，一看即知。

## Good Example

- 情境：一個寫發布說明的 skill，分類改動的步驟。
  - 符合：這一步自己點名要套用的 RuleFile 與要讀的輸入。

```markdown
1. THINK 將上次發布後的 commit 分類為新功能、修正與破壞性變更。
   - 目的：使每一類改動寫進發布說明的對應段落
   - 輸入：上次發布後的 commit
   - 依照：本 skill 的 [`rules/改動的分類.md`](rules/改動的分類.md)
```

## Bad Example

- 情境：同一步。
  - 違反：前面多了一個 READ，一次讀進全部 RuleFile 與輸入。
  - 後果：分類的步驟未點名 RuleFile，無法判斷要套用哪一份。

```markdown
1. READ 讀取本 skill 的 [`rules/`](rules/) 與上次發布後的 commit。
   - 目的：掌握所有規則
2. THINK 將讀到的 commit 分類為新功能、修正與破壞性變更。
   - 目的：使每一類改動寫進發布說明的對應段落
```

# Rule 2 - 要依照其他 skill 的標準時，點名該 skill 的檔案，不另抄一份

- Level：MUST
- 步驟要依照其他 skill 的規則或樣板做事時，點名該 skill 的檔案，在這一步讀取。
- 不得將其他 skill 的規則或樣板抄進自己的 `rules/`、`templates/` 或步驟。
- 理由：
  - 抄來的標準不會跟著原檔修改。
  - 兩份對不上時，代理依照的是舊的那份。

## Good Example

- 情境：一個起草租賃合約的 skill，條款須通過審合約的 skill。
  - 符合：寫條款的步驟直接點名審合約的 skill 的 RuleFile。

```markdown
2. WRITE 寫出租賃合約的每一條條款。
   - 目的：使合約送審時不需退回重寫
   - 依照：同一層的 [`../review-contract/rules/條款的寫法.md`](../review-contract/rules/條款的寫法.md)
```

## Bad Example

- 情境：同一步。
  - 違反：改為點名自己抄來的一份。
  - 後果：審合約的 skill 之後將違約金的上限從三個月租金改為兩個月；抄來的這份未跟著改，寫出的合約送審時被退回。

```markdown
2. WRITE 寫出租賃合約的每一條條款。
   - 目的：使合約送審時不需退回重寫
   - 依照：本 skill 的 [`rules/條款的寫法.md`](rules/條款的寫法.md)
```
