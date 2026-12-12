---
name: skill-form-rule
description: 把使用者或其他 skill 交來的規則，寫成每條都附好壞示範的 RuleFile。撰寫 skill 之 rules/ 底下 RuleFile 類型的檔案時，必須使用此 skill。
---

# SOP

## Phase 1 -- 通過格式檢查的 RuleFile

1. THINK 依照本 skill 的 `rules/RuleFile-檔案範圍.md`，把交來的規則依它們服務的步驟，分配到目標 skill `rules/` 底下已有或要新開的 RuleFile，讓每個步驟只讀到它要用的規則。
2. THINK 依照本 skill 的 `rules/RuleFile-規則寫法.md`，擬定每份 RuleFile 裡每條規則的名稱與說明，讓照著做的人看產出就判斷得出有沒有做到。
3. THINK 依照本 skill 的 `rules/RuleFile-示範寫法.md`，替每條規則設計好壞示範，讓讀的人從對照看出規則管的是哪裡。
4. WRITE 參照本 skill 的 `templates/RuleFile.example.md`，把設計寫成目標 skill `rules/` 底下的 RuleFile，讓目標 skill 的步驟點名它。
   - 如果 RuleFile 要新開，就複製 `templates/RuleFile.md` 來寫。
   - 如果已經有，就照樣板的結構改寫。
5. DELEGATE 執行本 skill 的 `scripts/check_rulefile_structure.py`，傳入寫好的 RuleFile，交回不符合骨架結構的地方和結束碼。
6. THINK 連同 Phase 1 Step 5 交回的結構問題，對照本 skill `rules/` 和 `templates/` 底下的全部檔案，逐條檢查寫好的 RuleFile。
   - 如果結束碼說讀不到 RuleFile，就回到 Phase 1 Step 4 寫出那份 RuleFile。
   - 如果有不符合的，就回到點名那份檔案的步驟。
