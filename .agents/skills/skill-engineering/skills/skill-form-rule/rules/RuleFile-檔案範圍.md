# 規則的分工

```mermaid
flowchart TD
  F["RuleFile"] --> C["內容"]
  F --> S["收錄的範圍"]
  F --> N["檔名"]
  C --> R1["Rule 1：不寫何時讀、讀完做什麼"]
  S --> R2["Rule 2：只放一個動作要用的規則"]
  N --> R3["Rule 3：檔名寫出管的主題"]
```

# Rule 1 - RuleFile 不寫何時讀、讀完做什麼

- Level：MUST
- RuleFile 只寫規則本身。
  - 何時讀、讀完做什麼，由 SOP 中點名它的步驟決定。
  - RuleFile 不得寫何時讀、讀完做什麼。
- 理由：
  - 讀的時機寫在 SOP，走到那一步才讀。
  - 寫進 RuleFile，就須先讀進來，才知道該不該讀。

## Good Example

- 情境：一個畫工單狀態流程的 skill，`rules/狀態的轉換.md`。
  - 符合：規則只寫哪些狀態之間可以轉換。

```markdown
# Rule 1 - 已結案的工單只能轉到「重新開啟」

- Level：MUST
- 「已結案」往外只畫一條轉換，指向「重新開啟」。
  - 「已結案」不得直接轉回「處理中」。
```

## Bad Example

- 情境：同一條規則。
  - 違反：多了一點，交代何時讀、讀完做什麼。
  - 後果：這是 SOP 的工作；SOP 改了讀取的時機，RuleFile 這一點仍是舊的說法。

```markdown
# Rule 1 - 已結案的工單只能轉到「重新開啟」

- Level：MUST
- 畫狀態之間的轉換之前，先讀完這份檔案，再逐條套用。
- 「已結案」往外只畫一條轉換，指向「重新開啟」。
  - 「已結案」不得直接轉回「處理中」。
```

# Rule 2 - 一份 RuleFile 只放一個動作要用的規則

- Level：SHOULD
- 一份 RuleFile 的規則，都是 SOP 中同一個動作要用的。
  - 點名它的步驟，用得上其中每一條。
- 不同動作要用的規則，各放一份 RuleFile。
  - 檢查的步驟得同時點名多份。
- 理由：
  - 每一步只讀它要用的規則。
  - 一份 RuleFile 只有一個改變的理由。

## Good Example

- 情境：一個寫發布說明的 skill，`rules/改動的分類.md`。
  - 符合：分類改動的步驟用得上每一條。

```markdown
# Rule 1 - 使用者多了一件能做的事，歸為新功能
# Rule 2 - 使用者須跟著修改的，歸為破壞性變更
# Rule 3 - 只動到內部的改動，不寫進發布說明
```

## Bad Example

- 情境：同一份 RuleFile。
  - 違反：混入寫條目與寄送的規則。
  - 後果：分類的步驟讀進來，有兩條用不上；改寄送方式時，也須修改這份分類的檔案。

```markdown
# Rule 1 - 使用者多了一件能做的事，歸為新功能
# Rule 2 - 使用者須跟著修改的，歸為破壞性變更
# Rule 3 - 只動到內部的改動，不寫進發布說明
# Rule 4 - 每個條目一句話寫完
# Rule 5 - 寄送時密件副本給客服
```

# Rule 3 - 檔名寫出這份 RuleFile 管的主題

- Level：SHOULD
- 只看檔名，就知道這份 RuleFile 管什麼、哪一步會讀它。
  - 反例：「規範」「注意事項」這類每份 RuleFile 都說得通的詞。

## Good Example

- 情境：一個審 PR 的 skill，兩份 RuleFile。
  - 符合：檔名各寫出一個主題。

```text
rules/留言的語氣.md
rules/擋下合併的條件.md
```

## Bad Example

- 情境：同樣兩份 RuleFile。
  - 違反：檔名只有每份都說得通的詞。
  - 後果：須打開檔案才知道管什麼；SOP 點名時也無法判斷是否點對。

```text
rules/review-規範.md
rules/review-注意事項.md
```
