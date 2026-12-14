# 規則的分工

```mermaid
flowchart TD
  S["改動的分組"] --> T["分成幾則 commit"]
  S --> U["分組的單位"]
  T --> R1["Rule 1：一則 commit 只做一種型別的事"]
  R1 -->|"拆分時另須"| R2["Rule 2：須一起修改才不會壞的改動放在同一則"]
  U --> R3["Rule 3：以檔案為單位分組"]
```

# Rule 1 - 一則 commit 只做一種型別的事，混了多種就拆成多則

- Level：SHOULD
- 一則 commit 只做一種型別的事。
- 改動符合多種型別時，拆成多則 commit。
  - 例：同一次改動中有一個新功能，又順帶修正了一個不相關的 bug。
- 理由：
  - 拆開後，每則 commit 都有自己正確的型別。
  - CHANGELOG 與版號才算得正確。
  - 依據：規格。

## Good Example

- 情境：一次改動加入了匯出 CSV，又修正了同一天的資料存成兩筆的 bug。
  - 符合：分成 `fix` 與 `feat` 兩組。

```text
改動：
- src/report/export.py：報表可以匯出成 CSV（新功能）
- src/store/save.py：同一天的資料存成兩筆（與匯出無關的 bug）
分組：
1. fix(store)：src/store/save.py
2. feat(report)：src/report/export.py
```

## Bad Example

- 情境：同一次改動。
  - 違反：併成一組 `feat`。
  - 後果：修正 bug 的那件不會出現在 CHANGELOG 的修正中，版號也只算成 MINOR。

```text
改動：
- src/report/export.py：報表可以匯出成 CSV（新功能）
- src/store/save.py：同一天的資料存成兩筆（與匯出無關的 bug）
分組：
1. feat(report)：src/report/export.py、src/store/save.py
```

# Rule 2 - 須一起修改才不會壞的改動，放在同一則 commit

- Level：MUST
- 改了一邊、另一邊未跟著修改就會壞的改動，放在同一則 commit。
  - 例：函式的參數改了，呼叫它的程式也跟著修改。
- 理由：
  - 拆開後，單獨一則 commit 的程式會壞。
  - 之後 checkout、bisect 或撤回時，都會遇到這則壞掉的 commit。

## Good Example

- 情境：`format_price` 多了 `currency` 參數，呼叫它的 `cart.py` 跟著傳入。
  - 符合：兩個檔案放在同一組。

```text
分組：
1. refactor(api)：src/api/price.py（format_price 多了 currency 參數）、src/web/cart.py（呼叫時傳入 currency）
```

## Bad Example

- 情境：同樣的改動。
  - 違反：拆成兩組。
  - 後果：單獨 checkout 第 1 則時，`cart.py` 仍以舊的參數呼叫，測試失敗。

```text
分組：
1. refactor(api)：src/api/price.py（format_price 多了 currency 參數）
2. refactor(web)：src/web/cart.py（呼叫時傳入 currency）
```

# Rule 3 - 以檔案為單位分組，同一個檔案拆不開時歸到主要的那件，body 說明另一件

- Level：MUST
- 每一組以 `git add <檔案>` 暫存整個檔案。
  - 不得使用 `git add -p`、`git rebase -i` 這類須互動的指令。
- 同一個檔案中兩件事混在一起時，整個檔案歸到主要的那一件。
  - 型別依照主要的那一件選定。
  - body 說明另一件。
- 理由：
  - 須互動的指令會停下來等待輸入，代理無法操作。
  - 拆不開又不說明，另一件事就從歷史上消失了。

## Good Example

- 情境：`export.py` 加入匯出 CSV，同一個函式中順帶修正了日期格式。
  - 符合：整個檔案歸到新功能，body 說明順帶修正的部分。

```text
改動：src/report/export.py 加入匯出 CSV，同一個函式中順帶將日期格式從 MM/DD 修正成 YYYY-MM-DD
分組：
1. feat(report)：src/report/export.py；body 說明順帶修正了日期格式
```

## Bad Example

- 情境：同一個檔案。
  - 違反：以 `git add -p` 將日期格式那幾行挑出來先提交。
  - 後果：指令停下來等待輸入，代理無法往下執行。

```text
改動：src/report/export.py 加入匯出 CSV，同一個函式中順帶將日期格式從 MM/DD 修正成 YYYY-MM-DD
分組：
1. fix(report)：以 git add -p 挑出日期格式那幾行
2. feat(report)：src/report/export.py 其餘的部分
```
