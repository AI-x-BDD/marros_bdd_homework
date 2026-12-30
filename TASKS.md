# 待辦

## 1. Skills · `SKILL`

<details open>
<summary>35 項 — ✅ 24 · 📋 9 · ⏳ 1 · ⏸️ 1</summary>

- ⏸️ **SKILL-1** design-class-diagram 的 SOLID 待精修：`rules/類別職責與關係.md` 目前只寫了 S（每個類別只有一個改變的理由）和 D（依賴介面），O、L、I 和高內聚、低耦合還沒寫成可檢查的規則 · 觸發：下次要用類別圖設計功能時
- 📋 **SKILL-2** 實測驗證所有 skill，含類別圖畫法 Rule 2 的 stereotype 去留、不互相點名的 skill 在 `.claude`、`.agents` 兩邊是否都會被觸發，以及 skill-engineering 的建立、優化兩個入口各走一次 · 觸發：交作業之前
- ✅ **SKILL-3** 三支 derive skill（rule、template、script）沒指定目標步驟時怎麼挑：不改 derive，改由 skill-engineering 自主優化時對照 `rules/部位的分派.md` 整份檢查部位，自己挑出該交給 derive 的步驟；部位的分派補上 Rule 2，RuleFile 裡的格式分派給樣板、步驟裡混著的逐項比對分派給腳本
- 📋 **SKILL-4** skill-form-template 還表達不了格式本身就用到 `{{` 的檔案（Mermaid 六角形、Jinja、GitHub Actions 的 `${{ }}`、Python f-string 的 `{{`），會和填位符號混在一起；skill-form-script 的腳本樣板目前靠範例不用 f-string 的 `{{` 避開 · 觸發：做樣板時，內容要用到 `{{` 而卡住
- ✅ **SKILL-5** 補一組優化用的 skill：skill-form-optimization 把先不做的優化寫進目標 skill 的 `memo/優化預估.md`，skill-derive-optimization 先評估 skill 現在的發展，再把該做的預估融入優化方案（兩支都未驗證，實測歸 SKILL-2）
- ✅ **SKILL-6** 補一組腳本用的 skill：skill-form-script 把自動化工作寫成 skill `scripts/` 底下的單檔 Python 腳本，跑過再交付；skill-derive-script 找出步驟裡不必判斷的工作交給腳本，再把步驟改為 DELEGATE（兩支都未驗證，實測歸 SKILL-2；樣板的範例腳本用 `uv run` 和沒有 uv 的退路都跑過）
- ✅ **SKILL-7** 製作 skill 的 9 支 skill 互相走訪一輪：補上 27 個步驟缺的目的，skill-form-rule 的結構檢查改交給腳本，「跨領域的 skill，示範具體和抽象搭配」從優化預估寫成規則
- ✅ **SKILL-8** 補 skill-run-script：執行 skill 腳本的方式（有 uv 用 `uv run`，沒有就依依賴選退路）集中在這一支，其他 skill 的 DELEGATE 只寫腳本、參數和交回什麼（未驗證；2026-12-10 實測一次：新開的子代理照 skill-form-rule 走到執行腳本的那一步，自己叫用了它、用 `uv run` 執行；沒有 uv 的退路還沒實測，歸 SKILL-2）
- ✅ **SKILL-9** 補 skill-engineering：建立或改寫 skill 的編排者。改寫時先重演找根因、等使用者確認，再出改動方案、確認後交給 skill-form-sop 和三支 derive skill，刪掉被取代的流程和檔案，最後用腳本檢查引用；是唯一點名其他製作 skill 的 skill（未驗證）
- ✅ **SKILL-10** 建立和優化拆成 skill-engineering 的兩個入口，各走一份 SOP，不再用 Phase 跳過分岔；根因分析拆成 skill-analyze-root-cause，引用檢查的腳本也照「一支腳本一件事」拆成兩支；skill-form-sop 補上多入口的規則和樣板（都未驗證，實測歸 SKILL-2）
- ✅ **SKILL-11** skill-engineering 當外觀：十支製作 skill 的子 skill 收進它的 `skills/`，由 SOP 用路徑點名、指定 derive 照哪支 form 寫，不再靠 description 觸發；根因分析改成先寫不變量、每一步問會怎麼破壞、分層列對策和取捨；每次優化在目標 skill 的 `memo/優化紀錄.md` 留一行，標題當 `git log -S` 的錨點；description 只寫交出什麼和何時用（都未驗證，實測歸 SKILL-2）
- ✅ **SKILL-12** 補 git-squash-before-push：推送前依主題壓縮還沒推的 commit，再把壓縮後的 SHA 回寫進優化紀錄；優化紀錄改以 SHA 為準、標題為輔。步驟引用改成 Phase 底下縮排 Step，跨 Phase 寫「Phase 1 Step 2」（未驗證；兩支腳本在臨時的 repo 跑過，回寫腳本對本 repo 試跑過，10 條紀錄都對到正確的 commit）
- ✅ **SKILL-13** 外觀依序串接子 skill：derive 系列拆成整理、改寫兩個入口，skill-engineering 依序交給 derive 整理、form 寫檔、derive 改寫，每個子 skill 各開一個子代理、一次一個；skill-derive-optimization 只交使用者確認的優化方案，依預估優化也走改動方案和部位分派。步驟引用一律寫「Phase M Step N」（未驗證；引用檢查和 RuleFile 檢查跑過，整條串接還沒實際走過）
- ✅ **SKILL-14** git-squash-before-push 第一次走完全程後，用 skill-engineering 的優化入口改它，整條子代理串接也是第一次實際走：推送的選擇只問一次，description 改成要問推不推之前就觸發；分組先用 `--dry-run` 試跑，衝突時卡住的 commit 排在原因第一行。所有 skill 拿掉驗證狀態行
- ✅ **SKILL-15** 照使用者審查的三點再走一次優化入口：主幹開發的短命分支等需求方判定階段做完、審查通過才合回主幹，審查要改的改在同一條分支上；兩天（約 16 小時）當檢視任務大小的標準，先記進優化預估，等深度開發 git 工作流時再整合；git-squash-before-push 只併相鄰的 commit、不搬動順序，`--dry-run` 換成只檢查分組的 `--check`；skill-form-script 規定結束碼用 `ExitCode(enum.IntEnum)`、自訂的失敗從 3 起、失敗時 stderr 最後一行印出名稱，既有的 5 支腳本跟著改。README 拿掉驗證狀態
- ⏳ **SKILL-16** git-squash-before-push 交給 Dotfiles 用，取代已刪掉的全域「相機壓縮」 · 等 git-squash-before-push 開發完
- ✅ **SKILL-17** 用 skill-engineering 優化它自己，照使用者審查的幾輪回饋修正：改動方案存成暫存檔，問題和改法寫在同一份方案只問一次；步驟的子情境寫成 if-then 行；優化紀錄改成巢狀摘要；子 skill 由同一個代理照做，只有同時處理好幾個 skill 時才一個 skill 開一個子代理（新增 `sops/多個skill.md`）；依預估優化併進優化入口，自主優化也走優化流程，優化前先研究外部資源；方案附上腳本畫的 HTML 流程圖
- 📋 **SKILL-18** 用 skill-engineering 一支一支優化類別圖的三支 skill，和第一堂課要做的三支 skill（雙鑽石、主幹開發、常規提交） · 觸發：交作業之前
- ✅ **SKILL-19** 減輕 skill-engineering 的優化流程：只改呈現風格的異動不找根因，使用者提的做法對照根因評估、不直接照做；方案改了 SOP 才畫流程圖，另開只畫流程圖的入口（`sops/畫流程圖.md`）；skill-analyze-root-cause 補上沒有那次產出可以重演時的做法：寫法的問題對照檔案找部位，產出的問題編一個最小的輸入重演並寫明是編的
- 📋 **SKILL-20** 另外做一支研究外部做法的 skill：skill-engineering 的優化流程拿掉了每輪都跑的外部研究（等太久），需要對照官方文件、規格或同類 skill 時，改叫用這支 · 觸發：做技術可行性分析的 skill 時
- ✅ **SKILL-21** 再減輕 skill-engineering 的優化流程：拿掉優化紀錄改看 git 歷史、拿掉每輪的外部研究和交接用的暫存檔，改動方案只放根因分析的路徑和採用的對策、不再抄 SOP 全文；流程圖直接畫寫好的 SOP 檔，用 `--base` 比對舊版上色；derive 整理只在有新內容時跑；git-squash-before-push 沒東西可壓就跳過；skill-run-script 只在 `uv run` 跑不起來時用
- 📋 **SKILL-22** trunk-based-development 的規則和兩個測試案例對不上，等使用者決定：`進主幹前的審查.md` Rule 3 要等需求方判定做完才合回，`evals/first-feature-in-worktree` 和 `evals/f4-moving-averages` 則是交代任務時就先說好可以合回。先說好算同意的話，在 Rule 3 補一條；不算的話，把兩個測試案例改成停在送審 · 觸發：交作業之前，或 trunk-based-development 擋下該合的分支時
- 📋 **SKILL-23** skill 的測試結果和使用紀錄改用工具自動收集，不再手寫 MD。先試 Claude Code 內建的 `claude plugin eval`（每次測完自動存資料檔和網頁報告；還沒用這裡的 skill 跑過）；平常用了哪些 skill，從本機的對話紀錄整理（預設只留 30 天）。做好之後，再決定 `docs/觀察紀錄.md` 要不要拿掉 · 觸發：`marros-sdd-` 整套流程跑完一輪時
- ✅ **SKILL-24** 做自己的規格 skill「marros-sdd-specify」：從審過的看盤規格抽出範本，再反推步驟和規則。用社區包裹和看盤的原話各試跑過，照結果改了規則
- ✅ **SKILL-25** 做共用的 clarify skill：把「一次問幾題、怎麼排、怎麼寫」從 marros-sdd-specify 搬出來，其他 skill 也能用；找出需求的缺口留在 marros-sdd-specify。單獨用和從 marros-sdd-specify 叫用各試跑過
- ✅ **SKILL-26** skill-engineering 加上「從成品做出 skill」：skill-refine-artifact 先把成品改到使用者滿意，artifact-to-skill-engineering 再反推步驟和規則，交給原本的建立或優化。用一份學習週報試做過新的 skill；拿成品優化既有的 skill 還沒試過
- 📋 **SKILL-27** 把 `marros-sdd-` 開頭的 skill 和它們叫用的 clarify 包成 plugin。原則上只留一份，以 plugin 為主（使用者，2026-12-28），不另開 repo。做之前先確認：課程平台固定從 `.claude/skills/` 抓 skill，這個路徑不能搬也不能刪，要怎麼只留一份又不影響交作業；包成 plugin 後名稱會不會自動加前綴，要不要拿掉 `marros-sdd-`。包的時候要把哪支 skill 依賴哪支寫進 README，或獨立成一個檔案；現在依賴 clarify 的有 marros-sdd-specify、marros-sdd-technical-research 和 skill-engineering，都寫在 SKILL.md 最上面 · 觸發：`marros-sdd-` 整套流程跑完一輪時
- ✅ **SKILL-28** skill-engineering 的批次處理改成「同一個需求改一群 skill」：先出共同改動方案給使用者審閱，認可後再一支一支改；不再一次建立或優化好幾支互不相關的 skill。用四支虛構的補習班 skill 試跑過；試跑後加的「不重複找根因」還沒跑過
- ✅ **SKILL-29** marros-sdd-specify 的規格寫法變精簡：每條需求分成「必須」與「不可」兩組，沒有可做可不做的；AI 的假設列在規格最後一節的一張表，正文不加括號，使用者同意一條就刪一條。使用者提到的技術只在技術草稿記摘要和提醒，不在寫規格時討論。公式和規定寫進整個專案共用的領域草稿，每一條標明確認過了沒有。用虛構的洗衣機預約試跑過兩次，交誼廳登記和羽球社借球拍各試跑過一次
- ✅ **SKILL-30** 用 SKILL-29 的寫法改寫 `stock-watch/specs/` 的規格，一份一份改：只換寫法，情境和要求一條都不少，逐條對照
- ✅ **SKILL-31** skill-engineering 加上依賴的宣告：會用到外面另一支 skill 時，在 `SKILL.md` 最上面用 `compatibility` 寫明，動手之前先確認它在，不在就停下來說清楚缺哪一支、放哪裡、從哪裡取得（使用者，2026-12-28）。用到卻沒寫明的，由檢查引用的腳本報錯。拿掉 clarify 試跑過兩支：寫規格、改一群 skill 都會停下來，用不到它的畫流程圖照常執行
- ✅ **SKILL-32** 做自己的技術研究 skill「marros-sdd-technical-research」：規格寫好以後，查證每一種做法做不做得到，寫成 `research.md` 給 AI，畫成 `research.html` 給使用者看，並更新整個專案共用的一份 `techstack.md`。從使用者認可的「日 K 線圖」成品反推。試跑過四份規格：看盤的「查價線」和「技術指標」，虛構的社區包裹登記和沒有畫面的食材比價。先提問再繼續、使用者說先不決定、畫圖時發現寫錯退回去改，都實際走過
- ✅ **SKILL-33** skill-engineering 的分支改用 `if`、`else if`、`else`，可以往內再分一層，不再每一條都寫「前面以外」（使用者，2026-12-30）。流程圖認得新舊兩種寫法；它自己的流程和 marros-sdd-technical-research 已經改完，用程式比對過，結果和順序都沒有改變
- 📋 **SKILL-34** 其他 skill 的分支還是「前面以外」的舊寫法：clarify、double-diamond-principle、git-conventional-commit、git-squash-before-push、marros-sdd-specify、trunk-based-development · 觸發：下次改到其中一支 skill 時
- 📋 **SKILL-35** 做抽領域規則的 skill（使用者，2026-12-30）：公式和市場的規定一個主題一份，一直留著，附上標準答案，網頁、後端和以後的 app 都照它檢驗。現在的 `stock-watch/specs/領域草稿.md` 是比對過就刪掉，做的時候一起決定兩者怎麼接。KD 的範例已經做好，照它做 · 觸發：BDD 階段要用到領域規則時
- ✅ **SKILL-36** marros-sdd-technical-research 畫的頁面，編號由上到下遞增，標題用書面語：畫好第一次之後由腳本重編，`research.html`、`research.md` 和 `techstack.md` 一起改；之後新的決定接在最後，看過的編號不再變。用日 K 線圖的 15 個決定重編過一次，三份檔案的連結都對得上。滑到或點到編號、說明，就跳出那個決定在 `research.md` 的全文，由程式帶進來

</details>
