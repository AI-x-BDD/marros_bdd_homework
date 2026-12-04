# Rule 1 - 流程只寫在 `# SOP`，`# SOP` 底下只放 Phase

- Level：MUST
- SKILL.md 的流程只寫在 `# SOP`，其他段落不寫流程或步驟。
- `# SOP` 底下只有 Phase，不放其他段落或說明文字。
- 理由：agent 照 `# SOP` 做事；流程分散在別處，就會漏做或做兩次。

## Good Example

- 一個寫週報的 skill：流程從 `# SOP` 開始，底下直接是 Phase。

```markdown
# SOP

## Phase 1 -- 寄給主管的週報
```

## Bad Example

- 同一份 SKILL.md 在 `# SOP` 前面多了「開始前」一段，把讀資料的動作寫在流程外面。

```markdown
## 開始前

先讀這週的 commit 和行事曆。

# SOP

## Phase 1 -- 寄給主管的週報
```

# Rule 2 - Phase 標題寫成 `## Phase N -- <這個 Phase 交出的成果>`

- Level：MUST
- N 從 1 起連號，`--` 前後各空一格。
- `--` 後面寫這個 Phase 結束時交出的成果，只讀標題就知道交出什麼；不寫「準備」「撰寫」這類只說在做什麼的詞。

## Good Example

- 一個翻譯文件的 skill 的第一個 Phase：標題照格式，寫出交出的是術語一致的譯文。

```markdown
## Phase 1 -- 術語一致的譯文
```

## Bad Example

- 同一個 Phase，標題沒照格式，也只說在翻譯，看不出交出什麼。

```markdown
## 第一階段：翻譯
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
