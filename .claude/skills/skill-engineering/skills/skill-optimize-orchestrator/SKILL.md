---
name: skill-optimize-orchestrator
description: 依照使用者的不滿意，或自主優化時找出的問題，改好既有的 skill。使用者對某個 skill 不滿意、要改寫或重構某個 skill，或交代自主優化某個 skill 時使用。
---

# SOP

## Phase 1 -- 本次要解決的問題與它們的根因分析

1. THINK 逐項找出目標 skill 的 SOP、規則、樣板與腳本中，不符合標準的檔案與位置。
   - 前提：使用者交代自主優化，未說明哪裡不滿意
   - 目的：將每個問題作為本次要解決的不滿意
   - 輸入：`git log --format='%h %s' --name-only -- <目標 skill 的資料夾>` 列出的歷史中，反覆改到的檔案
   - 對照：
     - 同一層的 [`../skill-form-sop/`](../skill-form-sop/) 底下的 `rules/` 與 `templates/`
     - 同一層的 [`../skill-form-rule/`](../skill-form-rule/) 底下的 `rules/` 與 `templates/`
     - 同一層的 [`../skill-form-template/`](../skill-form-template/) 底下的 `rules/` 與 `templates/`
     - 同一層的 [`../skill-form-script/`](../skill-form-script/) 底下的 `rules/` 與 `templates/`
     - 同一層的 [`../skill-derive-rule/`](../skill-derive-rule/) 底下的 `rules/` 與 `templates/`
     - 同一層的 [`../skill-derive-template/`](../skill-derive-template/) 底下的 `rules/` 與 `templates/`
     - 同一層的 [`../skill-derive-script/`](../skill-derive-script/) 底下的 `rules/` 與 `templates/`
   - if：未找到問題
     - then：將檢查過的地方交回給交辦它的 skill，到此結束。
2. THINK 將使用者描述的不滿意或 Phase 1 Step 1 找出的問題，分成只改呈現風格的不滿意與要找根因的不滿意。
   - 目的：使只改外觀的不滿意不需做根因分析
   - 依照：本 skill 的 [`rules/呈現風格的異動.md`](rules/呈現風格的異動.md)
   - if：做法由使用者認可的共同改動方案指定
     - then：兩種都不列，以方案的做法作為本次採用的對策。
3. DELEGATE 執行同一層的 [`../skill-analyze-root-cause/SKILL.md`](../skill-analyze-root-cause/SKILL.md)。
   - 前提：有要找根因的不滿意
   - 輸入：
     - 目標 skill
     - Phase 1 Step 2 分出、要找根因的不滿意
     - 使用者不滿意的該次執行的輸入與產出
     - 使用者提出的做法
     - 本次優化專用、repo 以外的暫存資料夾
   - 交回：存進該暫存資料夾的根因分析的路徑
     - 根因分析指到 skill 的部位
     - 根因分析附上分層的對策
     - 根因分析評估過使用者提出的做法
4. THINK 檢查 Phase 1 Step 3 交回的根因分析。
   - 前提：有要找根因的不滿意
   - 對照：Phase 1 Step 2 分出、要找根因的不滿意
   - 檢查項目：
     - 每一個要找根因的不滿意，都寫在根因分析中。
     - 根因分析的預期，依照使用者描述的不滿意撰寫。
   - if：Phase 1 Step 3 交回讀不到的資料夾
     - then：將那些資料夾交回給交辦它的 skill，到此結束。
   - if：前面以外、有不滿意未分析到，或預期與使用者描述的不滿意不同
     - then：帶著那些不滿意回到 Phase 1 Step 3。

## Phase 2 -- 改寫好的 SOP 與改動方案

1. THINK 從根因分析的對策、呈現風格的異動與共同改動方案的做法，選定本次先做的改動與改動層級。
   - 目的：使改動落在根因所在的層級
   - 依照：本 skill 的 [`rules/改動的層級.md`](rules/改動的層級.md)
2. DELEGATE 依改到的是規則或樣板，執行同一層對應的 derive skill。
   - 前提：Phase 2 Step 1 選定的改動，改到同一層的 [`../skill-form-sop/`](../skill-form-sop/) 的規則或樣板
   - 目的：使 skill-form-sop 依照改好的規則撰寫與檢查 SOP
   - 輸入：
     - 改到 skill-form-sop 的改動
     - 點名改到的檔案的 skill-form-sop 步驟
     - 自行替這些改動做出的決定
   - 交回：改好的檔案
   - if：改到規則
     - then：執行同一層的 [`../skill-derive-rule/SKILL.md`](../skill-derive-rule/SKILL.md)。
   - if：改到樣板
     - then：執行同一層的 [`../skill-derive-template/SKILL.md`](../skill-derive-template/SKILL.md)。
3. THINK 檢查 Phase 2 Step 2 交出與交回的改動。
   - 前提：Phase 2 Step 1 選定的改動，改到 skill-form-sop 的規則或樣板
   - 對照：改到 skill-form-sop 規則或樣板的改動
   - 檢查項目：
     - 每一項改動都已交出。
     - 每一項改動都交回了改好的檔案。
   - if：有漏交或未交回的改動
     - then：帶著那幾項回到 Phase 2 Step 2。
4. THINK 擬定目標 skill 的 SOP 要新增、改寫、刪除或搬動的動作、使用者對每個動作的要求，與要刪除的檔案。
   - 目的：
     - 使 skill-form-sop 依照動作改寫 SOP
     - 使 derive skill 依照要求撰寫規則、樣板或腳本
   - 輸入：Phase 2 Step 1 選定的改動與改動層級
   - 依照：本 skill 的 [`rules/被取代的部分.md`](rules/被取代的部分.md)
   - if：是新增或改寫的動作
     - then：寫成最小可執行的動作。
5. DELEGATE 執行同一層的 [`../skill-form-sop/SKILL.md`](../skill-form-sop/SKILL.md)。
   - 前提：Phase 2 Step 4 擬定了要改的動作
   - 目的：
     - 使 Phase 與步驟的切法，由 skill-form-sop 依照自身的規則決定
     - 使 SOP 只寫一次
   - 輸入：Phase 2 Step 4 擬定的動作
   - 交回：改寫好的目標 skill
6. THINK 檢查目標 skill 與它每個子 skill 的 SOP。
   - 前提：Phase 2 Step 4 擬定了要改的動作
   - 對照：Phase 2 Step 4 擬定的動作
   - 檢查項目：
     - 每個動作都改進了 SOP。
     - 每個動作的意思都未走樣。
     - Phase 與步驟的切法以 skill-form-sop 寫的為準，不算走樣。
   - if：有漏改或走樣的動作
     - then：帶著那些動作回到 Phase 2 Step 5。
7. THINK 替本次新增或改寫的步驟，與點名了要改的規則、樣板或腳本的步驟，選定交給哪幾個 derive skill。
   - 目的：使哪幾句寫成規則、樣板或腳本，由 derive skill 依照它的抽取規則判斷
   - 輸入：
     - 使用者對每一步動作的要求
     - 每一步點名的 RuleFile
   - 依照：
     - 同一層的 [`../skill-derive-rule/SKILL.md`](../skill-derive-rule/SKILL.md) 的 description
     - 同一層的 [`../skill-derive-template/SKILL.md`](../skill-derive-template/SKILL.md) 的 description
     - 同一層的 [`../skill-derive-script/SKILL.md`](../skill-derive-script/SKILL.md) 的 description
   - if：這一步的改動已在 Phase 2 Step 2 交出
     - then：不再選定。
   - if：前面以外、這一步的文字由共同改動方案指定
     - then：不交給 derive skill，依照方案的文字。
   - if：前面以外、使用者對這一步的要求只有動作本身，點名的 RuleFile 中也無應寫成樣板或腳本的內容
     - then：不交給 derive skill，要求留在步驟中。
8. WRITE 將改動方案寫入本次優化專用、repo 以外的暫存資料夾。
   - 目的：
     - 供使用者看出每項改動解決的是哪個問題
     - 使對話被壓縮時，後續的步驟仍接得上
   - 輸入：
     - 根因分析的路徑
     - 本次採用的對策
     - Phase 2 Step 1 選定的改動層級
     - Phase 2 Step 4 擬定要刪除的檔案
     - Phase 2 Step 2 交出的 derive skill
     - Phase 2 Step 7 選定的 derive skill
   - 樣板：本 skill 的 [`templates/改動方案.md`](templates/改動方案.md)
   - 範例：本 skill 的 [`templates/改動方案.example.md`](templates/改動方案.example.md)
   - if：Phase 1 Step 3 存了根因分析
     - then：將改動方案存進根因分析所在的資料夾。

## Phase 3 -- 依照改動方案展開好規則、樣板與腳本的 skill

1. DELEGATE 依照改動方案，從每個 Phase 的最後一步往前，執行每一步選定的同一層 derive skill。
   - 前提：改動方案有要新增或修改的規則、樣板或腳本
   - 目的：使 skill-derive-script 多出的步驟，不會改到尚未交出的步驟編號
   - 輸入：
     - Phase 2 Step 2 尚未交出的步驟
     - 使用者對該步驟的要求
     - 改動方案中替該步驟自行做出的決定
   - 交回：
     - 寫好的檔案
     - 點名這些檔案的步驟
   - if：這一步選定了 [`../skill-derive-script/SKILL.md`](../skill-derive-script/SKILL.md)
     - then：先執行它，再將它改寫後的步驟，連同它未接手的要求，交給其他選定的 derive skill。
   - if：前面以外、這一步選定了 [`../skill-derive-rule/SKILL.md`](../skill-derive-rule/SKILL.md) 或 [`../skill-derive-template/SKILL.md`](../skill-derive-template/SKILL.md)
     - then：執行選定的那幾個。
2. THINK 檢查 Phase 3 Step 1 交出與交回的步驟。
   - 前提：改動方案有要新增或修改的規則、樣板或腳本
   - 對照：改動方案
   - 檢查項目：
     - 每一項都交給了改動方案選定的 derive skill。
     - 每一項都交回了寫好的檔案。
   - if：derive skill 交回這一步無可寫的內容
     - then：視為已交回，該步驟維持原樣，不回頭。
   - if：前面以外、有漏交或未交回的項目
     - then：帶著那幾項回到 Phase 3 Step 1。
3. WRITE 刪除改動方案列為要刪除的規則、樣板與腳本。
   - 目的：使目標 skill 只留下新設計用得到的檔案

## Phase 4 -- 附好授權宣告、引用都對得上、畫好流程圖的 skill

1. DELEGATE 執行同一層的 [`../skill-write-license-notice/SKILL.md`](../skill-write-license-notice/SKILL.md)。
   - 前提：本次的改動改寫自外部的規格、標準或文章
   - 目的：使重用目標 skill 的人知道如何標示來源
   - 輸入：
     - 本次改動改寫自的外部來源
     - 目標 skill 的資料夾
   - 交回：寫好的授權宣告
2. DELEGATE 執行同一層的 [`../skill-check-references/SKILL.md`](../skill-check-references/SKILL.md)。
   - 輸入：目標 skill 與它每個子 skill 的資料夾
   - 交回：
     - 點名但不存在的檔案
     - 無步驟點名的檔案
     - 目標不存在的 Markdown 連結
     - 一個 skill 有多份 SOP 的地方
3. DELEGATE 執行同一層的 [`../skill-draw-flowchart/SKILL.md`](../skill-draw-flowchart/SKILL.md)。
   - 目的：供使用者審查改好的 SOP
   - 輸入：
     - 目標 skill 與它每個子 skill 的 SKILL.md
     - 本次優化開始前的 commit
     - Phase 2 Step 8 的暫存資料夾中 `流程圖.html` 的路徑
   - 交回：
     - 流程圖的路徑
     - 畫不出來時，改為交回畫不出來的行或做不下去的原因
4. THINK 逐條檢查改好的目標 skill。
   - 對照：
     - Phase 4 Step 1 交回的授權宣告
     - Phase 4 Step 2 交回的問題
     - Phase 4 Step 3 交回的畫不出來的行或原因
     - 改動方案
     - 本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
   - if：有改寫自外部來源、卻未交出或未寫進授權宣告的內容
     - then：帶著那些來源回到 Phase 4 Step 1。
   - if：前面以外、授權宣告交回了規則、樣板或腳本保留的大段原文
     - then：帶著那幾段回到 Phase 2 Step 7，替點名那幾份檔案的步驟選定改寫它們的 derive skill。
   - if：前面以外、授權宣告交回了 SKILL.md 保留的大段原文、流程圖交回畫不出來的行或整份不是 SOP 格式，或引用檢查交回一個 skill 有多份 SOP 的地方
     - then：帶著那幾處回到 Phase 2 Step 4，列進要改的動作。
   - if：前面以外、有點名但不存在的檔案、目標不存在的 Markdown 連結，或改動方案要留下卻無步驟點名的檔案
     - then：帶著那幾個檔案與連結回到 Phase 2 Step 7。
   - if：前面以外、有改動方案未列出、也無步驟點名的檔案
     - then：帶著那幾個檔案回到 Phase 2 Step 4。
   - if：前面以外、引用檢查或流程圖讀不到 SKILL.md
     - then：改為傳入目標 skill 與它每個子 skill 實際的資料夾，回到 Phase 4 Step 2。
   - if：前面以外、流程圖寫不進暫存資料夾
     - then：將原因交回給交辦它的 skill，到此結束。
   - if：前面以外、有不符合的
     - then：回到點名那份檔案的步驟。
