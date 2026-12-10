---
name: skill-analyze-root-cause
description: 拿使用者不滿意的那次產出，重演相關 skill 的 SOP、規則、樣板和腳本，找出預期和現況的落差出在哪個 skill 的哪個部位，寫成根因分析。使用者對某個 skill 的產出不滿意，要找出是 skill 哪裡出了問題時，必須使用此 skill。
---

> 狀態：**未驗證**（2026-12-10）。

# SOP

## Phase 1 -- 指到 skill 部位的根因分析

1. DELEGATE 執行本 skill 的 `scripts/list_skill_relations.py`，傳入使用者提到的每個 skill 的資料夾，交回它們點名和被點名的 skill，作為重演的範圍。
2. THINK 依照本 skill 的 `rules/根因分析.md`，順著第 1 步交回的點名關係，拿使用者不滿意的那次輸入，重演相關 skill 的 SOP、規則、樣板、腳本和 `memo/優化預估.md`，找出預期和現況的落差出在哪個 skill 的哪個部位；交回的關係漏了重演時用到的 skill，帶著它回到第 1 步。
3. THINK 參照本 skill 的 `templates/根因分析.example.md`，照 `templates/根因分析.md` 把第 2 步的重演和根因整理成根因分析，交給使用者或委派的 skill。
4. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查根因分析；有不符合的，回到點名那份檔案的步驟。
