# Rule 1 - 回頭寫在做判斷的 THINK 或 ASK，並寫明條件和去向

- Level：MUST
- 要回頭時，在做判斷的 THINK 或 ASK 步驟寫明條件和要回到的步驟。
- 去向是會讓結果改變的那一步；重寫只會寫出同一份設計時，回到設計的那一步。
- 理由：沒寫去向，agent 不知道從哪裡重做；回到只會照抄設計的步驟，就會一直繞圈。

## Good Example

- 一個畫設備狀態圖的 skill 檢查畫好的圖：寫明有走不出去的狀態時，回到列出轉換的那一步。

```markdown
3. THINK 檢查每個狀態都有往外的轉換。
   - 如果有走不出去的狀態，就回到 Phase 1 Step 2 補列轉換。
```

## Bad Example

- 同一步只說有問題就修正，沒寫回到哪一步重做。

```markdown
3. THINK 檢查每個狀態都有往外的轉換。
   - 如果有問題，就修正。
```

# Rule 2 - 只在先後交付的兩個交付物之間用 ASK

- Level：MUST
- skill 只有一個交付物時，做完交付再請使用者看，中途不用 ASK。
- skill 依序交出兩個以上的交付物，而且後一個建立在前一個上時，在前一個交出後用 ASK，等使用者確認才往下。
- 分析和依它擬的方案，不算先後兩個交付物。兩者合成一份，在動手改交付物之前只用一個 ASK 一起確認，不在分析交出後先問一次。
- ASK 附上要使用者決定的交付物。
- 理由：中途停下來，使用者要多等一輪；只有後面的工作建立在前面的交付物上時，先確認才不會白做。分析和方案分開問，使用者要多等一輪，也看不出問題和解法怎麼綁在一起；擬方案還沒動到交付物，所以在動手前問一次，一樣不會白做。

## Good Example

- 一個寫資料庫遷移的 skill 先交遷移腳本，再交套用好的資料庫；套用建立在腳本上，所以腳本寫好就 ASK。

```markdown
2. WRITE 把遷移寫成 `migrations/0007_加上會員等級.sql`。
3. ASK 附上遷移腳本，請使用者確認。
   - 如果使用者確認，就往下套用到正式資料庫。
   - 如果要修改，就回到 Phase 1 Step 2。
```

## Bad Example

- 同一個 skill 在決定欄位後、還沒寫腳本時就 ASK；欄位清單不是交付物，使用者得多等一輪，看到的也不是要確認的腳本。

```markdown
1. THINK 決定要加的欄位和預設值。
2. ASK 列出要加的欄位，請使用者確認後才寫遷移。
```

# Rule 3 - DELEGATE 寫明交給誰、要它交回什麼

- Level：MUST
- 寫出交給哪個 script 或 skill。
- 寫出要它交回什麼。

## Good Example

- 一個升級套件的 skill 把跑測試交給 script，並寫明交回失敗的測試清單。

```markdown
3. DELEGATE 交給 `scripts/run_tests.sh` 跑完整測試，交回失敗的測試清單。
```

## Bad Example

- 同一步沒寫交給哪個 script，也沒寫要交回什麼。

```markdown
3. DELEGATE 交給腳本處理測試。
```

# Rule 4 - 最後一個 Phase 的最後一步，是對照規則或設計檢查交付物的 THINK

- Level：SHOULD
- 交付前的最後一步是 THINK，對照規則或設計逐條檢查交付物。
- 理由：這是交付前最後一道關卡，使用者拿到的交付物都對照過規則或設計。

## Good Example

- 一個寫 API 文件的 skill 寫完文件，最後一步對照程式裡的路由檢查。

```markdown
3. WRITE 把端點說明寫進 `docs/api.md`。
4. THINK 對照程式裡的路由，逐條檢查 `docs/api.md`。
   - 如果有端點漏寫或參數不符，就回到 Phase 1 Step 3。
```

## Bad Example

- 同一段流程寫完就結束，交付的文件沒有對照過路由。

```markdown
3. WRITE 把端點說明寫進 `docs/api.md`。
```

# Rule 5 - DELEGATE 交回的成果，自己檢查過才往下用

- Level：MUST
- DELEGATE 的下一步是 THINK，對照這個 skill 自己的需求或設計，檢查交回的成果。
- 接連幾個 DELEGATE 交回的成果彼此不用時，由緊接在後的同一步 THINK 一起檢查。
- 接手的 skill 自己檢查過，也不省掉這一步。
- 理由：檢查的責任不外包；交回的成果要往下用、要交給使用者，出錯時負責的是委派的一方。彼此不用的成果放到同一步檢查，沒有哪一個是沒檢查就拿去用的。

## Good Example

- 一個寫發布說明的 skill 把英文版和日文版的翻譯各交出去；兩個譯本彼此不用，拿回後由同一步對照中文版一起檢查。

```markdown
4. DELEGATE 把發布說明交給翻譯文件的 skill，交回英文版。
5. DELEGATE 把發布說明交給翻譯文件的 skill，交回日文版。
6. THINK 對照中文版，檢查英文版和日文版的每個條目都譯到了。
   - 如果英文版有漏的，就帶著漏掉的條目回到 Phase 1 Step 4。
   - 如果日文版有漏的，就帶著漏掉的條目回到 Phase 1 Step 5。
```

## Bad Example

- 同一段流程拿到兩個譯本就往下用；有沒有漏譯，全靠接手的 skill。

```markdown
4. DELEGATE 把發布說明交給翻譯文件的 skill，交回英文版。
5. DELEGATE 把發布說明交給翻譯文件的 skill，交回日文版。
```

# Rule 6 - 對照 skill 自己規則的檢查，同時看 `rules/` 和 `templates/`

- Level：MUST
- 檢查步驟要對照這個 skill 自己的規則時，寫成對照 `rules/` 和 `templates/` 底下的全部檔案，不只寫 `rules/`。
- 這個 skill 還沒有 `templates/` 時，也照樣寫。
- 理由：產出檔的結構可能從 RuleFile 搬進樣板；只看 `rules/` 的檢查，結構一搬走就不再檢查，也沒有人會發現。

## Good Example

- 一個寫面試評估的 skill 的最後一步：同時對照 `rules/` 和 `templates/`，評估表少了一個區塊也檢查得出來。

```markdown
3. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查面試評估。
   - 如果有不符合的，就回到點名那份檔案的步驟。
```

## Bad Example

- 同一步只對照 `rules/`；評估表的區塊寫在 `templates/面試評估.md`，少了一個區塊也檢查不出來。

```markdown
3. THINK 對照本 skill `rules/` 底下的全部 RuleFile，逐條檢查面試評估。
   - 如果有不符合的，就回到點名那份 RuleFile 的步驟。
```

# Rule 7 - orchestrator 只組合 skill；抽取和成形分開的工作，由 derive 交給 form；同一個動作只做一次

- Level：MUST
- orchestrator 是專門組合其他 skill 的 skill：決定交給哪個 skill、交什麼，檢查每一項都交出去也交回了，和使用者確認。
  - 不自己產出交付物。
  - 不照接手的 skill 的標準，重做它做過的檢查。
  - 不在交給 derive 的前後，又把同一份產出交給它會交給的 form，除非要 form 做的是另一件事。
- 一件工作分成抽取和成形兩段時，拆成 derive 和 form 一對 skill：
  - derive 從目標抽取、整理出要寫的內容，交給 form 寫，收回後做自己那一段，例如把步驟改為點名寫好的檔案；不自己寫 form 管的產出，也不重做 form 的檢查。
  - form 照自己的標準，把交來的內容寫成一種產出，檢查過再交回；不決定要寫什麼內容、寫完交給誰。
- 工作沒有抽取和成形之分的 skill，不拆成 derive 和 form。
- 要照別的 skill 的標準做事時，直接讀那個 skill 的檔案，不另抄一份。
- 放在別的 skill 底下的 orchestrator，名稱結尾加 `-orchestrator`；最外層給人呼叫的不加，skill 系統認得的是它原本的名稱。
- 理由：orchestrator 只管組合，產出的標準留在接手的 skill，交接的檢查只看有沒有交齊；抽取和成形切開，各自的標準只寫在一處，derive 交給 form 寫過的，也不再寫一次。抄來的標準不會跟著原本的改。

## Good Example

- 一個出版書稿的 skill：外層的 orchestrator 交給校對，只檢查每一章都交回了，就交給排版；錯字由校對的 skill 照它的標準檢查。

```markdown
1. DELEGATE 執行本 skill 的 `skills/proofread/SKILL.md`，把書稿交給它，交回校對好的書稿。
2. THINK 對照書稿的目錄，檢查每一章都交回了校對好的版本。
   - 如果有章節沒交回，就帶著那幾章回到 Phase 1 Step 1。
3. DELEGATE 執行本 skill 的 `skills/typeset/SKILL.md`，把校對好的書稿交給它，交回排好版的 PDF。
```

## Bad Example

- 同一個 orchestrator 收回校對好的書稿後，自己逐字再校一遍；校對的 skill 已經照它的標準檢查過，這一遍只是多讀一次整本書。

```markdown
1. DELEGATE 執行本 skill 的 `skills/proofread/SKILL.md`，把書稿交給它，交回校對好的書稿。
2. THINK 逐字再校一遍校對好的書稿，找出漏改的錯字。
   - 如果有漏改的錯字，就帶著那幾處回到 Phase 1 Step 1。
3. DELEGATE 執行本 skill 的 `skills/typeset/SKILL.md`，把校對好的書稿交給它，交回排好版的 PDF。
```

# Rule 8 - 交給其他 skill 時由同一個代理照做，只有好幾件獨立的工作才開子代理

- Level：MUST
- 把工作交給其他 skill 時，DELEGATE 寫「執行本 skill 的 `skills/<名稱>/SKILL.md`」或「執行同一層的 `../<名稱>/SKILL.md`」，不寫「開子代理」。
- 只有同時處理好幾件各自獨立的工作時才開子代理，一件開一個，各在自己的工作副本上做；開子代理的步驟寫明這個理由。
- 理由：同一個代理讀那份 SKILL.md，照它的 SOP 做完，再回到交辦它的 skill 的下一步；前面定好的決定接得上，讀過的檔案也不必重讀。子 skill 寫的「本 skill」，指那份 SKILL.md 所在的資料夾，它最後的檢查對照的是自己的 `rules/` 和 `templates/`，不會混到交辦它的 skill 的規則。好幾件獨立的工作各在自己的工作副本上，不會改到同一份檔案。

## Good Example

- 一個準備報稅的 skill，把收據分類交給子 skill：同一個代理讀分類的 SKILL.md 照做，Phase 1 Step 1 和使用者定好的扣除項目接得上，分類最後對照的是 `skills/sort-receipts/rules/`。

```markdown
2. DELEGATE 執行本 skill 的 `skills/sort-receipts/SKILL.md`，把今年的收據交給它，交回分好類的收據清單。
```

## Bad Example

- 同一步寫明開子代理；子代理重讀一遍收據，Phase 1 Step 1 定好的扣除項目，交辦這句話沒寫到，分類時就沒照著分。

```markdown
2. DELEGATE 開子代理執行本 skill 的 `skills/sort-receipts/SKILL.md`，把今年的收據交給它，交回分好類的收據清單。
```

# Rule 9 - ASK 不因為叫不到使用者而略過，在子代理裡就交回給叫它的一方

- Level：MUST
- ASK 不寫讓它略過、自己定案的子情境，例如「沒有使用者可問的，不問」「在子代理裡，照建議往下」。
- 可以不問的子情境只有兩種，都是使用者自己給過答案：
  - 使用者交代做完再審：照產物往下，把沒經確認的決定列進最後交給使用者審查的結果。
  - 使用者在這次對話已經答過同一個問題：照使用者的答案往下，答案列進交給使用者的結果。
- 在子代理裡執行、叫不到詢問工具時，ASK 照樣停在這一步，把要確認的產物交回給叫它的一方，由那一方問使用者。
  - SOP 不為子代理另寫分岔。
- 理由：子代理略過 ASK、自己定案，使用者沒確認過的決定就一路做進交付物。叫它的一方叫得到使用者，產物交回給它，確認才回得到使用者手上。

## Good Example

- 一個排值班表的 skill，先交排好的值班表，再寄出給每位護理師的班表通知：ASK 只有兩個子情境，要調整就回頭，做完再審就不問。

```markdown
3. ASK 附上排好的值班表，請使用者確認。
   - 如果要調整，就帶著使用者的說法回到 Phase 1 Step 2。
   - 如果使用者交代做完再審，就不問，照排好的值班表往下，把沒經確認的排法列進最後交給使用者審查的結果。
```

## Bad Example

- 同一步多了在子代理裡就不問的子情境；子代理自己定了排法寫進檔案，使用者沒確認過的值班表就寄了出去。

```markdown
3. ASK 附上排好的值班表，請使用者確認。
   - 如果要調整，就帶著使用者的說法回到 Phase 1 Step 2。
   - 如果使用者交代做完再審，就不問，照排好的值班表往下，把沒經確認的排法列進最後交給使用者審查的結果。
   - 如果在子代理裡、沒人可問，就不問，照排好的寫進檔案。
```
