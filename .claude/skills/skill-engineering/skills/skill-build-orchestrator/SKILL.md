---
name: skill-build-orchestrator
description: 照使用者要的流程建好一個新的 skill，SOP、規則、樣板和腳本都寫好、檢查過。要建立新的 skill 時使用。
---

# SOP

## Phase 1 -- 使用者確認的建立方案和寫好的 SOP

1. THINK 從使用者要的流程，擬定新 skill 的 SOP，每一步先寫成最小可執行的動作，作為交給 derive skill 的主幹。
2. THINK 依照同一層的 `../skill-derive-rule/SKILL.md`、`../skill-derive-template/SKILL.md`、`../skill-derive-script/SKILL.md` 的 description，替 Phase 1 Step 1 SOP 的每一步，依使用者對那一步的要求選定交給哪幾個 derive skill，讓哪幾句寫成規則、樣板或腳本，由 derive skill 照它的抽取規則判斷。
   - 如果使用者對這一步的要求只有動作本身，就不交給 derive skill，留在步驟。
3. WRITE 參照本 skill 的 `templates/改動方案.example.md`，照 `templates/改動方案.md` 把 Phase 1 Step 2 選定的 derive skill 寫成改動方案，存進 repo 以外、這次建立專用的暫存資料夾，讓對話被壓縮時接得上。
4. DELEGATE 執行同一層的 `../skill-form-sop/SKILL.md`，把 Phase 1 Step 1 擬定的 SOP 交給它，交回寫好的新 skill，讓 SOP 只寫一次，使用者審的就是真正的檔案。
5. THINK 對照 Phase 1 Step 1 擬定的 SOP，檢查新 skill 和它每個子 skill 的 Phase 和步驟都照它寫了。
   - 如果有不符合的，就帶著不符合的地方回到 Phase 1 Step 4。
6. DELEGATE 使用者沒交代做完再審時，執行同一層的 `../skill-draw-flowchart/SKILL.md`，把新 skill 和它每個子 skill 的 SKILL.md，連同 Phase 1 Step 3 的暫存資料夾裡 `流程圖.html` 的路徑交給它，交回流程圖的路徑，或畫不出來的行。
7. THINK 使用者沒交代做完再審時，依 Phase 1 Step 6 交回的結果，決定先改 SOP 還是給使用者看流程圖。
   - 如果交回了畫不出來的行，就帶著那幾行回到 Phase 1 Step 4。
8. ASK 給使用者 Phase 1 Step 3 的改動方案，和有畫的話 Phase 1 Step 6 的流程圖的路徑，請使用者確認。
   - 如果要調整 SOP，就回到 Phase 1 Step 1。
   - 如果只調整交給哪個 derive skill，就回到 Phase 1 Step 2。
   - 如果使用者交代做完再審，就不問，照方案往下，把方案和 Phase 3 Step 3 的流程圖路徑列進最後交給使用者審查的結果。

## Phase 2 -- 照確認的方案展開好規則、樣板和腳本的新 skill

1. DELEGATE 照確認的方案，從每個 Phase 的最後一步往前，把每個要展開的步驟，連同使用者對那一步的要求，交給方案選定的同一層 derive skill：`../skill-derive-rule/SKILL.md`、`../skill-derive-template/SKILL.md` 或 `../skill-derive-script/SKILL.md`，交回寫好的檔案，和改為點名它們的步驟，讓 derive-script 多出的步驟不會改到還沒交的步驟編號。
   - 如果同一步也選了 `../skill-derive-script/SKILL.md`，就先交給它，再把它改寫後的步驟，連同它沒接手的要求，交給其他選定的 derive skill。
2. THINK 對照確認的方案，檢查每個要展開的步驟都交給了方案選定的 derive skill，也交回了寫好的檔案，讓方案裡沒有漏交的步驟。
   - 如果 derive skill 交回這一步沒有可寫的，就算它交回了，那一步照舊，不回頭。
   - 如果有漏交或沒交回的，就帶著那些步驟回到 Phase 2 Step 1。

## Phase 3 -- 照確認的方案建好、附好授權宣告、引用都對得上、畫好流程圖的新 skill

1. DELEGATE 新 skill 的內容改寫自外部的規格、標準或文章時，執行同一層的 `../skill-write-license-notice/SKILL.md`，把那些來源和新 skill 的資料夾交給它，交回寫好的授權宣告，讓重用新 skill 的人知道怎麼標示來源。
2. DELEGATE 執行同一層的 `../skill-check-references/SKILL.md`，把新 skill 和它每個子 skill 的資料夾交給它，交回點名了卻不存在的檔案、沒有步驟點名的檔案，和一個 skill 不只一份 SOP 的地方。
3. DELEGATE 執行同一層的 `../skill-draw-flowchart/SKILL.md`，把新 skill 和它每個子 skill 的 SKILL.md，連同 Phase 1 Step 3 的暫存資料夾裡 `流程圖.html` 的路徑交給它，交回流程圖的路徑，或畫不出來的行，讓使用者審查時看的是建好的 SOP。
4. THINK 連同 Phase 3 Step 1 交回的授權宣告、Phase 3 Step 2 交回的問題和 Phase 3 Step 3 畫不出來的行，對照確認的方案和本 skill `rules/`、`templates/` 底下的全部檔案，逐條檢查新 skill。
   - 如果有改寫自外部來源、卻沒交出去或沒寫進授權宣告的，就帶著那些來源回到 Phase 3 Step 1。
   - 如果授權宣告交回了 SKILL.md 保留的大段原文，就帶著那幾段回到 Phase 1 Step 4。
   - 如果授權宣告交回了規則、樣板或腳本保留的大段原文，就帶著那幾段回到 Phase 2 Step 1。
   - 如果有畫不出來的行，例如回到不存在的步驟、重複的編號，就帶著那幾行回到 Phase 1 Step 4。
   - 如果有點名了卻不存在的檔案，或沒有步驟點名的檔案，就回到 Phase 2 Step 1。
   - 如果有 `sops/` 或入口表，就帶著那幾個 skill 回到 Phase 1 Step 4。
   - 如果有讀不到 SKILL.md 的資料夾，就改傳新 skill 和它每個子 skill 實際的資料夾，回到 Phase 3 Step 2。
   - 如果有其他不符合的，就回到點名那份檔案的步驟。
