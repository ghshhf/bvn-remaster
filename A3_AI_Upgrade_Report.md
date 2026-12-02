# A3 — 强化 AI 对战逻辑（Windows 原生版）

## 改动文件
`BleachVsNaruto-src/CORE_KernelLogic/src/net/play5d/game/bvn/fighter/ctrler/ai/FighterAILogic.as`

唯一改动文件。未新增类、未改任何对外 API、未动其余 467 个 AS3 源文件。

## 设计原则
原版 AI 是**纯概率表驱动**：每个决策从静态概率数组按难度取阈值，与 `Math.random()` 比较。
弱点：无记忆、无态势感知——对手硬直时不会乘胜追击，残血不会搏命，贴身出招不会预判格挡。

强化方式：**不改任何原有决策逻辑**，只在概率判定入口 `getAIResult()` 注入一个每帧统一计算的动态倍率 `_boost`，
让原版概率表"活"起来。这样改动集中、可回滚、编译风险最低。

## 具体强化点

| # | 机制 | 触发条件 | 效果 |
|---|---|---|---|
| 1 | 难度连续加成 | AILevel ≥ 3/4/5 | 倍率 ×1.15 / ×1.2 / ×1.25 逐级叠加 |
| 2 | 抓破绽 | 对手处于受击/硬直/冻结 | 倍率 ×1.9，进攻欲望翻倍 |
| 3 | 搏命 | 自身血量<35% 且气≥100 | 倍率 ×1.6，敢放必杀翻盘 |
| 4 | 乘胜追击 | 血量领先且距离<150 | 倍率 ×1.2 |
| 5 | 预判格挡 | 对手贴身出招（<130px） | 独立判定 `getAIResult(0.5,1,2,4,6,8)`，高难度稳定格挡 |
| 6 | 阈值封顶 | 任意倍率叠加后 | 上限 9.999（满分10），避免 100% 触发导致行为僵化 |

## 执行顺序处理
基类 `render()` 先调 `updateActionAI()`（攻击/技能/必杀），子类 `render()` 在 `super.render()` 之后才跑移动/防御层。
因此：
- 覆写 `updateActionAI()`，在方法开头先 `updateTactics()` 一次 → 攻击决策拿到当帧态势；
- 子类 `render()` 里再 `updateTactics()` 一次 → 移动/防御层拿到当帧态势。
- `updateTactics()` 每次都把 `_boost` 重置为 1 再统一计算，杜绝跨方法累积。

## 语法核验
本机无 Adobe/Flex 编译器（见 A2 报告），用去注释后的括号配对检查：
`{}` 110/110、`()` 196/196、`[]` 150/150 全部配对；
`override` 方法签名与基类 `protected function getAIResult(...)` / `protected function updateActionAI()` 一致；
引用的 `hp`/`hpMax`（BaseGameSprite）、`qi`（FighterMain）、`actionState` 及各 `FighterActionState` 常量均已在源码中确认存在。

## 待办（接入完整构建时）
`AILevel` 目前只有 0-5 六档（源码注释写 1-6 但概率表是 6 位）。若要新增"地狱"第七档，
需同时扩充概率数组与 `getAIResult` 的 switch 分支——本轮未做，避免牵动平衡性。

## 回滚
整段强化代码以 `// === 强化 AI：战术状态层 ===` 注释块标记，集中在字段声明区、`updateTactics()`/`getAIResult()`/
`updateActionAI()` 开头、以及 `updateDefenseAI()` 的预判格挡一处。使用 git 可直接 `git diff` 查看并回滚。
