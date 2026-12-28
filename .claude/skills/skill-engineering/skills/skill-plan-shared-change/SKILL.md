---
name: skill-plan-shared-change
description: 將一個要同時改動好幾支 skill 的需求，擬成共同的做法與每支 skill 要改的地方，供使用者審閱。同一個需求要改動兩支以上的 skill，而使用者尚未認可共同的做法時使用。
---

# SOP

## Phase 1 -- 待使用者審閱的共同改動方案

1. THINK 檢查需要的外面的 skill 都在。
   - 對照：skill-engineering 最上面的 `compatibility`
   - 檢查項目：
     - clarify 的 [`../../../clarify/SKILL.md`](../../../clarify/SKILL.md) 讀得到。
   - if：有讀不到的
     - then：將做不下去的原因交回給交辦它的 skill，到此結束：缺了 clarify、應放在與 skill-engineering 相同的 skills 資料夾、從取得 skill-engineering 的地方一併取得。
2. THINK 找出需求影響到的 skill。
   - 目的：使需求不會只改到其中幾支
   - 輸入：
     - 使用者的需求
     - 使用者點名的 skill
     - 專案中每支 skill 的 SKILL.md
   - 依照：本 skill 的 [`rules/受影響的範圍.md`](rules/受影響的範圍.md)
3. THINK 擬定每支受影響的 skill 都依照的共同做法。
   - 目的：使每支 skill 改完之後，做這件事的方式都相同
   - 依照：本 skill 的 [`rules/共同的做法.md`](rules/共同的做法.md)
4. THINK 擬定每支受影響的 skill 套用共同做法時要改的地方。
   - 目的：使使用者審閱時，知道每一支會變成什麼樣子
   - 輸入：每支受影響的 skill 的 SOP、規則與樣板
   - if：有一支套不上共同做法
     - then：帶著套不上的原因回到 Phase 1 Step 3。
5. WRITE 將共同改動方案寫入 repo 以外、本次改動專用的暫存資料夾。
   - 目的：使使用者認可之後，下一次執行接得上
   - 樣板：本 skill 的 [`templates/共同改動方案.md`](templates/共同改動方案.md)
   - 範例：本 skill 的 [`templates/共同改動方案.example.md`](templates/共同改動方案.example.md)
6. THINK 逐條檢查共同改動方案。
   - 對照：
     - 使用者的需求
     - 本 skill [`rules/`](rules/) 與 [`templates/`](templates/) 底下的全部檔案
   - 檢查項目：
     - 使用者點名的每支 skill，都列在方案中。
     - 需求的每一點，都寫進了共同做法。
   - if：有遺漏的 skill
     - then：帶著遺漏的 skill 回到 Phase 1 Step 2。
   - if：前面以外、需求有未寫進共同做法的地方
     - then：帶著那幾點回到 Phase 1 Step 3。
   - if：前面以外、有不符合的
     - then：回到點名那份檔案的步驟。
   - if：前面以外
     - then：將方案的路徑與內容交回給交辦它的 skill。
