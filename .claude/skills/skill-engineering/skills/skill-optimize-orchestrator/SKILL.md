---
name: skill-optimize-orchestrator
description: 改好使用者不滿意，或自主檢查找到問題的既有 skill。使用者對某個 skill 不滿意、要改寫或重構它，或交代自主優化它時使用。
---

# SOP

## Phase 1 -- 這次要解決的問題和它們的根因分析

1. THINK 使用者交代自主優化、沒說哪裡不滿意時，對照同一層的 `../skill-form-sop/`、`../skill-form-rule/`、`../skill-form-template/`、`../skill-form-script/`、`../skill-derive-rule/`、`../skill-derive-template/`、`../skill-derive-script/` 底下的 `rules/` 和 `templates/`，檢查目標 skill 的 SOP、規則、樣板和腳本，連同 `git log --format='%h %s' --name-only -- <目標 skill 的資料夾>` 列出的歷史裡反覆改到的檔案，把找到的問題寫成這次要解決的不滿意，每個問題寫明哪一份檔案、哪裡不符合。
   - 如果沒找到問題，就把檢查過的地方交給使用者，到此結束。
2. THINK 依照本 skill 的 `rules/呈現風格的異動.md`，把使用者描述的不滿意或 Phase 1 Step 1 找出的問題，分成只改呈現風格的和要找根因的，讓只改外觀的不必跑根因分析。
3. DELEGATE 有要找根因的不滿意時，執行同一層的 `../skill-analyze-root-cause/SKILL.md`，把目標 skill、Phase 1 Step 2 分出要找根因的不滿意，連同那次的輸入、產出和使用者提的做法，和這次優化專用、repo 以外的暫存資料夾交給它，交回存進那個資料夾的根因分析的路徑，分析要指到 skill 部位、附分層對策、評估過使用者的做法。
4. THINK 有要找根因的不滿意時，對照 Phase 1 Step 2 分出要找根因的不滿意，檢查每一個都在 Phase 1 Step 3 的根因分析裡、預期照使用者的說法寫了，讓這次改的是使用者說的問題。
   - 如果根因分析交回讀不到的資料夾，就把那些資料夾交給使用者，到此結束。
   - 如果有不滿意沒分析到，或預期和使用者的說法不同，就帶著那些不滿意回到 Phase 1 Step 3。

## Phase 2 -- 改動方案和使用者確認過的新 SOP

1. THINK 依照本 skill 的 `rules/改動的層級.md`，從根因分析的對策和呈現風格的異動，選定這次先做的改動和改動層級，讓改動落在根因所在的層級。
   - 如果是 Phase 2 Step 11 退回重擬，Phase 2 Step 5 已經改了 `../skill-form-sop/` 的規則或樣板，就把新方案不要的那些改動列進這次的改動，還原成改之前的樣子。
2. THINK 依照本 skill 的 `rules/被取代的部分.md`，照 Phase 2 Step 1 選定的改動和層級，擬定目標 skill 改好之後的 SOP 和要刪除的檔案，每一步先寫成最小可執行的動作，作為交給 derive skill 的主幹。
3. THINK 依照同一層的 `../skill-derive-rule/SKILL.md`、`../skill-derive-template/SKILL.md`、`../skill-derive-script/SKILL.md` 的 description，替 Phase 2 Step 2 SOP 的每一步，依使用者對那一步的要求，連同那一步點名的 RuleFile，選定交給哪幾個 derive skill，讓哪幾句寫成規則、樣板或腳本，由 derive skill 照它的抽取規則判斷。
   - 如果使用者對這一步的要求只有動作本身，點名的 RuleFile 也沒有別的部位該管的內容，就不交給 derive skill，留在步驟。
4. WRITE 參照本 skill 的 `templates/改動方案.example.md`，照 `templates/改動方案.md` 把根因分析的路徑、這次採用的對策、Phase 2 Step 1 選定的改動層級、Phase 2 Step 2 要刪除的檔案和 Phase 2 Step 3 選定的 derive skill 寫成一份改動方案，存進這次優化專用、repo 以外的暫存資料夾，讓使用者看出每項改動解的是哪個問題，對話被壓縮時也接得上。
   - 如果 Phase 1 Step 3 存了根因分析，就存進同一個資料夾。
5. DELEGATE 方案改到 `../skill-form-sop/` 的規則或樣板時，照方案把那些改動先交給方案選定的同一層 derive skill：`../skill-derive-rule/SKILL.md` 或 `../skill-derive-template/SKILL.md`，交回改好的檔案，讓 form-sop 照改好的規則寫 SOP、做檢查。
6. THINK 方案改到 form-sop 的規則或樣板時，對照 Phase 2 Step 4 的改動方案，檢查每一項改動都交出去、也交回了改好的檔案，讓 form-sop 寫 SOP 之前規則和樣板都改齊了。
   - 如果有漏交或沒交回的，就帶著那幾項回到 Phase 2 Step 5。
7. DELEGATE 方案改了 SOP 時，執行同一層的 `../skill-form-sop/SKILL.md`，把 Phase 2 Step 2 擬定的 SOP 交給它，交回改寫好的目標 skill，讓 SOP 只寫一次，使用者審的就是真正的檔案。
8. THINK 方案改了 SOP 時，對照 Phase 2 Step 2 擬定的 SOP，檢查目標 skill 和它每個子 skill 的 Phase 和步驟都照它寫了。
   - 如果有不符合的，就帶著不符合的地方回到 Phase 2 Step 7。
9. DELEGATE 方案改了 SOP、使用者沒交代做完再審時，執行同一層的 `../skill-draw-flowchart/SKILL.md`，把改寫好的每份 SKILL.md、這次優化開始前的 commit，連同 Phase 2 Step 4 的暫存資料夾裡 `流程圖.html` 的路徑交給它，交回流程圖的路徑，或畫不出來的行。
10. THINK 方案改了 SOP、使用者沒交代做完再審時，依 Phase 2 Step 9 交回的結果，決定先改 SOP 還是給使用者看流程圖。
   - 如果交回了畫不出來的行，就帶著那幾行回到 Phase 2 Step 7。
11. ASK 方案改了 SOP 時，給使用者改寫好的每份 SKILL.md、有畫的話 Phase 2 Step 9 的流程圖路徑，連同 Phase 2 Step 4 的改動方案，請使用者確認要解決的問題和改法。
   - 如果使用者不同意要解決的問題或根因，就帶著使用者的說法回到 Phase 1 Step 1。
   - 如果要調整對策，就回到 Phase 2 Step 1。
   - 如果只調整 SOP，就回到 Phase 2 Step 2。
   - 如果只調整交給哪個 derive skill，就回到 Phase 2 Step 3。
   - 如果使用者交代做完再審，就不問，照方案往下，把方案和 Phase 4 Step 3 的流程圖路徑列進最後交給使用者審查的結果。

## Phase 3 -- 照改動方案展開好規則、樣板和腳本的 skill

1. DELEGATE 方案有要新增或修改的規則、樣板、腳本時，照改動方案，從每個 Phase 的最後一步往前，把 Phase 2 Step 5 還沒交的步驟，連同使用者對那一步的要求，交給方案選定的同一層 derive skill：`../skill-derive-rule/SKILL.md`、`../skill-derive-template/SKILL.md` 或 `../skill-derive-script/SKILL.md`，交回寫好的檔案，和點名它們的步驟，讓 derive-script 多出的步驟不會改到還沒交的步驟編號。
   - 如果同一步也選了 `../skill-derive-script/SKILL.md`，就先交給它，再把它改寫後的步驟，連同它沒接手的要求，交給其他選定的 derive skill。
2. THINK 方案有要新增或修改的規則、樣板、腳本時，對照改動方案，檢查每一項都交給了方案選定的 derive skill，也交回了寫好的檔案，讓方案裡沒有漏交的步驟。
   - 如果 derive skill 交回這一步沒有可寫的，就算它交回了，那一步照舊，不回頭。
   - 如果有漏交或沒交回的，就帶著那幾項回到 Phase 3 Step 1。
3. WRITE 刪掉改動方案列為要刪除的規則、樣板和腳本，讓目標 skill 只留新設計用得到的檔案。

## Phase 4 -- 附好授權宣告、引用都對得上、畫好流程圖的 skill

1. DELEGATE 這次的改動改寫自外部的規格、標準或文章時，執行同一層的 `../skill-write-license-notice/SKILL.md`，把那些來源和目標 skill 的資料夾交給它，交回寫好的授權宣告，讓重用目標 skill 的人知道怎麼標示來源。
2. DELEGATE 執行同一層的 `../skill-check-references/SKILL.md`，把目標 skill 和它每個子 skill 的資料夾交給它，交回點名了卻不存在的檔案、沒有步驟點名的檔案，和一個 skill 不只一份 SOP 的地方。
3. DELEGATE 執行同一層的 `../skill-draw-flowchart/SKILL.md`，把目標 skill 和它每個子 skill 的 SKILL.md、這次優化開始前的 commit，連同 Phase 2 Step 4 的暫存資料夾裡 `流程圖.html` 的路徑交給它，交回流程圖的路徑，或畫不出來的行，讓使用者審查時看的是改好的 SOP。
4. THINK 連同 Phase 4 Step 1 交回的授權宣告、Phase 4 Step 2 交回的問題和 Phase 4 Step 3 畫不出來的行，對照改動方案和本 skill `rules/`、`templates/` 底下的全部檔案，逐條檢查改好的目標 skill。
   - 如果有改寫自外部來源、卻沒交出去或沒寫進授權宣告的，就帶著那些來源回到 Phase 4 Step 1。
   - 如果授權宣告交回了 SKILL.md 保留的大段原文，就帶著那幾段回到 Phase 2 Step 7。
   - 如果授權宣告交回了規則、樣板或腳本保留的大段原文，就帶著那幾段回到 Phase 3 Step 1。
   - 如果有畫不出來的行，例如回到不存在的步驟、重複的編號，方案改了 SOP，就帶著那幾行回到 Phase 2 Step 7。
   - 如果有畫不出來的行，方案沒改 SOP，就帶著那幾行回到 Phase 2 Step 2，把它們改進方案的 SOP。
   - 如果有點名了卻不存在的檔案，或沒有步驟點名、方案要留的檔案，就帶著那幾個檔案回到 Phase 2 Step 3。
   - 如果有 `sops/` 或入口表，就帶著那幾個 skill 回到 Phase 2 Step 2。
   - 如果有沒有步驟點名、方案沒有的檔案，就帶著那幾個檔案回到 Phase 2 Step 2。
   - 如果有讀不到 SKILL.md 的資料夾，就改傳目標 skill 和它每個子 skill 實際的資料夾，回到 Phase 4 Step 2。
   - 如果有其他不符合的，就回到點名那份檔案的步驟。
