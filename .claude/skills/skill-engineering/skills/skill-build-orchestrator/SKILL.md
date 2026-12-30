---
name: skill-build-orchestrator
description: 依照使用者要的流程，建立 SOP、規則、樣板與腳本都寫好並檢查過的新 skill。要建立新的 skill 時使用。
---

# SOP

## Phase 1 -- 寫好的 SOP 與改動方案

1. THINK 將使用者要的流程，分成目標 skill 要做的最小可執行動作，與使用者對每個動作的要求。
   - 目的：
     - 使 form-sop 依照動作撰寫 SOP
     - 使 derive skill 依照要求撰寫規則、樣板或腳本
2. DELEGATE 執行同一層的 [`../skill-form-sop/SKILL.md`](../skill-form-sop/SKILL.md)。
   - 目的：
     - 使 Phase 與步驟的切法，由 form-sop 依照自身的規則決定
     - 使 SOP 只寫一次
   - 輸入：Phase 1 Step 1 的動作
   - 交回：寫好的目標 skill
3. THINK 檢查目標 skill 與它每個子 skill 的 SOP。
   - 對照：Phase 1 Step 1 的動作
   - 檢查項目：
     - 每個動作都寫進了 SOP。
     - 每個動作的意思都未走樣。
       - 例外：Phase 與步驟的切法，以 form-sop 寫的為準。
   - if：有漏寫或走樣的動作
     - then：帶著這些動作回到 Phase 1 Step 2。
4. THINK 依使用者對每個動作的要求，替寫好的 SOP 的每一步選定交給哪幾個 derive skill。
   - 目的：使哪幾句寫成規則、樣板或腳本，由 derive skill 依照它的抽取規則判斷
   - 輸入：
     - 同一層的 [`../skill-derive-rule/SKILL.md`](../skill-derive-rule/SKILL.md) 的 description
     - 同一層的 [`../skill-derive-template/SKILL.md`](../skill-derive-template/SKILL.md) 的 description
     - 同一層的 [`../skill-derive-script/SKILL.md`](../skill-derive-script/SKILL.md) 的 description
   - if：使用者對一個步驟的要求只有動作本身
     - then：將要求留在該步驟，不交給 derive skill。
5. WRITE 將改動方案寫入 repo 以外、本次建立專用的暫存資料夾。
   - 目的：
     - 供使用者審查時，看到每一步交給了哪幾個 derive skill
     - 使對話被壓縮後，代理仍接得上
   - 輸入：Phase 1 Step 4 選定的 derive skill
   - 樣板：本 skill 的 [`templates/改動方案.md`](templates/改動方案.md)
   - 範例：本 skill 的 [`templates/改動方案.example.md`](templates/改動方案.example.md)

## Phase 2 -- 依照改動方案展開好規則、樣板與腳本的目標 skill

1. DELEGATE 依改動方案，從每個 Phase 的最後一步往前，執行每個要展開的步驟選定的同一層 derive skill。
   - 目的：使 derive-script 多出的步驟，不改動尚未交出的步驟的編號
   - 輸入：
     - 要展開的步驟
     - 使用者對該步驟的要求
     - 改動方案中替該步驟自行做出的決定
   - 交回：
     - 寫好的檔案
     - 改為點名這些檔案的步驟
   - if：方案替該步驟選了 derive-script
     - then：先執行 [`../skill-derive-script/SKILL.md`](../skill-derive-script/SKILL.md)，再將它改寫後的步驟與它未接手的要求，交給該步驟選定的其他 derive skill。
   - if：方案替該步驟選了 derive-rule
     - then：執行 [`../skill-derive-rule/SKILL.md`](../skill-derive-rule/SKILL.md)。
   - if：方案替該步驟選了 derive-template
     - then：執行 [`../skill-derive-template/SKILL.md`](../skill-derive-template/SKILL.md)。
2. THINK 檢查 Phase 2 Step 1 交回的檔案。
   - 對照：改動方案
   - 檢查項目：
     - 每個要展開的步驟，都交給了方案選定的 derive skill。
     - 每個選定的 derive skill，都交回了寫好的檔案。
   - if：derive skill 交回某一步無可寫的內容
     - then：視為已交回，該步驟維持原樣，不回頭。
   - if：有漏交或未交回的步驟
     - then：帶著這些步驟回到 Phase 2 Step 1。

## Phase 3 -- 依照改動方案建立、附上授權宣告、引用都對得上、畫好流程圖的目標 skill

1. DELEGATE 執行同一層的 [`../skill-write-license-notice/SKILL.md`](../skill-write-license-notice/SKILL.md)。
   - 前提：目標 skill 的內容改寫自外部的規格、標準或文章
   - 目的：使重用目標 skill 的人知道如何標示來源
   - 輸入：
     - 改寫所依據的外部來源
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
   - 目的：供使用者審查建好的 SOP
   - 輸入：
     - 目標 skill 與它每個子 skill 的 SKILL.md
     - Phase 1 Step 5 的暫存資料夾中 `流程圖.html` 的路徑
   - 交回：
     - 流程圖的路徑，或畫不出來的行
     - 做不下去的原因
4. THINK 逐條檢查目標 skill。
   - 對照：
     - 改動方案
     - Phase 3 Step 1 交回的授權宣告
     - Phase 3 Step 2 交回的問題
     - Phase 3 Step 3 交回的畫不出來的行或做不下去的原因
     - 本 skill `rules/` 與 [`templates/`](templates/) 底下的全部檔案
   - if：目標 skill 有改寫自外部來源的內容，卻未交給 Phase 3 Step 1 或未寫進授權宣告
     - then：帶著這些來源回到 Phase 3 Step 1。
   - else if：Phase 3 Step 1 交回了規則、樣板或腳本保留的大段原文
     - then：帶著這幾段回到 Phase 2 Step 1。
   - else if：Phase 3 Step 1 交回了 SKILL.md 保留的大段原文、Phase 3 Step 3 交回了畫不出來的行或整份不是 SOP 格式，或 Phase 3 Step 2 交回了一個 skill 有多份 SOP 的地方
     - then：帶著這幾處回到 Phase 1 Step 2。
   - else if：Phase 3 Step 2 交回了點名但不存在的檔案、無步驟點名的檔案，或目標不存在的 Markdown 連結
     - then：回到 Phase 2 Step 1。
   - else if：Phase 3 Step 2 或 Phase 3 Step 3 交回讀不到 SKILL.md
     - then：改傳目標 skill 與它每個子 skill 實際的資料夾，回到 Phase 3 Step 2。
   - else if：Phase 3 Step 3 交回流程圖寫不進暫存資料夾
     - then：將原因交回給交辦它的 skill，到此結束。
   - else if：有不符合的
     - then：回到點名那份檔案的步驟。
