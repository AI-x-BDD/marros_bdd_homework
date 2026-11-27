/* What each skill takes from the notes. site.js marks these items on the page and counts
   them beside every chart. A chart id takes the whole chart; a group id takes the group and
   everything drawn inside its frame; any other id takes one item (a box or an arrow). An
   item is taken wherever it is drawn. Why each part is here, and why the rest is not:
   docs/skill收錄報告.md. */
const SKILLS = {
  'double-diamond': {
    skill: 'double-diamond-principle',
    picks: [
      'dd',                                                   // 兩顆鑽石、四個階段
      'loops',                                                // 不是直線：回到起點、早期雛形、回饋
      'use-judge', 'use-team', 'use-plan',                    // 拿來做什麼：判斷專案、對照階段、規劃
      'principles', 'dd-box', 'methods',                      // 框架裡的設計原則、雙鑽石、方法庫
    ],
  },
  'conventional-commits': {
    skill: 'git-conventional-commit',
    picks: [
      'anatomy', 'types', 'breaking', 'examples',             // 規格本身：結構、型別與版本、破壞性變更、七個範例
      'w-changelog', 'w-bump',                                // 為什麼型別要選對：工具依它產出 CHANGELOG、決定版號
      'f-split', 'f-case',                                    // 一則 commit 符合好幾種型別、大小寫
      'f-mistake',                                            // 寫錯或撤回
      'f-early',                                              // 還在初期開發
    ],
  },
  'trunk-based-development': {
    skill: 'trunk-based-development',
    picks: [
      'one-trunk', 'daily',                                   // 一條主幹、每天的節奏
      'factors-5', 'factors-7', 'factors-8', 'factors-9',     // 決定因素：agent 主導交付、agent 版的小瀑布、story 要小、
      'factors-10', 'factors-11',                             //   agent 寫得快也不放大 story、讓 agent 拆 commit、建置時間
      'styles',                                               // 三種做法
      'straight-1', 'straight-2', 'straight-7',               // 直接 commit：小團隊、壞了就 revert、AI 原生的新創
      'straight-g2',                                          //   好處
      'straight-10', 'straight-11', 'straight-12', 'straight-13', 'straight-14', //   挑戰（不含只拉綠 commit 的腳本）
      'straight-18',                                          //   那不算 CI
      'short-lived',                                          // 短命分支
      'ci-2',                                                 // 持續整合：原本的意思
      'ci-g2',                                                //   人的動作：同一套建置腳本、通過才推
      'ci-10', 'ci-14', 'ci-15', 'ci-16',                     //   快速通知、不會錯誤地變綠、永遠綠、進主幹前或後
      'fast-green-5', 'fast-green-6', 'fast-green-8',         // 快速的綠燈建置：本機和遠端、互不當拐杖、同一個腳本、
      'fast-green-10', 'fast-green-11',                       //   反覆 push 的反模式、agent 更容易掉進去
      'fast-green-12', 'fast-green-13', 'fast-green-17',      //   分層測試、mock、沒有 map 時從 diff 猜
      'fast-green-g4',                                        //   綠
      'review-1', 'review-2', 'review-6', 'review-9',         // 持續審查：迅速、先審再開工、共同作者不算審查、同事的 PR
      'review-g3',                                            //   AI 主導審查
      'agents',                                               // 有 coding agent 時
      'flags', 'abstraction',                                 // 功能旗標、抽象分支
      'release', 'from-trunk',                                // 為發布開分支、從主幹發布
      'habits-g1',                                            // 好習慣：日常
      'habits-4', 'habits-5', 'habits-6', 'habits-7',         //   整合（不含 build cop 這類團隊角色）
      'habits-10',                                            //   shared nothing
      'habits-g4',                                            //   工作切法
      'wrong',                                                // 做錯的徵兆
      'alternatives-1', 'alternatives-2', 'alternatives-3', 'alternatives-5', // 其他分支模型：只在必要時開分支、GitHub flow、GitFlow
    ],
  },
};
