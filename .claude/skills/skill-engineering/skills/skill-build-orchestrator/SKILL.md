---
name: skill-build-orchestrator
description: 照使用者要的流程建好一個新的 skill，SOP、規則、樣板、腳本、優化預估和決定紀錄都寫好、檢查過。要建立新的 skill 時使用。
---

# SOP

## Phase 1 -- 使用者確認的建立方案和寫好的 SOP

1. THINK 從使用者要的流程，擬定新 skill 的 SOP，每一步先寫成最小可執行的動作，作為分派部位的主幹。
2. THINK 依照本 skill 的 `rules/部位的分派.md`，替 Phase 1 Step 1 SOP 的每一步選定部位：留在步驟，展開成規則、樣板、腳本，或把決定的來由記進 `resources/`，讓每種內容只放在管它的部位。
3. WRITE 參照本 skill 的 `templates/改動方案.example.md`，照 `templates/改動方案.md` 把 Phase 1 Step 2 的部位寫成改動方案，存進 repo 以外、這次建立專用的暫存資料夾，讓對話被壓縮時接得上。
4. DELEGATE 執行同一層的 `../skill-form-sop/SKILL.md`，把 Phase 1 Step 1 擬定的 SOP 交給它，交回寫好的新 skill，讓 SOP 只寫一次，使用者審的就是真正的檔案。
5. THINK 對照 Phase 1 Step 1 擬定的 SOP，檢查新 skill 和它每個子 skill 的 Phase 和步驟都照它寫了。
   - 如果有不符合的，就帶著不符合的地方回到 Phase 1 Step 4。
6. DELEGATE 使用者沒交代做完再審時，執行同一層的 `../skill-draw-flowchart/SKILL.md`，把新 skill 和它每個子 skill 的 SKILL.md，連同 Phase 1 Step 3 的暫存資料夾裡 `流程圖.html` 的路徑交給它，交回流程圖的路徑，或畫不出來的行。
7. THINK 使用者沒交代做完再審時，對照 Phase 1 Step 6 交回的結果，檢查每份 SOP 都畫成了流程圖。
   - 如果有畫不出來的行，就帶著那幾行回到 Phase 1 Step 4。
8. ASK 給使用者 Phase 1 Step 3 的改動方案，和有畫的話 Phase 1 Step 6 的流程圖的路徑，請使用者確認。
   - 如果要調整 SOP，就回到 Phase 1 Step 1。
   - 如果只調整部位，就回到 Phase 1 Step 2。
   - 如果使用者交代做完再審，就不問，照方案往下，把方案和 Phase 3 Step 6 的流程圖路徑列進最後交給使用者審查的結果。

## Phase 2 -- 照確認的方案展開好部位的新 skill

1. DELEGATE 照確認的方案，把要展開的步驟依部位交給展開它的子 skill，交回寫好的檔案，和改為點名它們的步驟。
   - 如果要展開的是規則，就交給同一層的 `../skill-derive-rule/SKILL.md`。
   - 如果是格式，就交給 `../skill-derive-template/SKILL.md`。
   - 如果是要寫成腳本的工作，就交給 `../skill-derive-script/SKILL.md`。
2. THINK 對照確認的方案，檢查每個要展開的步驟都寫進方案指定的部位、改為點名寫好的檔案，也不再重述收進檔案的內容；腳本的輸入輸出也對得上它服務的步驟。
   - 如果有漏掉或走樣的，就帶著那些地方回到 Phase 2 Step 1。

## Phase 3 -- 照確認的方案建好、記下優化預估和決定、引用都對得上、畫好流程圖的新 skill

1. DELEGATE 方案列了要新增的優化預估時，執行同一層的 `../skill-form-optimization/SKILL.md`，把它們交給它寫進新 skill 的 `memo/優化預估.md`，交回寫好的預估。
2. THINK 對照確認的方案，檢查要新增的優化預估都寫了。
   - 如果有漏的，就回到 Phase 3 Step 1。
3. DELEGATE 方案有要記進 `resources/` 的決定時，執行同一層的 `../skill-form-resource/SKILL.md`，把方案裡要記的來由，連同沒經使用者確認的決定交給它，寫進新 skill 的 `resources/決定紀錄.md`，讓新 skill 搬到別的專案時來由也跟著走，交回寫好的決定紀錄，和有產生的話第二級網頁的路徑。
4. THINK 方案有要記進 `resources/` 的決定時，對照確認的方案，檢查每個要記的決定都寫進決定紀錄了、意思沒有走樣，讓之後優化新 skill 時查得到它為什麼這樣定。
   - 如果有漏掉或走樣的，就回到 Phase 3 Step 3。
5. DELEGATE 執行同一層的 `../skill-check-references/SKILL.md`，把新 skill 和它每個子 skill 的資料夾交給它，交回點名了卻不存在的檔案、沒有步驟點名的檔案，和一個 skill 不只一份 SOP、點名了不該點名的 skill 的地方。
6. DELEGATE 執行同一層的 `../skill-draw-flowchart/SKILL.md`，把新 skill 和它每個子 skill 的 SKILL.md，連同 Phase 1 Step 3 的暫存資料夾裡 `流程圖.html` 的路徑交給它，交回流程圖的路徑，或畫不出來的行，讓使用者審查時看的是建好的 SOP。
7. THINK 連同 Phase 3 Step 5 交回的問題和 Phase 3 Step 6 畫不出來的行，對照確認的方案和本 skill `rules/`、`templates/` 底下的全部檔案，逐條檢查新 skill。
   - 如果有畫不出來的行，例如回到不存在的步驟、重複的編號，就帶著那幾行回到 Phase 1 Step 4。
   - 如果有點名了卻不存在的檔案，或沒有步驟點名的檔案，就回到 Phase 2 Step 1。
   - 如果有 `sops/`、入口表，或點名了不該點名的 skill，就帶著那幾個 skill 回到 Phase 1 Step 4。
   - 如果有其他不符合的，就回到點名那份檔案的步驟。
