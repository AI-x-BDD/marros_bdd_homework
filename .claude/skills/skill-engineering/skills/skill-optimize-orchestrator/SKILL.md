---
name: skill-optimize-orchestrator
description: 改好使用者不滿意、自主檢查找到問題，或有優化預估該做的既有 skill。使用者對某個 skill 不滿意、要改寫或重構它、交代自主優化它，或想檢查它的優化預估該不該做時使用。
---

# SOP

## Phase 1 -- 根因分析，和替每條預估寫明去留的優化方案

1. THINK 使用者交代自主優化、沒說哪裡不滿意時，對照本 skill 的 `rules/部位的分派.md`，和同一層的 `../skill-form-sop/`、`../skill-form-rule/`、`../skill-form-template/`、`../skill-form-script/` 底下的 `rules/` 和 `templates/`，檢查目標 skill 的 SOP、規則、樣板和腳本，連同 `git log --format='%h %s' --name-only -- <目標 skill 的資料夾>` 列出的歷史裡反覆改到的檔案，把找到的問題寫成這次要解決的不滿意，每個問題寫明哪一份檔案、哪裡不符合。
2. THINK 有不滿意的地方時，依照本 skill 的 `rules/呈現風格的異動.md`，把使用者描述的不滿意或 Phase 1 Step 1 找出的問題，分成只改呈現風格的和要找根因的，讓只改外觀的不必跑根因分析。
3. DELEGATE 有要找根因的不滿意時，執行同一層的 `../skill-analyze-root-cause/SKILL.md`，把目標 skill、Phase 1 Step 2 分出要找根因的不滿意，連同那次的輸入、產出和使用者提的做法，和這次優化專用、repo 以外的暫存資料夾交給它，交回存進那個資料夾的根因分析的路徑，分析要指到 skill 部位、附分層對策、評估過使用者的做法。
4. THINK 有要找根因的不滿意時，對照 Phase 1 Step 2 分出要找根因的不滿意，檢查 Phase 1 Step 3 的根因分析的預期照那份說法寫了、根因指到 skill 的部位、使用者提了做法的評估過它解不解得了根因。
   - 如果有不符合的，就帶著不符合的地方回到 Phase 1 Step 3。
5. DELEGATE 目標 skill 有 `memo/優化預估.md` 時，執行同一層的 `../skill-derive-optimization/SKILL.md`，把目標 skill 和 Phase 1 Step 3 的根因分析交給它，交回替每條預估寫明去留的優化方案。
6. THINK 確認 Phase 1 交出了這次要改的地方，優化方案替目標 skill `memo/優化預估.md` 的每條預估都寫明了這次做、不再適用、改寫或照舊。
   - 如果有預估沒寫明去留，就帶著漏掉的預估回到 Phase 1 Step 5。
   - 如果沒有不滿意、也沒有這次要做的預估，就把 Phase 1 Step 1 檢查過的地方交給使用者，到此結束。

## Phase 2 -- 使用者確認的改動方案和改寫好的 SOP

1. THINK 依照本 skill 的 `rules/改動的層級.md`，從根因分析的對策、呈現風格的異動和優化方案裡這次要做的優化，選定這次先做的改動和改動層級，擬定目標 skill 改好之後的 SOP，每一步先寫成最小可執行的動作，作為分派部位的主幹。
2. THINK 依照本 skill 的 `rules/部位的分派.md`，替 Phase 2 Step 1 SOP 的每一步選定部位：留在步驟，展開成規則、樣板、腳本，或把決定的來由記進 `resources/`，讓每種內容只放在管它的部位。
3. WRITE 參照本 skill 的 `templates/改動方案.example.md`，照 `templates/改動方案.md` 把根因分析的路徑、這次採用的對策、優化方案、Phase 2 Step 1 選定的改動層級和 Phase 2 Step 2 的部位寫成一份改動方案，存進這次優化專用、repo 以外的暫存資料夾，讓使用者看出每項改動解的是哪個問題，對話被壓縮時也接得上。
   - 如果 Phase 1 Step 3 存了根因分析，就存進同一個資料夾。
4. DELEGATE 方案改到 `../skill-form-sop/` 的規則或樣板時，照方案把那些改動依部位先交給展開它的子 skill，交回改好的檔案，讓 form-sop 照改好的規則寫 SOP、做檢查。
   - 如果是規則，就交給同一層的 `../skill-derive-rule/SKILL.md`。
   - 如果是樣板，就交給 `../skill-derive-template/SKILL.md`。
5. THINK 方案改到 form-sop 的規則或樣板時，對照 Phase 2 Step 3 的改動方案，檢查那些改動都寫進檔案了、意思沒有走樣。
   - 如果有漏掉或走樣的，就回到 Phase 2 Step 4。
6. DELEGATE 方案改了 SOP 時，執行同一層的 `../skill-form-sop/SKILL.md`，把 Phase 2 Step 1 擬定的 SOP 交給它，交回改寫好的目標 skill，讓 SOP 只寫一次，使用者審的就是真正的檔案。
7. THINK 方案改了 SOP 時，對照 Phase 2 Step 1 擬定的 SOP，檢查目標 skill 和它每個子 skill 的 Phase 和步驟都照它寫了。
   - 如果有不符合的，就帶著不符合的地方回到 Phase 2 Step 6。
8. DELEGATE 方案改了 SOP、使用者沒交代做完再審時，執行同一層的 `../skill-draw-flowchart/SKILL.md`，把改寫好的每份 SKILL.md、這次優化開始前的 commit，連同 Phase 2 Step 3 的暫存資料夾裡 `流程圖.html` 的路徑交給它，交回流程圖的路徑，或畫不出來的行。
9. THINK 方案改了 SOP、使用者沒交代做完再審時，對照 Phase 2 Step 8 交回的結果，檢查每份改寫好的 SOP 都畫成了流程圖。
   - 如果有畫不出來的行，就帶著那幾行回到 Phase 2 Step 6。
10. ASK 給使用者 Phase 2 Step 3 的改動方案，和有畫的話 Phase 2 Step 8 的流程圖路徑，請使用者確認要解決的問題和改法。
   - 如果使用者不同意要解決的問題或根因，就帶著使用者的說法回到 Phase 1 Step 1。
   - 如果使用者要調整做哪幾條預估，就帶著使用者的說法回到 Phase 1 Step 5。
   - 如果要調整對策或 SOP，就回到 Phase 2 Step 1。
   - 如果只調整部位，就回到 Phase 2 Step 2。
   - 如果使用者交代做完再審，就不問，照方案往下，把方案和 Phase 4 Step 6 的流程圖路徑列進最後交給使用者審查的結果。

## Phase 3 -- 照確認的方案展開好部位的 skill

1. DELEGATE 方案有要新增或修改的規則、樣板、腳本時，照確認的方案，把 Phase 2 Step 4 還沒改的依部位交給展開它的子 skill，交回寫好的檔案，和點名它們的步驟。
   - 如果是規則，就交給同一層的 `../skill-derive-rule/SKILL.md`。
   - 如果是格式，就交給 `../skill-derive-template/SKILL.md`。
   - 如果是要寫成腳本的工作，就交給 `../skill-derive-script/SKILL.md`。
2. THINK 方案有要新增或修改的規則、樣板、腳本時，對照確認的方案，檢查每一項都寫進方案指定的部位、步驟點名了寫好的檔案，也不再重述收進檔案的內容；腳本的輸入輸出也對得上它服務的步驟。
   - 如果有漏掉或走樣的，就帶著那些地方回到 Phase 3 Step 1。
3. WRITE 刪掉確認的方案列為要刪除的規則、樣板、腳本和做掉的優化預估，讓目標 skill 只留新設計用得到的檔案和還沒做的預估。

## Phase 4 -- 記下優化預估和決定、引用都對得上、畫好流程圖的 skill

1. DELEGATE 方案列了要新增的優化預估時，執行同一層的 `../skill-form-optimization/SKILL.md`，把它們交給它寫進目標 skill 的 `memo/優化預估.md`，交回寫好的預估。
2. THINK 對照確認的方案，檢查要新增的優化預估都寫了。
   - 如果有漏的，就回到 Phase 4 Step 1。
3. DELEGATE 方案有要記進 `resources/` 的決定時，執行同一層的 `../skill-form-resource/SKILL.md`，把方案裡要記的來由、這次推翻的既有決定，連同沒經使用者確認的決定交給它，寫進目標 skill 的 `resources/決定紀錄.md`，讓目標 skill 搬到別的專案時來由也跟著走，交回寫好的決定紀錄，和有產生的話第二級網頁的路徑。
4. THINK 方案有要記進 `resources/` 的決定時，對照確認的方案，檢查每個要記的決定都寫進決定紀錄了、推翻的那幾條也改寫了，讓下次優化時查得到它為什麼這樣定。
   - 如果有漏掉或走樣的，就回到 Phase 4 Step 3。
5. DELEGATE 執行同一層的 `../skill-check-references/SKILL.md`，把目標 skill 和它每個子 skill 的資料夾交給它，交回點名了卻不存在的檔案、沒有步驟點名的檔案，和一個 skill 不只一份 SOP、點名了不該點名的 skill 的地方。
6. DELEGATE 執行同一層的 `../skill-draw-flowchart/SKILL.md`，把目標 skill 和它每個子 skill 的 SKILL.md、這次優化開始前的 commit，連同 Phase 2 Step 3 的暫存資料夾裡 `流程圖.html` 的路徑交給它，交回流程圖的路徑，或畫不出來的行，讓使用者審查時看的是改好的 SOP。
7. THINK 連同 Phase 4 Step 5 交回的問題和 Phase 4 Step 6 畫不出來的行，對照確認的方案和本 skill `rules/`、`templates/` 底下的全部檔案，逐條檢查改好的目標 skill。
   - 如果有畫不出來的行，例如回到不存在的步驟、重複的編號，就帶著那幾行回到 Phase 2 Step 6。
   - 如果有點名了卻不存在的檔案，或沒有步驟點名、方案要留的檔案，就回到 Phase 3 Step 1。
   - 如果有 `sops/`、入口表，或點名了不該點名的 skill，就帶著那幾個 skill 回到 Phase 2 Step 6。
   - 如果有沒有步驟點名、方案沒有的檔案，就回到 Phase 3 Step 3。
   - 如果有其他不符合的，就回到點名那份檔案的步驟。
