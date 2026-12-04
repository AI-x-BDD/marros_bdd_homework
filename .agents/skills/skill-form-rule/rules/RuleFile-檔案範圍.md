# Rule 1 - RuleFile 只放規則，不寫何時讀、怎麼做

- Level：MUST
- RuleFile 從第一條規則開始，不放標題、前言或使用說明。
- 何時讀這份 RuleFile、讀完做什麼，由 SOP 裡點名它的步驟決定，不寫進 RuleFile。
- 理由：讀的時機寫在 SOP，走到那一步才讀；寫進 RuleFile，就得先讀進來才知道該不該讀。

## Good Example

- 一個整理 bug 回報的 skill，`rules/嚴重度的判斷.md` 直接從第一條規則開始。

```markdown
# Rule 1 - 資料會遺失的 bug 標 P0

- Level：MUST
- 回報裡寫到資料不見、被覆蓋或存不進去，就標 P0。
```

## Bad Example

- 同一份 RuleFile 多了標題和前言，交代什麼時候讀；這是 SOP 的工作。

```markdown
# Bug 分級指南

替 bug 回報標嚴重度時逐條遵守。

# Rule 1 - 資料會遺失的 bug 標 P0

- Level：MUST
- 回報裡寫到資料不見、被覆蓋或存不進去，就標 P0。
```

# Rule 2 - 一份 RuleFile 只放一個動作要用的規則

- Level：SHOULD
- 一份 RuleFile 的規則，都是 SOP 裡同一個動作要用的，點名它的步驟用得上其中每一條。
- 不同動作要用的規則，各放一份 RuleFile；檢查的步驟可以同時點名好幾份。
- 理由：每一步只讀它要用的規則，一份 RuleFile 也只有一個改變的理由。

## Good Example

- 一個寫發布說明的 skill，分類改動的那一步用得上 `rules/改動的分類.md` 的每一條。

```markdown
# Rule 1 - 使用者多了一件能做的事，歸為新功能
# Rule 2 - 使用者得跟著改的，歸為破壞性變更
# Rule 3 - 只動到內部的改動，不寫進發布說明
```

## Bad Example

- 同一份 RuleFile 混進寫條目和寄送的規則；分類的那一步讀進來，有兩條用不上。

```markdown
# Rule 1 - 使用者多了一件能做的事，歸為新功能
# Rule 2 - 使用者得跟著改的，歸為破壞性變更
# Rule 3 - 只動到內部的改動，不寫進發布說明
# Rule 4 - 每個條目一句話寫完
# Rule 5 - 寄送時密件副本給客服
```

# Rule 3 - 檔名寫出這份 RuleFile 管的主題

- Level：SHOULD
- 只看檔名，就知道這份 RuleFile 管什麼、哪一步會讀它。
- 檔名不能只有「規範」「注意事項」這類每份 RuleFile 都說得通的詞。

## Good Example

- 一個審 PR 的 skill 的兩份 RuleFile，檔名各寫出一個主題。

```text
rules/留言的語氣.md
rules/擋下合併的條件.md
```

## Bad Example

- 同樣兩份 RuleFile，檔名只有每份都說得通的詞，要打開才知道管什麼。

```text
rules/review-規範.md
rules/review-注意事項.md
```
