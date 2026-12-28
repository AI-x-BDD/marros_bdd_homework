# 規則的分工

```mermaid
flowchart TD
  F["流程的控制"] --> B["回頭"]
  F --> A["詢問使用者"]
  F --> D["DELEGATE"]
  F --> C["檢查"]
  F --> O["skill 的角色"]
  B --> B1["一般的回頭"]
  B --> B2["跨越收不回的動作"]
  B1 --> R1["Rule 1：寫明條件與去向"]
  B2 --> R9["Rule 9：不回頭，到此結束"]
  A --> R2["Rule 2：中途不詢問"]
  D --> D1["寫法"]
  D --> D2["執行者"]
  D --> D3["需要外面的 skill"]
  D1 --> R3["Rule 3：寫明交給誰、交回什麼"]
  D2 --> R8["Rule 8：由同一個代理執行"]
  D3 --> R10["Rule 10：寫明是哪一支，不在就停下來"]
  C --> C1["交回之後"]
  C --> C2["交付之前"]
  C --> C3["對照的範圍"]
  C1 --> R5["Rule 5：交回後一定檢查"]
  C2 --> R4["Rule 4：最後一步是檢查"]
  C3 --> R6["Rule 6：rules、templates 與依照的檔案"]
  O --> R7["Rule 7：各角色只做自己的事"]
```

# Rule 1 - 回頭寫在做判斷的 THINK，並寫明條件與去向

- Level：MUST
- 要回頭時，在做判斷的 THINK 寫成子情境。
  - 子情境寫明條件與要回到的步驟。
- 去向是會使結果改變的步驟。
  - 重寫只會寫出同一份設計時，回到設計的步驟。
- 理由：
  - 未寫去向，代理不知道從哪一步重做。
  - 回到只會依樣抄寫設計的步驟，就會一直繞圈。

## Good Example

- 情境：一個畫設備狀態圖的 skill，檢查畫好的圖。
  - 符合：寫明有走不出去的狀態時，回到列出轉換的步驟。

```markdown
3. THINK 檢查每個狀態都有往外的轉換。
   - if：有走不出去的狀態
     - then：回到 Phase 1 Step 2 補列轉換。
```

## Bad Example

- 情境：同一步。
  - 違反：只寫有問題就修正，未寫回到哪一步。
  - 後果：代理不知道從哪一步重做，只在圖上補一條轉換，轉換清單仍缺這一條。

```markdown
3. THINK 檢查每個狀態都有往外的轉換。
   - if：有問題
     - then：修正。
```

# Rule 2 - SOP 從頭做到交付物，中途不停下來詢問使用者

- Level：MUST
- SOP 從第一步做到交付物。
  - Phase 之間的成果，由代理自行研究、判斷後往下做。
  - 使用者只看最後的交付物。
- SOP 中無等待使用者回覆才往下的步驟。
  - 反例：在 THINK 或子情境中，寫拿不準時詢問使用者。
- 理由：
  - 中途停下來詢問，代理就成了等待指示的副駕駛。
  - 使用者須守在旁邊。
  - Phase 之間的成果，代理研究得出來；使用者看最後的交付物即可。

## Good Example

- 情境：一個寫資料庫遷移的 skill。
  - 符合：從決定欄位一路做到在測試資料庫套用，中途不詢問。
  - 符合：欄位是代理依照規則決定得了的成果。
  - 符合：是否套用到正式資料庫由使用者決定，那是另一個子 skill。

```markdown
1. THINK 決定要新增的欄位與預設值。
   - 目的：使舊資料不需回填也讀得出來
   - 依照：本 skill 的 [`rules/欄位的設計.md`](rules/欄位的設計.md)
2. WRITE 將遷移寫成 `migrations/0007_加上會員等級.sql`。
   - 目的：交給套用的步驟
3. DELEGATE 執行本 skill 的 [`scripts/apply_migration.py`](scripts/apply_migration.py)。
   - 輸入：
     - 遷移腳本
     - 測試資料庫的連線
   - 交回：
     - 套用的結果
     - 結束碼
4. THINK 檢查遷移的套用。
   - 對照：Phase 1 Step 3 交回的結束碼
   - 檢查項目：
     - 遷移在測試資料庫套用成功。
     - 舊資料都讀得出來。
   - if：套用失敗
     - then：帶著錯誤回到 Phase 1 Step 2。
```

## Bad Example

- 情境：同一個 skill。
  - 違反：決定欄位後，在 THINK 中停下來詢問。
  - 後果：使用者須守著回覆，遷移才寫得下去。

```markdown
1. THINK 決定要新增的欄位與預設值。
   - 目的：使舊資料不需回填也讀得出來
   - 依照：本 skill 的 [`rules/欄位的設計.md`](rules/欄位的設計.md)
2. THINK 列出要新增的欄位，請使用者確認後才往下。
   - if：使用者要修改
     - then：回到 Phase 1 Step 1。
3. WRITE 將遷移寫成 `migrations/0007_加上會員等級.sql`。
   - 目的：交給套用的步驟
```

# Rule 3 - DELEGATE 寫明交給誰、交回什麼

- Level：MUST
- 主行寫出執行哪個腳本或 skill。
- 「交回：」寫出要它交回什麼。

## Good Example

- 情境：一個升級套件的 skill，將執行測試交給腳本。
  - 符合：主行寫明腳本，標籤行寫明交回失敗的測試清單。

```markdown
3. DELEGATE 以本 skill 的 [`scripts/run_tests.sh`](scripts/run_tests.sh) 執行完整測試。
   - 交回：失敗的測試清單
```

## Bad Example

- 情境：同一步。
  - 違反：未寫交給哪個腳本，也未寫要它交回什麼。
  - 後果：代理自行挑了一支只跑單元測試的腳本，整合測試的失敗未被發現。

```markdown
3. DELEGATE 交給腳本處理測試。
```

# Rule 4 - 最後一個 Phase 的最後一步，是對照規則或設計檢查交付物的 THINK

- Level：SHOULD
- 交付前的最後一步是 THINK。
  - 對照規則或設計，逐條檢查交付物。
- 理由：這是交付前最後一道關卡，使用者拿到的交付物都對照過規則或設計。

## Good Example

- 情境：一個寫 API 文件的 skill。
  - 符合：寫完文件，最後一步對照程式中的路由檢查。

```markdown
3. WRITE 將端點說明寫入 `docs/api.md`。
   - 目的：交給呼叫 API 的開發者
4. THINK 逐條檢查 `docs/api.md`。
   - 對照：程式中的路由
   - if：有端點漏寫或參數不符
     - then：回到 Phase 1 Step 3。
```

## Bad Example

- 情境：同一段流程。
  - 違反：寫完文件就結束。
  - 後果：交付的文件未對照過路由，漏寫的端點交到開發者手上。

```markdown
3. WRITE 將端點說明寫入 `docs/api.md`。
   - 目的：交給呼叫 API 的開發者
```

# Rule 5 - DELEGATE 交回的成果，檢查後才往下使用

- Level：MUST
- DELEGATE 的下一步是 THINK，檢查交回的成果。
  - 對照：本 skill 自己的需求或設計。
- 接連幾個 DELEGATE 交回的成果彼此不使用時，由緊接在後的同一步 THINK 一起檢查。
- 接手的 skill 自己檢查過，也不得省略這一步。
- 理由：
  - 檢查的責任不外包。
  - 交回的成果會往下使用，也會交給使用者；出錯時負責的是委派的一方。
  - 彼此不使用的成果放在同一步檢查，每一個都在檢查後才被使用。

## Good Example

- 情境：一個寫發布說明的 skill，將英文版與日文版的翻譯各交給翻譯文件的 skill。
  - 符合：兩個譯本彼此不使用，拿回後由同一步對照中文版一起檢查。

```markdown
4. DELEGATE 執行同一層的 [`../translate-doc/SKILL.md`](../translate-doc/SKILL.md)。
   - 輸入：發布說明
   - 交回：英文版
5. DELEGATE 執行同一層的 [`../translate-doc/SKILL.md`](../translate-doc/SKILL.md)。
   - 輸入：發布說明
   - 交回：日文版
6. THINK 檢查英文版與日文版的每個條目都已翻譯。
   - 對照：中文版
   - if：英文版有漏譯
     - then：帶著漏譯的條目回到 Phase 1 Step 4。
   - if：前面以外、日文版有漏譯
     - then：帶著漏譯的條目回到 Phase 1 Step 5。
```

## Bad Example

- 情境：同一段流程。
  - 違反：拿到兩個譯本就往下使用。
  - 後果：是否漏譯全靠接手的 skill；日文版漏譯的條目直接發布。

```markdown
4. DELEGATE 執行同一層的 [`../translate-doc/SKILL.md`](../translate-doc/SKILL.md)。
   - 輸入：發布說明
   - 交回：英文版
5. DELEGATE 執行同一層的 [`../translate-doc/SKILL.md`](../translate-doc/SKILL.md)。
   - 輸入：發布說明
   - 交回：日文版
```

# Rule 6 - 對照 skill 自己規則的檢查，同時看 `rules/`、`templates/` 與產出依照的其他 skill 檔案

- Level：MUST
- 檢查步驟對照本 skill 的規則時，「對照：」寫成 `rules/` 與 `templates/` 底下的全部檔案。
  - 本 skill 尚無 `templates/` 時，也同樣寫上。
  - 反例：只寫 `rules/`。
- 步驟依照其他 skill 的規則或樣板產出時，「對照：」也寫上那幾份檔案。
  - 依據：[`SOP-按需載入.md`](SOP-按需載入.md) Rule 2。
  - 例外：找出問題後交給該 skill 修改的檔案，不得寫上。
- 理由：
  - 產出檔的結構可能從 RuleFile 移入樣板；只看 `rules/` 的檢查，在結構移走後就不再檢查。
  - 產出依照的其他 skill 檔案，不在本 skill 的資料夾；只寫 `rules/` 與 `templates/`，就無人檢查。
  - 交給其他 skill 修改的檔案，由該 skill 依自身的標準檢查；寫進這裡，就是 Rule 7 所說的重做檢查。

## Good Example

- 情境：一個寫面試評估的 skill，最後一步。
  - 符合：同時對照 `rules/` 與 `templates/`，評估表少了一個區塊也檢查得出來。

```markdown
3. THINK 逐條檢查面試評估。
   - 對照：本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
   - if：有不符合的
     - then：回到點名那份檔案的步驟。
```

## Bad Example

- 情境：同一步。
  - 違反：只對照 `rules/`。
  - 後果：評估表的區塊寫在 `templates/面試評估.md`，少了一個區塊也檢查不出來。

```markdown
3. THINK 逐條檢查面試評估。
   - 對照：本 skill [`rules/`](rules/) 底下的全部 RuleFile
   - if：有不符合的
     - then：回到點名那份 RuleFile 的步驟。
```

# Rule 7 - orchestrator 只組合 skill；抽取與成形分開的工作，由 derive 交給 form；同一個動作只做一次

- Level：MUST
- orchestrator 是專門組合其他 skill 的 skill。
  - 決定交給哪個 skill、交付什麼。
  - 對照交給接手 skill 的每一項，檢查每一項都交回了對應的成果。
    - 接手 skill 的規則也要求每一項有對應的成果時，這個交接的檢查仍然做，不算重做檢查。
  - 不得自行產出交付物。
  - 不得依照接手 skill 的標準，重做該 skill 做過的檢查。
    - 反例：再判斷一次每一項做得對不對。
  - 接手 skill 交回做不下去的原因或待決定的事、都交給同一個去向時，以「接手 skill 依照它自己的子情境交回」為條件。
    - 不得以例子列舉接手 skill 的這些子情境。
    - 反例：在子情境底下逐一列出各個子 skill 何時交回。
    - 去向不同時，依照交回的內容，各寫一個子情境。
      - 例：交回修改建議時，回到前面的步驟。
      - 例：交回無法解決的原因時，交給使用者。
  - 交給 derive 的前後，不得將同一份產出再交給該 derive 會交給的 form。
    - 例外：要 form 做的是另一件事。
  - 不得替接手的 skill 先做該 skill 依自身標準做的設計。
    - 反例：先替排版的 skill 定好版面。
    - 交給接手 skill 的是要它做到的事；如何做到，由它決定。
- 一件工作分成抽取與成形兩段時，拆成 derive 與 form 一對 skill。
  - derive 從目標抽取、整理出要寫的內容，交給 form 撰寫。
    - 收回後，做自己的那一段。
      - 例：將步驟改為點名寫好的檔案。
    - 不得自行撰寫 form 管的產出。
    - 不得重做 form 的檢查。
  - form 依照自身的標準，將交來的內容寫成一種產出，檢查後交回。
    - 不得決定要寫什麼內容。
    - 不得決定寫完交給誰。
- 工作不分抽取與成形的 skill，不得拆成 derive 與 form。
- 理由：
  - orchestrator 只管組合；產出的標準與設計留在接手的 skill。
  - 交接的檢查只看是否交齊。
  - 接手 skill 何時交回，寫在它自己的子情境中；orchestrator 再列舉一份，接手 skill 增減子情境時，兩份就對不上。
  - orchestrator 先替接手的 skill 設計，接手的 skill 依自身標準又設計一次，兩份對不上就須重做。
  - 抽取與成形切開，各自的標準只寫在一處。
  - derive 交給 form 寫過的內容，不再寫一次。

## Good Example

- 情境：一個出版書稿的 skill，它是 orchestrator。
  - 符合：交給校對後，只檢查每一章都交回了，就交給排版。
  - 符合：錯字由校對的 skill 依自身的標準檢查。
  - 符合：校對的 skill 交回做不下去的原因時，以它自己的子情境為條件，交給使用者。

```markdown
1. DELEGATE 執行本 skill 的 [`skills/proofread/SKILL.md`](skills/proofread/SKILL.md)。
   - 輸入：書稿
   - 交回：校對好的書稿
2. THINK 檢查每一章都交回了校對好的版本。
   - 對照：書稿的目錄
   - if：校對的 skill 依照它自己的子情境交回、到此結束
     - then：將交回的事交給使用者，到此結束。
   - if：前面以外、有章節未交回
     - then：帶著那幾章回到 Phase 1 Step 1。
3. DELEGATE 執行本 skill 的 [`skills/typeset/SKILL.md`](skills/typeset/SKILL.md)。
   - 輸入：校對好的書稿
   - 交回：排好版的 PDF
```

## Bad Example

- 情境：同一個 orchestrator。
  - 違反：收回校對好的書稿後，自行逐字再校一遍。
  - 後果：校對的 skill 已依自身的標準檢查過，這一遍只是多讀一次整本書。
  - 違反：交回做不下去的原因時，列舉校對的 skill 何時交回。
  - 後果：校對的 skill 之後新增「缺字型檔」也交回時，列舉中沒有它，就被當成章節未交回，重跑一次校對。

```markdown
1. DELEGATE 執行本 skill 的 [`skills/proofread/SKILL.md`](skills/proofread/SKILL.md)。
   - 輸入：書稿
   - 交回：校對好的書稿
2. THINK 逐字再校一遍校對好的書稿，找出漏改的錯字。
   - if：校對的 skill 交回做不下去的原因
     - then：將原因交給使用者，到此結束。
     - 例：原稿缺頁。
     - 例：原稿不是可讀的檔案。
     - 例：作者的批註與編輯的修改衝突。
   - if：前面以外、有漏改的錯字
     - then：帶著那幾處回到 Phase 1 Step 1。
3. DELEGATE 執行本 skill 的 [`skills/typeset/SKILL.md`](skills/typeset/SKILL.md)。
   - 輸入：校對好的書稿
   - 交回：排好版的 PDF
```

# Rule 8 - 交給其他 skill 時由同一個代理執行，只有多件獨立的工作才開子代理

- Level：MUST
- 將工作交給其他 skill 時，主行寫成下列兩種之一：
  - 「執行本 skill 的 `skills/<名稱>/SKILL.md`」。
  - 「執行同一層的 `../<名稱>/SKILL.md`」。
  - 反例：「開子代理執行…」。
- 同時處理多件各自獨立的工作時，才開子代理。
  - 一件工作開一個子代理。
  - 每個子代理在自己的工作副本上做。
  - 開子代理的步驟，在「目的：」寫明這個理由。
- 理由：
  - 同一個代理讀該 SKILL.md、依照該 SOP 做完，再回到交辦它的 skill 的下一步。
  - 前面定好的決定接得上；讀過的檔案不需重讀。
  - 子 skill 寫的「本 skill」，指該 SKILL.md 所在的資料夾。
  - 子 skill 最後的檢查對照自己的 `rules/` 與 `templates/`，不會混入交辦它的 skill 的規則。
  - 多件獨立的工作各在自己的工作副本上，不會改到同一份檔案。

## Good Example

- 情境：一個準備報稅的 skill，將收據分類交給子 skill。
  - 符合：同一個代理讀分類的 SKILL.md 並執行。
  - 符合：Phase 1 Step 1 定好的扣除項目接得上；分類最後對照的是 `skills/sort-receipts/rules/`。

```markdown
2. DELEGATE 執行本 skill 的 [`skills/sort-receipts/SKILL.md`](skills/sort-receipts/SKILL.md)。
   - 輸入：今年的收據
   - 交回：分好類的收據清單
```

## Bad Example

- 情境：同一步。
  - 違反：寫明開子代理。
  - 後果：子代理重讀一遍收據；Phase 1 Step 1 定好的扣除項目未寫進輸入，分類時未依照這些扣除項目。

```markdown
2. DELEGATE 開子代理執行本 skill 的 [`skills/sort-receipts/SKILL.md`](skills/sort-receipts/SKILL.md)。
   - 輸入：今年的收據
   - 交回：分好類的收據清單
```

# Rule 9 - 回頭會重做收不回的動作時，不回頭，到此結束

- Level：MUST
- 檢查步驟要回到的步驟與這一步之間，做過收不回的動作時，不得回頭。
  - 例：改寫了分支、發布了版本、寄出了信。
- 改為將問題與已做出的結果交回給交辦它的 skill，到此結束。
  - 無交辦它的 skill 時，交給使用者。
- 理由：
  - 回頭重做，會將收不回的動作再做一次。
  - 已做的那一次仍在，兩次疊在一起，比原本的問題更難收拾。

## Good Example

- 情境：一個發布套件的 skill，最後的檢查查到版號不符合規則。
  - 符合：版本已經發布、收不回，將問題交給使用者。

```markdown
3. DELEGATE 執行本 skill 的 [`scripts/publish.py`](scripts/publish.py)。
   - 輸入：
     - 建好的套件
     - Phase 1 Step 1 定的版號
   - 交回：
     - 發布的結果
     - 結束碼
4. THINK 逐條檢查發布的版本。
   - 對照：本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
   - if：版號不符合 [`rules/版號的規則.md`](rules/版號的規則.md)
     - then：將不符合的地方與發布的版號交給使用者，到此結束。
```

## Bad Example

- 情境：同一步。
  - 違反：不看收不回的動作，仍回到點名那份檔案的步驟。
  - 後果：回到 Phase 1 Step 1 改定版號，走到 Phase 1 Step 3 又發布一次；套件庫多了一個版本，錯的那個仍在。

```markdown
4. THINK 逐條檢查發布的版本。
   - 對照：本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
   - if：有不符合的
     - then：回到點名那份檔案的步驟。
```

# Rule 10 - 需要外面的 skill 時，在最上面寫明是哪一支，動手之前確認它在，不在就停下來

- Level：MUST
- 外觀 skill 的 SKILL.md 最上面，以 `compatibility` 寫明需要哪一支外面的 skill、用它做什麼。
  - 子 skill 用到的，也寫在外觀 skill。
  - 不超過 500 字。
  - 不需要外面的 skill 時，不寫這一行。
- 動手之前，檢查外面的 skill 讀得到。
  - 每一次執行都可能用到時，寫在外觀 skill 的第一步。
  - 只有某個子 skill 會用到時，寫在該子 skill 的第一步。
    - 其他的情境不受影響，照常執行。
- 讀不到時，寫出下列三件事，到此結束。
  - 外觀 skill 交給使用者；子 skill 交回給交辦它的 skill，由它交給使用者。
  - 三件事：缺了哪一支、應放在哪個資料夾、從哪裡取得。
- 不得自行代替缺的那一支做它的工作。
- 理由：
  - 使用者可能只裝了其中一支；做到一半才停，前面的工作都要重做。
  - 代理自行代替時，每次的結果都不同，使用者也不知道少了一支。

## Good Example

- 情境：一個將菜單寫成購物清單的 skill，食材的份量交給外面的 convert-units 換算。
  - 符合：最上面寫明需要 convert-units；每一次都要換算，所以外觀 skill 的第一步就確認它在。

```markdown
---
name: plan-groceries
description: 將一週的菜單寫成購物清單。拿到菜單，要出門採買時使用。
compatibility: 必須與 convert-units 放在同一個 skills 資料夾；食材的份量由 convert-units 換算。
---

# SOP

## Phase 1 -- 可以照著買的購物清單

1. THINK 檢查需要的外面的 skill 都在。
   - 對照：本 skill 最上面的 `compatibility`
   - 檢查項目：
     - 同一層的 [`../convert-units/SKILL.md`](../convert-units/SKILL.md) 讀得到。
   - if：有讀不到的
     - then：告訴使用者缺了哪一支、應放在哪個資料夾、從哪裡取得，到此結束。
```

## Bad Example

- 情境：同一個 skill。
  - 違反：未寫 `compatibility`，也未先確認，直接交給 convert-units。
  - 後果：使用者只裝了 plan-groceries；代理自行換算，這次將一杯麵粉算成 100 公克，下次算成 150 公克，買回來的份量不夠。

```markdown
---
name: plan-groceries
description: 將一週的菜單寫成購物清單。拿到菜單，要出門採買時使用。
---

# SOP

## Phase 1 -- 可以照著買的購物清單

1. DELEGATE 執行同一層的 [`../convert-units/SKILL.md`](../convert-units/SKILL.md)。
   - 輸入：菜單上的食材與份量
   - 交回：換算好的份量
```
