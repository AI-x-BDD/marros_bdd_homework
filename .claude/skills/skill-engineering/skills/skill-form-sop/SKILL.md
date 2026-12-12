---
name: skill-form-sop
description: 把使用者要的流程寫成 skill 的 SOP。當需要撰寫SKILL時，只要涉及到流程（SOP）的撰寫就必須使用此skill。
---

# SOP

## Phase 1 -- 設計好的 SOP

1. THINK 依照本 skill 的 `rules/SOP-Phase劃分.md`，把使用者要求的流程切成 Phase，要走的 Phase 不同的情境拆成子 skill，讓每個 skill 只有一份走一條路的 SOP、每個 Phase 交出一個看得到的成果。
   - 如果目標 skill 已經存在，就連同它現有的流程一起切。
2. THINK 依照本 skill 的 `rules/SOP-步驟寫法.md`，擬定每個 Phase 的步驟，讓 agent 一步只做一件寫得清楚的事。
3. THINK 依照本 skill 的 `rules/SOP-流程控制.md`，替步驟安排回頭、ASK、DELEGATE 和交付前的檢查，讓出錯時知道回到哪一步，交付物也都檢查過。
4. THINK 依照本 skill 的 `rules/SOP-按需載入.md`，安排每一步點名的檔案，讓執行時 context 裡只有這一步要用的內容。

## Phase 2 -- 通過格式檢查的 SKILL.md 和子 skill 的 SKILL.md

1. WRITE 參照本 skill 的 `templates/SKILL-SOP.example.md`，照 `templates/SKILL-SOP.md` 把設計寫成目標 skill 的 SKILL.md，讓 agent 照著執行。
   - 如果目標 SKILL.md 已經存在，就照樣板的結構改寫，併進設計的舊流程段落和 `sops/` 底下的 SOP 一併刪掉。
   - 如果目標 skill 的內容改寫自外部來源，就參照本 skill 的 `templates/授權宣告.example.md`，照 `templates/授權宣告.md` 把出處和授權寫進它的 `resources/授權宣告.md`，讓 SKILL.md 和 SOP 只留執行時要讀的內容。
2. WRITE 設計拆出子 skill 時，參照本 skill 的 `templates/SKILL-SOP.example.md`，照 `templates/SKILL-SOP.md` 把每個子 skill 的 SOP 寫成目標 skill 的 `skills/<子 skill>/SKILL.md`，讓 agent 只讀選定情境的那一份。
3. THINK 對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查目標 SKILL.md 和子 skill 的 SKILL.md。
   - 如果有不符合的，就回到點名那份檔案的步驟。
