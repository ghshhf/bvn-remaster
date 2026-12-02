# A3 强化 AI 集成报告

## 结论
走**路径 A**（ffdec 原生 AS3 反编译 → 编辑 → 重编译写回 DoABC）成功注入。产出 `FighterTester_patched.swf`，已通过源码层、结构层与实际启动三重验证。

## 路径评估
- **路径 A（采用）**：ffdec v26.3.0 提供 `-export script`（DoABC → AS3 文本）与 `-importScript`（AS3 文本 → 重新编译写回 DoABC）。实测单类往返无损：原类反编译 684 行 → 往返后仍 684 行。
- 路径 B（RABCDAsm）：不需要，ffdec 已完整覆盖编辑+重编译闭环。
- 路径 C（补丁说明）：未使用，注入已成功。

## 确切命令（均在 PowerShell 执行）
```powershell
# 1. 导出原版 AI 类完整 AS3 源码（684 行）
ffdec-cli.exe -selectclass net.play5d.game.obvn.fighter.ctrler.ai.FighterAILogic `
  -export script <out_dir> FighterTester.swf

# 2. 导出基类与状态枚举，确认 getAIResult 签名与常量
ffdec-cli.exe -selectclass net.play5d.game.obvn.fighter.ctrler.ai.FighterAILogicBase,`
net.play5d.game.obvn.fighter.data.FighterActionState -export script <out_dir> FighterTester.swf

# 3. 编辑 FighterAILogic.as（移植战术层，改包名/常量适配 3.4）

# 4. 写回 DoABC，产出 patched SWF
ffdec-cli.exe -importScript FighterTester.swf FighterTester_patched.swf <patched_scripts_dir>

# 5. 验证
ffdec-cli.exe -selectclass net.play5d.game.obvn.fighter.ctrler.ai.FighterAILogic `
  -export script <verify_dir> FighterTester_patched.swf
py -3 inspect_swf.py --detail FighterTester.swf FighterTester_patched.swf
```

## 移植内容（3.7 master → OpenBVN 3.4 适配）
A3 源码是官方 3.7 master（包名 `net.play5d.game.bvn`），可运行包是 OpenBVN 3.4（`net.play5d.game.obvn`）。两者 AI 类结构不同（3.7 用静态概率表 + `beginRateObj`，3.4 用内联数组），因此**没有整体替换文件**，而是把 A3 的战术层移植到 3.4 的反编译源码上，保留原版全部决策表：

1. 新增 9 个战术状态字段：`_boost`、`_myHpRatio`、`_foeHpRatio`、`_tacticDistX/Y`、`_foeVulnerable`、`_foeAttacking`、`_desperate`、`_dominant`
2. 新增 `updateTactics()`：每帧计算双方血量比、水平/垂直距离、对手是否破绽（受击/硬直/冻结）、是否出招（攻击/技能/必杀），得出统一倍率——AI 等级加成（≥3 ×1.15、≥4 ×1.2、≥5 ×1.25）、抓破绽 ×1.9、残血搏命（HP<35% 且气≥100）×1.6、领先贴身 ×1.2
3. 覆写 `protected getAIResult(a1..a6)`：保留原版概率表与等级分支，仅在阈值上乘 `_boost`，上限 9.999（避免 100% 命中导致行为僵化）
4. `render()` 与 `updateActionAI()` 开头各调用一次 `updateTactics()`（每帧重算，不累积）
5. `updateDefenseAI()` 中贴身（x<130, y<100）察觉对手出招时，追加预判格挡 `getAIResult(0.5,1,2,4,6,8)`

适配细节：3.4 常量为 `FighterActionState.DEFENCE_ING`（3.7 拼写为 DEFENSE，本次未触及），导入路径全部改为 `net.play5d.game.obvn.*`，`FighterAILogicBase.getAIResult` 确认为 `protected` 且签名一致，可合法覆写。

## 验证结果
1. **源码层**：改造后 801 行（原 684 行，+117 行有效逻辑）
2. **注入确认**：对 patched SWF 重新反编译，FighterAILogic 为 801 行，明确包含 `updateTactics`、`_boost`、`override protected function getAIResult`、`_foeAttacking` 等新增内容
3. **结构校验**：`inspect_swf.py --detail` 显示原版与 patched 标签计数完全一致（sig=ZWS, ver=17, frames=1, fps=30, 28 个 tag），仅 `DoABC` 由 287932 → 291258 字节，无结构损坏；文件 3,085,438 → 3,086,164 字节
4. **实际启动**：复制 `swf_output` 到测试目录、替换 `FighterTester.swf` 为 patched 版后启动 `FighterTester.exe`，窗口标题正确显示「死神vs火影 绊 - 开放」，进程持续存活（PID 12768）
   - 注意：AIR 默认单实例，直接启动第二实例会以退出码 0 转发并退出。为**不干扰用户原有进程**，只在测试副本中把 `META-INF/AIR/application.xml` 的 id 改为 `net.play5d.obvn.patchedtest` 后启动；原有用 户进程未被触碰
5. 顺带把 `E:\xmanbian\games_local\bvn_patched_game\FighterTester_patched.swf`（原为 0 字节占位）填充为正式 patched SWF；未覆盖该目录的 `FighterTester.swf`，原版主 SWF 也未覆盖

## 未验证项
- 未做实际对战试玩。战术行为（抓破绽更凶、残血搏命、预判格挡）需进游戏打几局确认体感与平衡性
- 未移植 3.7 的静态概率表 / `beginRateObj` 优化（改动量大、风险高），只移植了核心战术倍率层——这符合 A3「不改现有决策逻辑」的设计原则
- 各 AI 等级（0–5）的倍率曲线未逐档调参，当前沿用 A3 给的系数

## 文件清单
- `E:\xmanbian\games_local\bvn_official\swf_output\FighterTester_patched.swf` —— 正式产出（3,086,164 字节）
- `E:\xmanbian\games_local\bvn_official\FighterTester_patched_scripts\scripts\net\play5d\game\obvn\fighter\ctrler\ai\FighterAILogic.as` —— 改造后源码（801 行）
- `E:\xmanbian\games_local\bvn_official\FighterTester_full_as3\scripts\...\FighterAILogic.as` —— 原版反编译源码（684 行）
- `E:\xmanbian\games_local\bvn_official\swf_output_patched_run\` —— 启动验证目录（application id 已改为 patchedtest，当前patched 游戏窗口由此目录运行）
- `E:\xmanbian\games_local\bvn_patched_game\FighterTester_patched.swf` —— 0 字节占位已填充
