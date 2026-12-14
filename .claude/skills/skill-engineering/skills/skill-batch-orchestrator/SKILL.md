---
name: skill-batch-orchestrator
description: 同時建立或優化多個 skill，每個 skill 各在自己的分支上完成。使用者一次要建立或優化兩個以上的 skill 時使用。
---

# SOP

## Phase 1 -- 各在自己的分支上建立或優化好的目標 skill

1. THINK 替每個目標 skill 選定交給哪個 skill。
   - 目的：使每個子代理只讀與自己的工作對應的 SOP
   - if：目標 skill 要新建
     - then：選定同一層的 [`../skill-build-orchestrator/SKILL.md`](../skill-build-orchestrator/SKILL.md)。
   - if：目標 skill 要優化
     - then：選定同一層的 [`../skill-optimize-orchestrator/SKILL.md`](../skill-optimize-orchestrator/SKILL.md)。
2. DELEGATE 替每個目標 skill 各開一個子代理，同時執行 Phase 1 Step 1 選定的 skill。
   - 目的：
     - 使彼此獨立的目標 skill 同時進行
     - 使每個目標 skill 由一個代理從頭做到尾
     - 使每條分支各有一個 worktree
       - 一個 worktree 同一時間只能在一條分支上
   - 輸入：
     - 該目標 skill
     - 該目標 skill 專用的 worktree 與分支
   - 交回：
     - 該目標 skill 的分支、改動方案與成果
     - 做不下去時，改為交回原因
       - 例：未找到問題時，檢查過的地方
3. THINK 檢查每個子代理在 Phase 1 Step 2 交回的內容。
   - 對照：Phase 1 Step 1 替每個目標 skill 選定的 skill
   - 檢查項目：
     - 每個目標 skill 都交回了分支與成果，或做不下去的原因。
     - 每條分支只改動該分支的目標 skill，以及該分支改動方案的對策點名的其他 skill。
   - if：有目標 skill 未交回任何內容，或分支改動了對策未點名的其他 skill
     - then：帶著問題回到 Phase 1 Step 2，只重做該目標 skill。
