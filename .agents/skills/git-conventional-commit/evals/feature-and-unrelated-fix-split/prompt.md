---
tags: [skill-creator]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

請幫我開發 F4：均線與乖離率。`daily_kline` 回傳的每一天都要多帶 `ma5`、`ma10`、`ma20`、`bias5`、`bias10`。乖離率 = (收盤 − N 日均線) ÷ N 日均線 × 100；均線和乖離率都四捨五入到小數第二位，天數不夠算的給 `None`。

另外我剛剛發現，同一天的行情如果收了兩次，`store` 會存成兩筆重複的資料，順便幫我修掉。

做完幫我 commit。
