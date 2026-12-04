# Rule 1 - 步驟寫成 `N. <動詞> <描述>`

- Level：MUST
- 步驟是編號清單，每個 Phase 從 1 起編。
- 編號後面先寫動詞，再寫描述。

## Good Example

- 一個升級套件的 skill 的兩個步驟：都照格式，順序和動作一眼看得出來。

```markdown
1. THINK 從新版本的 changelog 找出破壞性變更。
2. WRITE 依破壞性變更修改呼叫端的程式。
```

## Bad Example

- 同樣兩個步驟寫成沒有編號的條列，動作混在描述裡，看不出順序，也看不出是想還是寫。

```markdown
- 看一下 changelog 有什麼變動
- 把該改的程式改一改
```

# Rule 2 - 動詞只用 READ、RESEARCH、WRITE、THINK、DELEGATE、ASK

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

# Rule 3 - 一個步驟只做一個動作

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

# Rule 4 - 描述寫出處理對象、動作和目的

- Level：MUST
- 描述寫出這一步處理什麼、做什麼、為了什麼。
- 不寫做不到的指示，例如「寫得清楚一點」「保持格式良好」。
- 不寫沒有動作的前情提要，例如「了解各項要求」。

## Good Example

- 一個寫 API 文件的 skill：對象是每個端點，動作是列出必填參數，目的是讓呼叫的人不用讀原始碼。

```markdown
2. THINK 替每個端點列出必填參數，讓呼叫的人不用讀原始碼。
```

## Bad Example

- 同一步只寫「了解」「保持」，沒有能執行的動作。

```markdown
2. THINK 了解 API 的各個端點，保持文件品質良好。
```

# Rule 5 - 只留影響交付物的步驟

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
