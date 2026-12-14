---
name: skill-batch-orchestrator
description: 同時建立或優化好幾個 skill，每個 skill 各在自己的分支上做好。使用者一次要建立或優化兩個以上的 skill 時使用。
---

# SOP

## Phase 1 -- 各在自己的分支上建好或優化好的 skill

1. THINK 替使用者要處理的每個 skill 選定交給哪個 skill，讓每個子代理只讀它那種工作的 SOP。
   - 如果是新建的，就交給同一層的 `../skill-build-orchestrator/SKILL.md`。
   - 如果是要優化的，就交給同一層的 `../skill-optimize-orchestrator/SKILL.md`。
2. DELEGATE 一個 skill 開一個子代理，各在自己的 worktree 和分支上執行 Phase 1 Step 1 選定的 skill，同時開，交回各自的分支、改動方案和結果，或做不下去的原因，例如沒找到問題時檢查過的地方：每個 skill 要由一個代理從頭做到尾，一份工作副本同一時間也只能在一條分支上。
3. THINK 對照 Phase 1 Step 1，檢查每個 skill 都交回了分支和結果，或做不下去的原因，每條分支只改到它那個 skill，和它的改動方案的對策點名的其他 skill。
   - 如果有 skill 什麼都沒交回，或分支改到對策沒點名的別的 skill，就帶著問題回到 Phase 1 Step 2，只重做那個 skill。
