---
name: skill-form-sop
description: 把使用者要的流程寫成 SKILL.md 的 SOP，步驟裡夾帶的規則交給 skill-form-rule 寫成 RuleFile。當需要撰寫SKILL時，只要涉及到流程（SOP）的撰寫就必須使用此skill。
---

> 狀態：**未驗證**（2026-12-04）。

# SOP

## Phase 1 -- 設計好的 SOP 和抽出的 RuleFile

1. THINK 依照本 skill 的 `rules/SOP-Phase劃分.md`，把使用者要求的流程切成 Phase；目標 SKILL.md 已經存在時，連同它現有的流程一起切。
2. THINK 依照本 skill 的 `rules/SOP-步驟寫法.md`，擬定每個 Phase 的步驟。
3. THINK 依照本 skill 的 `rules/SOP-流程控制.md`，替步驟安排回頭、ASK、DELEGATE 和交付前的檢查。
4. DELEGATE 步驟裡夾帶了規則時，把這些規則交給 skill-form-rule 寫成目標 skill `rules/` 底下的 RuleFile，交回寫好的 RuleFile 檔名。
5. THINK 對照步驟裡夾帶的規則，檢查交回的 RuleFile 都收進去了；有漏掉的，帶著漏掉的規則回到第 4 步。
6. THINK 依照本 skill 的 `rules/SOP-按需載入.md`，對照目標 skill `rules/` 底下的 RuleFile，讓每一步只交代動作、只點名它要讀的檔案。

## Phase 2 -- 通過格式檢查的 SKILL.md 和 RuleFile

1. WRITE 依照本 skill 的 `rules/SKILL-frontmatter寫法.md`，寫好目標 SKILL.md 的 frontmatter；目標 SKILL.md 不存在時，新建它。
2. WRITE 把設計寫入目標 SKILL.md 的 `# SOP`；若有舊流程併進了設計，刪掉原本寫它的段落。
3. THINK 對照本 skill `rules/` 底下的全部 RuleFile，逐條檢查目標 SKILL.md；有不符合的，回到點名那份 RuleFile 的步驟。
