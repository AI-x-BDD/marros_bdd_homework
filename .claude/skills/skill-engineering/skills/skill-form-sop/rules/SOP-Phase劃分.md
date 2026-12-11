# Rule 1 - 流程只寫在 `# SOP`

- Level：MUST
- 流程只寫在 `# SOP`：一個入口的 skill 寫在 SKILL.md，多個入口的寫在各入口的 `sops/<入口>.md`。
- 其他段落不寫流程或步驟；多個入口的 SKILL.md 只放入口表。
- 理由：agent 照 `# SOP` 做事；流程分散在別處，就會漏做或做兩次。

## Good Example

- 一個寫週報的 skill：讀資料的動作也寫成 `# SOP` 裡的步驟。

```markdown
# SOP

## Phase 1 -- 寄給主管的週報

1. THINK 從這週的 commit 和行事曆，整理出完成的工作。
```

## Bad Example

- 同一份 SKILL.md 在 `# SOP` 前面多了「開始前」一段，把讀資料的動作寫在流程外面。

```markdown
## 開始前

先讀這週的 commit 和行事曆。

# SOP

## Phase 1 -- 寄給主管的週報
```

# Rule 2 - Phase 標題寫出這個 Phase 交出的成果

- Level：MUST
- 標題寫這個 Phase 結束時交出的成果，只讀標題就知道交出什麼。
- 不寫「準備」「撰寫」這類只說在做什麼的詞。

## Good Example

- 一個畫產線工站流程圖的 skill 的第一個 Phase：標題寫出交出的是標好節拍時間的工站清單。

```markdown
## Phase 1 -- 標好節拍時間的工站清單
```

## Bad Example

- 同一個 Phase，標題只說在收集資料，看不出交出什麼。

```markdown
## Phase 1 -- 收集工站資料
```

# Rule 3 - Phase 底下最多一句主敘述，其餘只有步驟

- Level：MUST
- Phase 標題和第一個步驟之間，最多一句主敘述。
- 主敘述不寫動作，要做的事都寫成步驟。

## Good Example

- 一個修不穩定測試的 skill 的 Phase 2：標題下直接是步驟。

```markdown
## Phase 2 -- 連跑 50 次都通過的測試

1. WRITE 把測試裡等待固定秒數的地方，改成等到畫面出現為止。
```

## Bad Example

- 同一個 Phase 在步驟前寫了兩句，第二句還藏了一個沒編號的動作。

```markdown
## Phase 2 -- 連跑 50 次都通過的測試

原因在 Phase 1 已經找到，這裡動手修。修完記得多跑幾次。

1. WRITE 把測試裡等待固定秒數的地方，改成等到畫面出現為止。
```

# Rule 4 - Phase 依序排列，每個 Phase 只用前面 Phase 的成果

- Level：MUST
- Phase 照執行的順序排列。
- 每個 Phase 用到的成果，都由前面的 Phase 交出。

## Good Example

- 一個寫發布說明的 skill 的兩個 Phase：先整理改動，再寫成發布說明，後一個用前一個的成果。

```markdown
## Phase 1 -- 整理好的改動清單
## Phase 2 -- 寄給使用者的發布說明
```

## Bad Example

- 同樣兩個 Phase，發布說明排在前面；Phase 1 要用的改動清單，到 Phase 2 才交出。

```markdown
## Phase 1 -- 寄給使用者的發布說明
## Phase 2 -- 整理好的改動清單
```

# Rule 5 - 最後一個 Phase 的標題寫出整個 skill 的交付物

- Level：MUST
- 最後一個 Phase 交出的成果，就是這個 skill 交給使用者的交付物，標題寫的是它的全部，不只是其中一部分。
- 理由：只看最後一個標題，就知道做完會拿到什麼。

## Good Example

- 一個寫資料庫遷移的 skill 的最後一個 Phase：標題寫出交付的是套用到正式資料庫、驗證過的遷移。

```markdown
## Phase 3 -- 套用到正式資料庫、驗證過的遷移
```

## Bad Example

- 同一個 Phase，標題只寫出遷移腳本，沒寫出交付的是已經套用的遷移。

```markdown
## Phase 3 -- 寫好的遷移腳本
```

# Rule 6 - 情境不同、要走的 Phase 也不同時，拆成各自的入口

- Level：MUST
- 依使用者的情境要跳過 Phase，或各情境走的 Phase 不同時，每個情境寫成自己的 SOP，SKILL.md 用入口表分派。
- 各情境走的 Phase 都一樣、只差在某一步的輸入時，留在同一份 SOP。
- 各入口共用的規則、樣板和腳本放在同一個 skill，各份 SOP 都點名。
- 理由：分岔寫在 Phase 裡，執行時整份 SOP 都讀進來，用不到的那條路也佔 context；被跳過的 Phase 交不出成果，後面的步驟就得寫兩種來源，檢查也得分兩種情況。

## Good Example

- 一個寫合約的 skill：修訂已簽的合約要先比對要改的條款，起草新的合約不用，兩種情境各走自己的 SOP。

```markdown
# 入口

| 使用者要 | 照這份 SOP 做 |
|---|---|
| 起草新的合約 | `sops/起草.md` |
| 修訂已簽的合約 | `sops/修訂.md` |
```

## Bad Example

- 同一個 skill 把兩種情境寫在同一份 SOP，起草新的合約時跳過 Phase 1；Phase 2 起草條款時，就得同時寫「依使用者的需求，或確認的修訂條款」兩種來源。

```markdown
## Phase 1 -- 使用者確認的修訂條款

1. THINK 判斷這次是起草新的合約，還是修訂已簽的合約。
   - 如果是起草新的合約，就跳到 Phase 2。
```
