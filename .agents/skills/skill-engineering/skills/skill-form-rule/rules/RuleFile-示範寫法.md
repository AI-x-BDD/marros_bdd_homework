# Rule 1 - 示範本體裡有 code block 時，外層的反引號比內層多

- Level：MUST
- 示範的本體裡還有 code block 時，包住本體的外層反引號比內層多，例如外層四個、內層三個。
- 理由：外層和內層一樣多，內層的結尾就會把外層關掉，示範後面的 RuleFile 內容也跟著亂掉。

## Good Example

- 一個寫 API 文件的 skill 一條規則的壞示範，本體裡有 code block：外層四個反引號包住內層三個。

````markdown
## Bad Example

- 只列出端點，沒寫參數。

```markdown
- GET /orders/{id}
```
````

## Bad Example

- 同一組示範，外層和內層都用三個反引號；內層的結尾就把外層關掉，最後那行反引號又開了新的 code block，把後面的內容都吞進去。

````markdown
```markdown
## Bad Example

- 只列出端點，沒寫參數。

```markdown
- GET /orders/{id}
```
```
````

# Rule 2 - 好壞示範是同一個情境的對照組

- Level：MUST
- 好壞示範用同一個情境、同一批資料，資料取自目標 skill 實際會處理的工作。
- 壞示範只在這條規則管的地方改壞，其餘照舊，所以只違反這一條規則；好示範符合同一份 RuleFile 的所有規則。
- 資料寫具體的名稱和數值，不用 `ClassA`、`foo`、`<description>` 這類佔位。

## Good Example

- 一個寫 commit 訊息的 skill 的一條規則：好壞示範是同一次改動，只差在型別，差異就是這條規則。

````markdown
## Good Example

- 這次加了新功能，型別用 `feat`。

```text
feat(stock-watch): search instruments by code or name
```

## Bad Example

- 同一次改動，型別用了 `fix`，CHANGELOG 會把新功能算成修 bug。

```text
fix(stock-watch): search instruments by code or name
```
````

## Bad Example

- 壞示範換成佔位的寫法，看不出這次改了什麼，也就判斷不了型別錯在哪裡。

````markdown
## Good Example

- 這次加了新功能，型別用 `feat`。

```text
feat(stock-watch): search instruments by code or name
```

## Bad Example

- 型別用錯。

```text
fix: <description>
```
````

# Rule 3 - 示範不放和這條規則無關或重複的內容

- Level：SHOULD
- 示範的本體只放這條規則管的那一段，和這條規則無關的部分不放。
- 同一份 RuleFile 裡，各條規則的示範換用不同的情境，不重複同一段本體。
- 理由：重複和無關的本體多佔 context，卻沒有多示範什麼；情境換過，讀的人才看得出規則適用的範圍。

## Good Example

- 一個畫類別圖的 skill 的「依賴介面」規則：類別圖只畫 `CollectionJob`、`QuoteSource` 介面和它的實作。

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

- 同一條規則，連 `CollectionJob` 的其他屬性和 `TpexQuoteClient` 的父類別都畫進來，讀的人要自己找出哪一段在示範依賴介面。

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
- 示範的情境自己寫，不引用其他 skill 的 SKILL.md 或 RuleFile。
- 需要拿一個 skill 當情境時，寫一個說得出在做什麼的虛構 skill，例如「一個寫發布說明的 skill」。
- 理由：引用的 skill 一改，示範就過時，得回來跟著改；兩個 skill 也因此綁在一起。

## Good Example

- 示範的說明寫一個虛構的、寫發布說明的 skill，不必知道 repo 裡有哪些 skill。

```markdown
## Good Example

- 一個寫發布說明的 skill，最後一個 Phase 的標題寫出寄給使用者的發布說明。
```

## Bad Example

- 同一組示範改成引用 `write-release-notes` 這個 skill 現在的 Phase 標題；它的 Phase 一改，這裡就得跟著改。

```markdown
## Good Example

- `write-release-notes` 現在的最後一個 Phase，標題寫出寄給使用者的發布說明。
```

# Rule 5 - 示範涵蓋目標 skill 會產出的每一種產出

- Level：SHOULD
- 目標 skill 的產出有具體的個案，例如一張工單、一份報告，也有抽象的結構，例如流程、狀態圖、對照表、資料表綱要時，有兩條以上規則的 RuleFile，兩種示範都至少有一個。
- 目標 skill 的產出事先說不準時，例如製作 skill 的 skill，也照這樣兩種都示範。
- 目標 skill 只產出其中一種時，示範都用那一種。
- 理由：示範只有一種，讀的人會以為規則只管那一種產出，寫另一種時就不照著做；skill 不會產出的那一種放進示範，只是多佔 context。

## Good Example

- 一個寫產線作業手冊的 skill，要寫文字的作業說明，也要寫點檢對照表：三條規則的示範有兩段作業說明，和一張點檢對照表。

```text
這個 skill 的產出：文字的作業說明、點檢對照表
Rule 1 的示範：換模作業說明的一段
Rule 2 的示範：射出機的點檢對照表
Rule 3 的示範：停機處理說明的一段
```

## Bad Example

- 同一個 skill，三條規則的示範都是文字的作業說明；讀的人以為規則只管文字，寫點檢對照表時就不照著做。

```text
這個 skill 的產出：文字的作業說明、點檢對照表
Rule 1 的示範：換模作業說明的一段
Rule 2 的示範：開機作業說明的一段
Rule 3 的示範：停機處理說明的一段
```
