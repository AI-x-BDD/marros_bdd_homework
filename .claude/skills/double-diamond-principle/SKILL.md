---
name: double-diamond-principle
description: 用雙鑽石（Double Diamond：Discover、Define、Develop、Deliver）當流程閘門，把一個需求或 feature 帶到需求方確認過問題和方案、scenario 都通過，問題定義和進度記在 Gherkin feature 檔，換 session 也接得上。每個新需求、新 feature 在寫 scenario 或程式之前都先用；做到一半發現問題和當初想的不一樣、卡住、收到回饋，或要知道做到哪個階段時也用。需求寫的是解法（「加一個按鈕」「改用 X」）而不是問題時，尤其要用。行為不變的修改，例如錯字、文案、改一個設定值，不用；修 bug 會改變行為，要用。它不教設計方法，也不處理組織文化。
---

# 入口

| 使用者要 | 照這份 SOP 做 |
|---|---|
| 只載入這個 skill，還沒給需求 | `sops/待命.md` |
| 開發一個還沒有 feature 檔的需求，或接著做 feature 檔「階段」是發現或定義的需求 | `sops/定義問題.md` |
| 接著做 feature 檔「階段」是發展的需求，或替交付完成的需求帶來回饋 | `sops/發展方案.md` |
| 接著做 feature 檔「階段」是交付的需求 | `sops/交付.md` |
| 問需求做到哪個階段、自己不確定在哪個階段，或接著做已經交付完成、沒帶回饋的需求 | `sops/回報進度.md` |

# 依據

改寫自 Design Council 的 [The Double Diamond](https://www.designcouncil.org.uk/resources/the-double-diamond/) 與 [Framework for Innovation](https://www.designcouncil.org.uk/resources/framework-for-innovation/)（兩頁皆以 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 授權），以及 [History of the Double Diamond](https://www.designcouncil.org.uk/resources/the-double-diamond/history-of-the-double-diamond/)。

四個階段、發散與收斂、過程會繞回去、四條設計原則來自原站。原站把雙鑽石定位成描述過程的共同語言，不是教人怎麼設計的說明書，所以這個 skill 只當流程閘門，方法交給專案自己的流程。關口、過關條件、深淺判斷、兩個收斂點由需求方拍板、brief 寫進 feature 檔，以及階段檢查的格式，是這個 skill 自己的設計。
