# 規則的分工

```mermaid
flowchart TD
  E["示範"] --> F["本體的格式"]
  E --> P["好壞的對照"]
  E --> B["本體的內容"]
  E --> S["情境的來源"]
  E --> K["示範的種類"]
  F --> R1["Rule 1：外層的反引號比內層多"]
  P --> R2["Rule 2：同一個情境的對照組"]
  B --> R3["Rule 3：不放無關或重複的內容"]
  S --> R4["Rule 4：不引用其他 skill"]
  K --> R5["Rule 5：涵蓋每一種產出"]
```

# Rule 1 - 示範的本體中有 code block 時，外層的反引號比內層多

- Level：MUST
- 示範的本體中有 code block 時，包住本體的外層反引號比內層多。
  - 例：外層四個，內層三個。
- 理由：
  - 外層與內層的反引號數量相同時，內層的結尾會關閉外層。
  - 示範後面的 RuleFile 內容也跟著錯亂。

## Good Example

- 情境：一個寫 API 文件的 skill，一條規則的壞示範，本體中有 code block。
  - 符合：外層四個反引號包住內層三個。

````markdown
## Bad Example

- 情境：查詢訂單的端點。
  - 違反：只列出端點，未寫參數。
  - 後果：呼叫的人不知道要傳哪些參數。

```markdown
- GET /orders/{id}
```
````

## Bad Example

- 情境：同一組示範。
  - 違反：外層與內層都用三個反引號。
  - 後果：內層的結尾關閉了外層；最後一行反引號又開了新的 code block，吞掉後面的內容。

````markdown
```markdown
## Bad Example

- 情境：查詢訂單的端點。
  - 違反：只列出端點，未寫參數。
  - 後果：呼叫的人不知道要傳哪些參數。

```markdown
- GET /orders/{id}
```
```
````

# Rule 2 - 好壞示範是同一個情境的對照組

- Level：MUST
- 好壞示範使用同一個情境、同一批資料。
  - 資料取自目標 skill 實際會處理的工作。
- 壞示範只在這條規則管的地方改壞，其餘不變。
  - 壞示範只違反這一條規則。
- 好示範符合同一份 RuleFile 的全部規則。
- 資料寫具體的名稱與數值。
  - 反例：`ClassA`、`foo`、`<description>` 這類佔位。

## Good Example

- 情境：一個寫 commit 訊息的 skill，一條規則。
  - 符合：好壞示範是同一次改動，只差在型別。
  - 符合：兩者的差異就是這條規則。

````markdown
## Good Example

- 情境：本次新增了功能。
  - 符合：型別用 `feat`。

```text
feat(stock-watch): search instruments by code or name
```

## Bad Example

- 情境：同一次改動。
  - 違反：型別用了 `fix`。
  - 後果：CHANGELOG 將新功能算成修 bug。

```text
fix(stock-watch): search instruments by code or name
```
````

## Bad Example

- 情境：同一組示範。
  - 違反：壞示範換成佔位的寫法。
  - 後果：看不出本次改了什麼，也無法判斷型別錯在哪裡。

````markdown
## Good Example

- 情境：本次新增了功能。
  - 符合：型別用 `feat`。

```text
feat(stock-watch): search instruments by code or name
```

## Bad Example

- 情境：同一次改動。
  - 違反：型別用錯。

```text
fix: <description>
```
````

# Rule 3 - 示範不放與這條規則無關或重複的內容

- Level：SHOULD
- 示範的本體只放這條規則管的那一段。
  - 與這條規則無關的部分，不應放入。
- 同一份 RuleFile 中，各條規則的示範換用不同的情境。
  - 不應重複同一段本體。
- 理由：
  - 重複與無關的本體多佔 context，卻未多示範什麼。
  - 情境換過，讀者才可判斷規則適用的範圍。

## Good Example

- 情境：一個畫類別圖的 skill，「依賴介面」規則。
  - 符合：類別圖只畫 `CollectionJob`、`QuoteSource` 介面與它的實作。

```mermaid
classDiagram
  class QuoteSource {
    <<interface>>
    +fetch() FetchedResponse
  }
  CollectionJob --> QuoteSource
  TpexQuoteClient ..|> QuoteSource
```

## Bad Example

- 情境：同一條規則。
  - 違反：連 `CollectionJob` 的其他屬性與 `TpexQuoteClient` 的父類別都畫進來。
  - 後果：讀者須自行找出哪一段在示範依賴介面。

```mermaid
classDiagram
  class QuoteSource {
    <<interface>>
    +fetch() FetchedResponse
  }
  class CollectionJob {
    +label
    +parse
    +save
  }
  CollectionJob --> QuoteSource
  TpexQuoteClient ..|> QuoteSource
  TpexQuoteClient --|> OpenApiClient
```

# Rule 4 - 示範不引用其他 skill 的內容

- Level：SHOULD
- 示範的情境自行撰寫。
  - 不應引用其他 skill 的 SKILL.md 或 RuleFile。
- 須以一個 skill 作為情境時，寫一個說得出在做什麼的虛構 skill。
  - 例：「一個寫發布說明的 skill」。
- 理由：
  - 引用的 skill 一改，示範就過時，須回來跟著修改。
  - 兩個 skill 也因此綁在一起。

## Good Example

- 情境：一組示範的說明。
  - 符合：寫一個虛構的、寫發布說明的 skill，不需知道 repo 中有哪些 skill。

```markdown
## Good Example

- 情境：一個寫發布說明的 skill，最後一個 Phase。
  - 符合：標題寫出寄給使用者的發布說明。
```

## Bad Example

- 情境：同一組示範。
  - 違反：改為引用 `write-release-notes` 這個 skill 現在的 Phase 標題。
  - 後果：該 skill 的 Phase 一改，這裡就須跟著修改。

```markdown
## Good Example

- 情境：`write-release-notes` 現在的最後一個 Phase。
  - 符合：標題寫出寄給使用者的發布說明。
```

# Rule 5 - 示範涵蓋目標 skill 會產出的每一種產出

- Level：SHOULD
- 目標 skill 的產出有兩種時，兩條以上規則的 RuleFile，兩種示範都至少有一個。
  - 具體的個案，例：一張工單、一份報告。
  - 抽象的結構，例：流程、狀態圖、對照表、資料表綱要。
- 目標 skill 的產出事先無法確定時，兩種都示範。
  - 例：製作 skill 的 skill。
- 目標 skill 只產出其中一種時，示範都用那一種。
- 理由：
  - 示範只有一種，讀者會以為規則只管那一種產出，寫另一種時就不依照規則。
  - skill 不會產出的那一種放進示範，只是多佔 context。

## Good Example

- 情境：一個寫產線作業手冊的 skill，產出文字的作業說明與點檢對照表。
  - 符合：三條規則的示範有兩段作業說明，與一張點檢對照表。

```text
這個 skill 的產出：文字的作業說明、點檢對照表
Rule 1 的示範：換模作業說明的一段
Rule 2 的示範：射出機的點檢對照表
Rule 3 的示範：停機處理說明的一段
```

## Bad Example

- 情境：同一個 skill。
  - 違反：三條規則的示範都是文字的作業說明。
  - 後果：讀者以為規則只管文字，寫點檢對照表時就不依照規則。

```text
這個 skill 的產出：文字的作業說明、點檢對照表
Rule 1 的示範：換模作業說明的一段
Rule 2 的示範：開機作業說明的一段
Rule 3 的示範：停機處理說明的一段
```
