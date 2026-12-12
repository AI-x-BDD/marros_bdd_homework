# Rule 1 - 流程只寫在 SKILL.md 的 `# SOP`，一個 skill 只有這一份 SOP

- Level：MUST
- 流程只寫在 SKILL.md 的 `# SOP`；一個 skill 只有這一份 SOP，不另開 `sops/`，也不用入口表分派好幾份 SOP。
- 其他段落不寫流程或步驟。
- 理由：agent 照 `# SOP` 做事；流程分散在別處，就會漏做或做兩次。只有一份 SOP，這個 skill 的 `rules/`、`templates/` 就都是它要用的，最後的檢查不會讀到別份 SOP 的檔案。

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

# Rule 6 - 要走的 Phase 不同的情境，各拆成子 skill，規則、樣板和腳本各放一份

- Level：MUST
- 各情境要走的 Phase 不同時，每個情境寫成 `skills/` 底下的子 skill，外層寫成依情境交辦的指揮 skill；只差在某一步的輸入時，留在同一份 SOP。
- 每個子 skill 帶齊自己要用的規則、樣板和腳本，內容一樣也各放一份。
- 例外：指揮 skill 照它組合的 skill 的標準檢查時，直接讀那個 skill 的規則和樣板。
- 理由：分岔寫在同一份 SOP，用不到的那條路也佔 context；共用的檔案一改，別的情境也跟著變，現在一樣的之後也會各自改。檢查用的標準卻要跟著原本的改，另放一份就會過時。

## Good Example

- 一個寫合約的 skill：起草和修訂各是一個子 skill，外層的指揮 skill 依情境交給它們；兩邊都要的條款寫法各放一份。

```text
SKILL.md：指揮 skill，起草新的合約交給 draft-contract，修訂已簽的合約交給 revise-contract
skills/draft-contract/rules/條款的寫法.md
skills/revise-contract/rules/條款的寫法.md：現在和起草的一樣，各放一份
skills/revise-contract/rules/修訂的比對.md
```

## Bad Example

- 同一個 skill 的兩個子 skill 共用外層的條款寫法；之後替修訂改條款的寫法，起草也跟著變。

```text
SKILL.md：指揮 skill，起草新的合約交給 draft-contract，修訂已簽的合約交給 revise-contract
rules/條款的寫法.md：兩個子 skill 都點名
skills/revise-contract/rules/修訂的比對.md
```
