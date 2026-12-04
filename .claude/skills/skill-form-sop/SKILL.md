---
name: skill-form-sop
description: 把使用者要的流程寫成 SKILL.md 的 SOP。當需要撰寫SKILL時，只要涉及到流程（SOP）的撰寫就必須使用此skill。
---

> 狀態：**未驗證**（2026-12-04）。

# SOP

## Phase 1 -- 設計好的 SOP

1. THINK 依照本 skill 的 `rules/SOP-Phase劃分.md`，把使用者要求的流程切成 Phase；目標 SKILL.md 已經存在時，連同它現有的流程一起切。
2. THINK 依照本 skill 的 `rules/SOP-步驟寫法.md`，擬定每個 Phase 的步驟。
3. THINK 依照本 skill 的 `rules/SOP-流程控制.md`，替步驟安排回頭、ASK、DELEGATE 和交付前的檢查。
4. THINK 依照本 skill 的 `rules/SOP-按需載入.md`，讓每一步只點名它要讀的檔案。

## Phase 2 -- 通過格式檢查的 SKILL.md

1. WRITE 依照本 skill 的 `rules/SKILL-frontmatter寫法.md`，參照 `templates/SKILL-SOP.example.md` 寫好目標 SKILL.md 的 frontmatter；目標 SKILL.md 不存在時，先複製本 skill 的 `templates/SKILL-SOP.md` 新建它。
2. WRITE 照本 skill `templates/SKILL-SOP.md` 的結構，參照 `templates/SKILL-SOP.example.md`，把設計寫入目標 SKILL.md 的 `# SOP`；若有舊流程併進了設計，刪掉原本寫它的段落。
3. THINK 對照本 skill `rules/` 底下的全部 RuleFile，和 `templates/SKILL-SOP.md` 的結構，逐條檢查目標 SKILL.md；有不符合的，回到點名那份 RuleFile 或樣板的步驟。
