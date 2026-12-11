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

# Rule 5 - 引用步驟一律寫 Phase 幾 Step 幾

- Level：MUST
- SOP 分成 Phase，每個 Phase 底下的編號清單是它的 Step，各自從 Step 1 起算。
- 步驟裡引用另一個步驟，一律寫「Phase 1 Step 2」，同一個 Phase 裡也寫出 Phase；引用好幾步時寫「Phase 1 Step 1、2」。
- 不寫「第 2 步」，也不中英混寫成「Phase 1 第 2 步」。
- 理由：只寫「第 2 步」，看不出是哪個 Phase 的；中英混寫時，讀的人會把「第 1 步」和「Phase 1」看成同一層。

## Good Example

- 一個整理會議記錄的 skill，跨 Phase 和同一個 Phase 裡的引用都寫出 Phase 和 Step。

```markdown
## Phase 1 -- 標好講者的逐字稿

1. THINK 從錄音轉出的逐字稿，標出每段話的講者。
2. THINK 檢查每段話都標了講者。
   - 如果有漏標的，就回到 Phase 1 Step 1。

## Phase 2 -- 給與會者的會議記錄

1. WRITE 依 Phase 1 Step 1 標好的講者，把決議和待辦寫進 `notes/會議記錄.md`。
2. THINK 對照逐字稿檢查會議記錄。
   - 如果有決議漏寫，就回到 Phase 2 Step 1。
```

## Bad Example

- 同一份 Phase 2 只寫「第 1 步」：看不出是標講者的 Phase 1 Step 1，還是寫記錄的 Phase 2 Step 1；回頭時可能重標了講者，記錄卻沒重寫。

```markdown
## Phase 2 -- 給與會者的會議記錄

1. WRITE 依第 1 步標好的講者，把決議和待辦寫進 `notes/會議記錄.md`。
2. THINK 對照逐字稿檢查會議記錄。
   - 如果有決議漏寫，就回到第 1 步。
```

# Rule 6 - 步驟裡的子情境，縮排寫成獨立一行的 if-then 句

- Level：MUST
- 主句只寫動作。
  - 同一個動作在不同情況下，有不同的結果或去向時，每個情況在步驟底下縮排，各寫成一行「- 如果……，就……。」。
- 子情境不接在主句同一行，不用分號或冒號串起來。
- 算子情境的有兩種：
  - 結果不同的分岔，例如回頭的去向，或「不存在就新增，存在就加在最後」。
  - 依對象交給不同 skill 或腳本的列舉，一個對象一行。
- 整個步驟的前提留在主句。前提是指條件不成立時，整步都不做。
- 子情境只寫同一個動作的不同結果；要做第二個動作時，照 Rule 2 拆成另一步。
- 理由：子情境用分號串在長句裡，條件和去向埋在句子中間，分岔一多就會漏看一個。一行一個，看得出有幾個分岔、各去哪裡。

## Good Example

- 一個處理退貨申請的 skill，檢查申請的步驟有兩個去向：超過期限、缺發票，各寫一行。

```markdown
3. THINK 對照退貨政策，檢查客戶的退貨申請。
   - 如果超過 7 天的退貨期限，就回到 Phase 1 Step 1 查這筆訂單適不適用會員的 30 天期限。
   - 如果缺發票，就回到 Phase 1 Step 2 請客戶補上發票。
```

## Bad Example

- 同一步用分號把兩個去向串在一行；去向埋在長句中間，agent 回頭查了會員期限，漏了請客戶補發票。

```markdown
3. THINK 對照退貨政策，檢查客戶的退貨申請；超過 7 天退貨期限的，回到 Phase 1 Step 1 查這筆訂單適不適用會員的 30 天期限；缺發票的，回到 Phase 1 Step 2 請客戶補上發票。
```
