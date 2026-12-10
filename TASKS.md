# 待辦

## 1. Skills · `SKILL`

<details open>
<summary>7 項 — ✅ 3 · 📋 1 · ⏳ 2 · ⏸️ 1</summary>

- ⏸️ **SKILL-1** design-class-diagram 的 SOLID 待精修：`rules/類別職責與關係.md` 目前只寫了 S（每個類別只有一個改變的理由）和 D（依賴介面），O、L、I 和高內聚、低耦合還沒寫成可檢查的規則
- ⏳ **SKILL-2** 實測驗證所有 skill，含類別圖畫法 Rule 2 的 stereotype 去留，以及不互相點名的 skill 在 `.claude`、`.agents` 兩邊是否都會被觸發（等待：製作 skill 的 skill 全部做完）
- ⏳ **SKILL-3** 三支 derive skill（rule、template、script）補上沒指定目標步驟時怎麼挑（等待：SKILL-2 實測到雙鑽石、主幹開發、常規提交、類別圖開發這些 skill）
- 📋 **SKILL-4** skill-form-template 還表達不了格式本身就用到 `{{` 的檔案（Mermaid 六角形、Jinja、GitHub Actions 的 `${{ }}`、Python f-string 的 `{{`），會和填位符號混在一起；skill-form-script 的腳本樣板目前靠範例不用 f-string 的 `{{` 避開
- ✅ **SKILL-5** 補一組優化用的 skill：skill-form-optimization 把先不做的優化寫進目標 skill 的 `memo/優化預估.md`，skill-derive-optimization 先評估 skill 現在的發展，再把該做的預估融入優化方案（兩支都未驗證，實測歸 SKILL-2）
- ✅ **SKILL-6** 補一組腳本用的 skill：skill-form-script 把自動化工作寫成 skill `scripts/` 底下的單檔 Python 腳本，跑過再交付；skill-derive-script 找出步驟裡不必判斷的工作交給腳本，再把步驟改為 DELEGATE（兩支都未驗證，實測歸 SKILL-2；樣板的範例腳本用 `uv run` 和沒有 uv 的退路都跑過）
- ✅ **SKILL-7** 製作 skill 的 9 支 skill 互相走訪一輪：補上 27 個步驟缺的目的，skill-form-rule 的結構檢查改交給腳本，「跨領域的 skill，示範具體和抽象搭配」從優化預估寫成規則

</details>
