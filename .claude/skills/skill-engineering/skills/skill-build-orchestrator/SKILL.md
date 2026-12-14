---
name: skill-build-orchestrator
description: 照使用者要的流程建好一個新的 skill，SOP、規則、樣板和腳本都寫好、檢查過。要建立新的 skill 時使用。
---

# SOP

## Phase 1 -- 寫好的 SOP 和建立方案

1. THINK 把使用者要的流程，分成新 skill 要做的動作和使用者對每個動作的要求，每個動作寫成最小可執行的動作，讓 form-sop 照動作寫 SOP、derive skill 照要求寫規則、樣板或腳本。
2. DELEGATE 執行同一層的 `../skill-form-sop/SKILL.md`，把 Phase 1 Step 1 的動作交給它，交回寫好的新 skill，讓 Phase 和步驟怎麼切由它照自己的規則決定，SOP 只寫一次。
3. THINK 對照 Phase 1 Step 1 的動作，檢查新 skill 和它每個子 skill 的 SOP 都寫進了每個動作、意思沒有走樣，Phase 和步驟怎麼切以 form-sop 寫的為準。
   - 如果有漏掉或走樣的動作，就帶著那些動作回到 Phase 1 Step 2。
4. THINK 依照同一層的 `../skill-derive-rule/SKILL.md`、`../skill-derive-template/SKILL.md`、`../skill-derive-script/SKILL.md` 的 description，替寫好的 SOP 的每一步，依使用者對那一步動作的要求，選定交給哪幾個 derive skill，讓哪幾句寫成規則、樣板或腳本，由 derive skill 照它的抽取規則判斷。
   - 如果使用者對這一步的要求只有動作本身，就不交給 derive skill，留在步驟。
5. WRITE 參照本 skill 的 `templates/改動方案.example.md`，照 `templates/改動方案.md` 把 Phase 1 Step 4 選定的 derive skill 寫成改動方案，存進 repo 以外、這次建立專用的暫存資料夾，讓使用者審查時看得到每一步交給了誰，對話被壓縮時也接得上。

## Phase 2 -- 照改動方案展開好規則、樣板和腳本的新 skill

1. DELEGATE 照改動方案，從每個 Phase 的最後一步往前，把每個要展開的步驟，連同使用者對那一步的要求和方案裡替它自己定的決定，交給方案選定的同一層 derive skill：`../skill-derive-rule/SKILL.md`、`../skill-derive-template/SKILL.md` 或 `../skill-derive-script/SKILL.md`，交回寫好的檔案，和改為點名它們的步驟，讓 derive-script 多出的步驟不會改到還沒交的步驟編號。
   - 如果同一步也選了 `../skill-derive-script/SKILL.md`，就先交給它，再把它改寫後的步驟，連同它沒接手的要求，交給其他選定的 derive skill。
2. THINK 對照改動方案，檢查每個要展開的步驟都交給了方案選定的 derive skill，也交回了寫好的檔案，讓方案裡沒有漏交的步驟。
   - 如果 derive skill 交回這一步沒有可寫的，就算它交回了，那一步照舊，不回頭。
   - 如果有漏交或沒交回的，就帶著那些步驟回到 Phase 2 Step 1。

## Phase 3 -- 照改動方案建好、附好授權宣告、引用都對得上、畫好流程圖的新 skill

1. DELEGATE 新 skill 的內容改寫自外部的規格、標準或文章時，執行同一層的 `../skill-write-license-notice/SKILL.md`，把那些來源和新 skill 的資料夾交給它，交回寫好的授權宣告，讓重用新 skill 的人知道怎麼標示來源。
2. DELEGATE 執行同一層的 `../skill-check-references/SKILL.md`，把新 skill 和它每個子 skill 的資料夾交給它，交回點名了卻不存在的檔案、沒有步驟點名的檔案，和一個 skill 不只一份 SOP 的地方。
3. DELEGATE 執行同一層的 `../skill-draw-flowchart/SKILL.md`，把新 skill 和它每個子 skill 的 SKILL.md，連同 Phase 1 Step 5 的暫存資料夾裡 `流程圖.html` 的路徑交給它，交回流程圖的路徑，或畫不出來的行、做不下去的原因，讓使用者審查時看的是建好的 SOP。
4. THINK 連同 Phase 3 Step 1 交回的授權宣告、Phase 3 Step 2 交回的問題和 Phase 3 Step 3 交回的畫不出來的行或原因，對照改動方案和本 skill `rules/`、`templates/` 底下的全部檔案，逐條檢查新 skill。
   - 如果有改寫自外部來源、卻沒交出去或沒寫進授權宣告的，就帶著那些來源回到 Phase 3 Step 1。
   - 如果授權宣告交回了規則、樣板或腳本保留的大段原文，就帶著那幾段回到 Phase 2 Step 1。
   - 如果授權宣告交回了 SKILL.md 保留的大段原文、流程圖交回畫不出來的行或整份不是 SOP 格式，或引用檢查交回一個 skill 不只一份 SOP 的地方，就帶著那幾處回到 Phase 1 Step 2。
   - 如果有點名了卻不存在的檔案，或沒有步驟點名的檔案，就回到 Phase 2 Step 1。
   - 如果引用檢查或流程圖讀不到 SKILL.md，就改傳新 skill 和它每個子 skill 實際的資料夾，回到 Phase 3 Step 2。
   - 如果流程圖寫不進暫存資料夾，就把原因交回給交辦它的 skill，到此結束。
   - 如果有其他不符合的，就回到點名那份檔案的步驟。
