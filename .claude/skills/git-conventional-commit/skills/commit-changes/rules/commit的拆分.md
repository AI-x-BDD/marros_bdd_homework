# Rule 1 - 一則 commit 只做一種型別的事，混了好幾種就拆成好幾則

- Level：SHOULD
- 改動符合好幾種型別時，拆成好幾則 commit，例如同一次改動裡有一個新功能，又順手修了一個不相關的 bug。
- 理由：拆開後，每則 commit 都有自己正確的型別，CHANGELOG 和版號才算得對。（出處：規格）

## Good Example

- 一次改動加了匯出 CSV，又修了同一天的資料存成兩筆的 bug：分成 `fix` 和 `feat` 兩組。

```text
改動：
- src/report/export.py：報表可以匯出成 CSV（新功能）
- src/store/save.py：同一天的資料存成兩筆（和匯出無關的 bug）
分組：
1. fix(store)：src/store/save.py
2. feat(report)：src/report/export.py
```

## Bad Example

- 同一次改動併成一組 `feat`；修 bug 的那件不會出現在 CHANGELOG 的修正裡，版號也只算成 MINOR。

```text
改動：
- src/report/export.py：報表可以匯出成 CSV（新功能）
- src/store/save.py：同一天的資料存成兩筆（和匯出無關的 bug）
分組：
1. feat(report)：src/report/export.py、src/store/save.py
```

# Rule 2 - 必須一起改才不會壞的改動，放在同一則

- Level：MUST
- 改了一邊、另一邊不跟著改就會壞的，例如函式的參數改了、呼叫它的程式也跟著改，放在同一則 commit。
- 理由：拆開的話，單獨一則 commit 的程式會壞掉，之後 checkout、bisect 或撤回都會踩到。

## Good Example

- `format_price` 多了 `currency` 參數，呼叫它的 `cart.py` 跟著傳：兩個檔案放同一組。

```text
分組：
1. refactor(api)：src/api/price.py（format_price 多了 currency 參數）、src/web/cart.py（呼叫時傳入 currency）
```

## Bad Example

- 同樣的改動拆成兩組；單獨 checkout 第 1 則時，`cart.py` 還用舊的參數呼叫，測試失敗。

```text
分組：
1. refactor(api)：src/api/price.py（format_price 多了 currency 參數）
2. refactor(web)：src/web/cart.py（呼叫時傳入 currency）
```

# Rule 3 - 以檔案為單位分組，同一個檔案拆不開時歸到主要的那件、body 說明另一件

- Level：MUST
- 每一組用 `git add <檔案>` 整個檔案暫存；不用 `git add -p`、`git rebase -i` 這類要互動的指令。
- 同一個檔案裡兩件事混在一起時，整個檔案歸到主要的那一件，照它選型別，在 body 說明另一件。
- 理由：要互動的指令會停下來等輸入，agent 操作不了；拆不開又不說明，另一件事就從歷史上消失了。

## Good Example

- `export.py` 加了匯出 CSV，同一個函式裡順手修了日期格式：整個檔案歸到新功能，body 說明順手修的部分。

```text
改動：src/report/export.py 加了匯出 CSV，同一個函式裡順手把日期格式從 MM/DD 修成 YYYY-MM-DD
分組：
1. feat(report)：src/report/export.py；body 說明順手修了日期格式
```

## Bad Example

- 同一個檔案，想用 `git add -p` 把日期格式那幾行挑出來先提交；指令停下來等輸入，agent 卡住。

```text
改動：src/report/export.py 加了匯出 CSV，同一個函式裡順手把日期格式從 MM/DD 修成 YYYY-MM-DD
分組：
1. fix(report)：用 git add -p 挑出日期格式那幾行
2. feat(report)：src/report/export.py 其餘的部分
```
