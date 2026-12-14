# 規則的分工

```mermaid
flowchart TD
  S["SOP 的結構"] --> P["SOP 的位置"]
  S --> T["Phase 的標題"]
  S --> N["Phase 內的敘述"]
  S --> O["Phase 的順序"]
  S --> C["情境的拆分"]
  P --> R1["Rule 1：只寫在 # SOP，一個 skill 一份"]
  T --> R2["Rule 2：標題寫交出的成果"]
  R2 -->|"最後一個 Phase 另須"| R5["Rule 5：標題寫整個 skill 的交付物"]
  N --> R3["Rule 3：最多一句主敘述"]
  O --> R4["Rule 4：只用前面 Phase 的成果"]
  C --> R6["Rule 6：要走的 Phase 不同，拆成子 skill"]
```

# Rule 1 - 流程只寫在 SKILL.md 的 `# SOP`，一個 skill 只有這一份 SOP

- Level：MUST
- 流程只寫在 SKILL.md 的 `# SOP`。
  - 其他段落不得寫流程或步驟。
- 一個 skill 只有這一份 SOP。
  - 反例：另開 `sops/`。
  - 反例：以入口表分派多份 SOP。
- 理由：
  - 代理依照 `# SOP` 做事；流程分散在別處，就會漏做或做兩次。
  - 只有一份 SOP，這個 skill 的 `rules/`、`templates/` 都是它要用的。
  - 最後的檢查不會讀到其他 SOP 的檔案。

## Good Example

- 情境：一個寫週報的 skill。
  - 符合：讀資料的動作也寫成 `# SOP` 中的步驟。

```markdown
# SOP

## Phase 1 -- 寄給主管的週報

1. THINK 從本週的 commit 與行事曆，整理出完成的工作。
   - 目的：作為週報的項目
```

## Bad Example

- 情境：同一份 SKILL.md。
  - 違反：在 `# SOP` 前面多了「開始前」一段，讀資料的動作寫在流程外面。
  - 後果：代理從 `# SOP` 開始做，未讀行事曆，週報漏了會議中完成的工作。

```markdown
## 開始前

先讀本週的 commit 與行事曆。

# SOP

## Phase 1 -- 寄給主管的週報
```

# Rule 2 - Phase 標題寫出這個 Phase 交出的成果

- Level：MUST
- 標題寫這個 Phase 結束時交出的成果。
  - 只讀標題，就知道交出什麼。
  - 反例：「準備」「撰寫」這類只說在做什麼的詞。

## Good Example

- 情境：一個畫產線工站流程圖的 skill，第一個 Phase。
  - 符合：標題寫出交出的是標好節拍時間的工站清單。

```markdown
## Phase 1 -- 標好節拍時間的工站清單
```

## Bad Example

- 情境：同一個 Phase。
  - 違反：標題只說在收集資料。
  - 後果：讀者無法判斷這個 Phase 交出什麼，也無法判斷是否做完。

```markdown
## Phase 1 -- 收集工站資料
```

# Rule 3 - Phase 底下最多一句主敘述，其餘只有步驟

- Level：MUST
- Phase 標題與第一個步驟之間，最多一句主敘述。
- 主敘述不得寫動作。
  - 要做的事都寫成步驟。

## Good Example

- 情境：一個修不穩定測試的 skill，Phase 2。
  - 符合：標題下直接是步驟。

```markdown
## Phase 2 -- 連跑 50 次都通過的測試

1. WRITE 將測試中等待固定秒數的地方，改為等到畫面出現為止。
   - 目的：使測試不受機器快慢影響
```

## Bad Example

- 情境：同一個 Phase。
  - 違反：步驟前寫了兩句，第二句藏了一個未編號的動作。
  - 後果：代理只執行編號的步驟，修完未多跑幾次，不穩定的測試仍留在 CI。

```markdown
## Phase 2 -- 連跑 50 次都通過的測試

原因在 Phase 1 已經找到，這裡動手修。修完記得多跑幾次。

1. WRITE 將測試中等待固定秒數的地方，改為等到畫面出現為止。
   - 目的：使測試不受機器快慢影響
```

# Rule 4 - Phase 依序排列，每個 Phase 只用前面 Phase 的成果

- Level：MUST
- Phase 依執行的順序排列。
- 每個 Phase 用到的成果，都由前面的 Phase 交出。

## Good Example

- 情境：一個寫發布說明的 skill，三個 Phase。
  - 符合：先列出 commit，再整理成改動清單，最後寫成發布說明。
  - 符合：每個 Phase 使用前一個 Phase 的成果。

```markdown
## Phase 1 -- 上次發布後的 commit 清單
## Phase 2 -- 整理好的改動清單
## Phase 3 -- 寄給使用者的發布說明
```

## Bad Example

- 情境：同樣三個 Phase。
  - 違反：前兩個對調。
  - 後果：Phase 1 整理改動要用的 commit 清單，到 Phase 2 才交出。

```markdown
## Phase 1 -- 整理好的改動清單
## Phase 2 -- 上次發布後的 commit 清單
## Phase 3 -- 寄給使用者的發布說明
```

# Rule 5 - 最後一個 Phase 的標題寫出整個 skill 的交付物

- Level：MUST
- 最後一個 Phase 交出的成果，就是這個 skill 交給使用者的交付物。
- 標題寫出交付物的全部。
  - 反例：只寫交付物的其中一部分。
- 理由：只看最後一個標題，就知道做完會拿到什麼。

## Good Example

- 情境：一個寫資料庫遷移的 skill，最後一個 Phase。
  - 符合：標題寫出交付的是套用到正式資料庫、驗證過的遷移。

```markdown
## Phase 3 -- 套用到正式資料庫、驗證過的遷移
```

## Bad Example

- 情境：同一個 Phase。
  - 違反：標題只寫出遷移腳本。
  - 後果：讀者以為交付的是腳本，不知道遷移已經套用到正式資料庫。

```markdown
## Phase 3 -- 寫好的遷移腳本
```

# Rule 6 - 要走的 Phase 不同的情境，各拆成子 skill

- Level：MUST
- 各情境要走的 Phase 不同時，每個情境寫成 `skills/` 底下的子 skill。
  - 外層 skill 寫成依情境交辦的 orchestrator。
  - 例外：只差在某一步的輸入時，留在同一份 SOP。
- 須由使用者先決定才能往下的地方，決定之前與之後算兩個情境。
  - 前一個子 skill 交出要使用者決定的內容，到此結束。
  - 使用者決定後，外層 skill 再交給後一個子 skill。
- 理由：
  - 分岔寫在同一份 SOP，用不到的那條路也佔 context。
  - 被跳過的 Phase 交不出成果，後面的步驟就須寫兩種來源。
  - 要使用者決定的地方拆開，兩個子 skill 都從頭做到尾，不需停下來等使用者。

## Good Example

- 情境：一個寫合約的 skill。
  - 符合：起草與修訂要走的 Phase 不同，各是一個子 skill。
  - 符合：外層 skill 依情境交給它們。

```text
SKILL.md：orchestrator；起草新的合約交給 draft-contract，修訂已簽的合約交給 revise-contract
skills/draft-contract/SKILL.md：Phase 1 擬好的條款；Phase 2 排好版的合約
skills/revise-contract/SKILL.md：Phase 1 比對好的修訂條款；Phase 2 排好版的合約
```

## Bad Example

- 情境：同一個 skill。
  - 違反：起草與修訂寫在同一份 SOP。
  - 後果：起草須跳過比對條款的 Phase；排版的 Phase 還須分辨條款來自哪一個 Phase。

```text
SKILL.md 的 # SOP：
Phase 1 擬好的條款：只有起草要做
Phase 2 比對好的修訂條款：只有修訂要做，起草時跳過
Phase 3 排好版的合約：條款來自 Phase 1 或 Phase 2
```
