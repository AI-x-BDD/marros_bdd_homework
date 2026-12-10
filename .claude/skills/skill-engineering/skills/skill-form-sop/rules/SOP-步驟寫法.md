# Rule 1 - 動詞只用 READ、RESEARCH、WRITE、THINK、DELEGATE、ASK

- Level：MUST
- 動詞只用下表六個，照表上的語意使用：

  | 動詞 | 語意 |
  |---|---|
  | READ | 讀取檔案 |
  | RESEARCH | 尋訪外部資源 |
  | WRITE | 撰寫檔案 |
  | THINK | 延伸思考 |
  | DELEGATE | 委派，這一步職責給 script／其他 skill |
  | ASK | 把產物交給使用者決定，等回覆才往下 |

- 檢查、比對、判斷都用 THINK，不另造動詞。

## Good Example

- 一個審 PR 的 skill 檢查 diff 的步驟用 THINK。

```markdown
2. THINK 對照團隊的審查清單，逐項檢查這次的 diff。
```

## Bad Example

- 同一步另造了 CHECK，表上沒有這個動詞。

```markdown
2. CHECK 對照團隊的審查清單，逐項檢查這次的 diff。
```

# Rule 2 - 一個步驟只做一個動作

- Level：MUST
- 一個步驟只有一個動詞，只做一個動作。
- 描述用「並」「再」「然後」接上第二個動作時，拆成兩個步驟。

## Good Example

- 一個寫週報的 skill：整理工作和補數字分成兩步。

```markdown
1. THINK 從這週的 commit 整理出完成的工作。
2. THINK 替每項工作補上看得出成果的數字。
```

## Bad Example

- 同樣的工作用「再」併成一步；回頭補數字時，也不知道要重做哪一件。

```markdown
1. THINK 從這週的 commit 整理出完成的工作，再替每項工作補上看得出成果的數字。
```

# Rule 3 - 描述寫出處理對象、動作和目的

- Level：MUST
- 描述寫出這一步處理什麼、做什麼、為了什麼。
- 不寫做不到的指示，例如「寫得清楚一點」「保持格式良好」。
- 不寫沒有動作的前情提要，例如「了解各項要求」。

## Good Example

- 一個設計課程地圖的 skill：對象是每個單元，動作是對應到學習目標，目的是讓老師看出哪個目標還沒有單元在教。

```markdown
2. THINK 把每個單元對應到它教的學習目標，讓老師看出哪個目標還沒有單元在教。
```

## Bad Example

- 同一步只寫「了解」「保持」，沒有能執行的動作。

```markdown
2. THINK 了解課程的各個單元，保持課程地圖完整。
```

# Rule 4 - 只留影響交付物的步驟

- Level：SHOULD
- 拿掉之後交付物不會變的步驟，刪掉。
- 步驟都刪掉的 Phase，整個刪掉。
- 理由：多一步就多一次讀取和判斷，交付物卻沒有變好。

## Good Example

- 一個翻譯文件的 skill 統一完術語，接著就寫出譯文。

```markdown
2. THINK 依照本 skill 的 `rules/術語對照.md`，統一譯文裡的術語。
3. WRITE 把譯文寫進 `docs/en/`。
```

## Bad Example

- 同一段流程多了寫筆記的一步；交付的是譯文，拿掉這一步，交付物一樣。

```markdown
2. THINK 依照本 skill 的 `rules/術語對照.md`，統一譯文裡的術語。
3. WRITE 把術語的取捨另外寫進 `notes/翻譯筆記.md`，留作紀錄。
4. WRITE 把譯文寫進 `docs/en/`。
```
