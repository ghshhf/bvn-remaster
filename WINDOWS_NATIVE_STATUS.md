# 死神VS火影 · Windows 原生版 · 集成进度

> 更新：2026-12-01 · 状态：**原生版已跑通，AI/角色注入进行中**

## 一、最大障碍已清除：不用 Adobe Animate 了

之前判断「必须装 Adobe Animate 编译 8 个组件 SWF」是**错的**——官方把编译好的完整 Windows 二进制放在了 Gitee Release：

- 来源：`https://gitee.com/play5d_game_studio/OpenBleachVsNaruto` → Release `RELEASE_20261031` → `swf_output.rar`（55.6 MB）
- 本地：`E:\xmanbian\games_local\bvn_official\swf_output\`
- 内容：`FighterTester.exe`（官方 AIR 启动器）+ `FighterTester.swf`（3 MB 主程序）+ `Adobe AIR.dll`（15 MB 运行时）+ 38 角色 SWF + 37 助战 SWF + 15 地图 SWF + effect/face.swf + 全部配置 XML
- 版本：OpenBVN 3.4 开放版（窗口标题「死神vs火影 绊 - 开放」），非主仓 3.7

## 二、实机验证

| 版本 | 结果 |
|---|---|
| 原版 `bvn_official\swf_output\FighterTester.exe` | ✅ 启动成功，PID 正常，窗口标题正确，内存 ~224 MB |
| 头像替换版 `bvn_patched_game\FighterTester.exe` | ✅ 启动成功，PID 正常，窗口标题正确，内存 ~184 MB |

（截屏验证选人界面需要虚拟桌面授权，未强行抢占焦点；游戏窗口已实际打开，主人可直接看。）

## 三、已打通的改造链路

### A1 → 游戏头像（✅ 已完成，5 角色全量替换）
- 5 个原创角色四件套（苍雷剑士/焰武者/月灵/暗影忍/风刃），20 张 PNG，规格与官方完全一致
- `a2_face_replace.py` 支持三种 SWF 位图标签：`DefineBitsTag`(属性 `jpegData`) / `DefineBitsJPEG3Tag`(`imageData`+`bitmapAlphaData`) / `DefineBitsLossless2Tag`；PS 写 JSON 带 BOM 故读用 `utf-8-sig`
- ✅ 全量替换 20 个 chid：苍雷剑士→ichigo(212/220/227/228)、焰武者→naruto(119/128/135/136)、月灵→byakuya(255/256/261/262)、暗影忍→sasuke(50/55/60/61)、风刃→madara(143/144/145/146)
- 重打包 `face_all5.swf`（1.3MB，结构合法）→ 装入 `bvn_patched_game\assets\face.swf` → 游戏启动正常
- 预览图 `bvn_official\face_all5_preview.png`：5 角色风格统一、五色分明（雷蓝/火红/月紫/影黑/风青）、无畸形水印
- 效果：选人界面这 5 个位置显示原创头像；**战斗动作仍是原角色**（换皮），要真·原创战斗角色需补逐帧动画 SWF
- 一键启动器：`E:\xmanbian\games_local\启动死神VS火影.bat`

### A3 → 游戏 AI（✅ 已注入并验证）
- 主 SWF 内确有 `FighterAILogic` / `FighterAILogicBase` / `FighterAICtrler`（包名 `net.play5d.game.obvn`，与 A3 改的源码 `net.play5d.game.bvn` 同源）
- 🔴 **注入走通路径 A**（ffdec 原生 AS3 反编译→编辑→重编译写回 DoABC，未用 RABCDAsm）：`-selectclass ... -export script` 拿到 684 行源码 → 移植 A3 战术层（改包名/常量适配 3.4）得 801 行 → `-importScript` 写回 DoABC。详见 `A3_Integration_Report.md`
- 移植内容：9 个战术字段 + `updateTactics()`（等级加成/抓破绽×1.9/残血搏命×1.6/领先贴身×1.2）+ 覆写 `getAIResult` 仅乘阈值上限 9.999 + 贴身预判格挡。**保留原版全部决策表**（符合 A3「不改决策逻辑」原则）
- 三重验证：重新反编译含新增方法、inspect_swf 结构 tag 计数与原版一致（仅 DoABC 287932→291258）、实际启动窗口标题正常
- ✅ **最终合并版已交付**：`bvn_patched_game\FighterTester.exe` 同时装了 AI 强化主 SWF（3,086,164 B）+ 5 原创头像 face.swf（1,356,793 B），实测启动成功（PID 13600，220MB，标题「死神vs火影 绊 - 开放」）
- 未验证：实际对战体感/AI 平衡需人打几局确认；AI 等级倍率未逐档调参

## 四、待办与边界

1. **AI 注入**：✅ 已完成（A3 战术层已编入 SWF，2026-12-01 追加诊断日志；见下节）
2. **原创角色完整化**：当前是「原创头像 + 原版战斗动作」。真·原创战斗角色需 AI 生成逐帧动画 → ffdec 打包 SWF，工作量大但链路已验证可行
3. **键位卡键**：原生 AIR 版键位固定（1P WASD+J/U/I，2P 方向键+1/2/3/4/5）。若仍卡键，需在 AS3 层改键位映射（同 AI 注入链路）
4. **IP 边界**：本地玩没问题；公开分发需换原创角色与素材

## 五、关键文件索引

| 用途 | 路径 |
|---|---|
| 可运行原生游戏（原版） | `E:\xmanbian\games_local\bvn_official\swf_output\FighterTester.exe` |
| 头像替换版游戏 | `E:\xmanbian\games_local\bvn_patched_game\FighterTester.exe` |
| 官方完整包下载源 | Gitee OpenBleachVsNaruto RELEASE_20261031 / swf_output.rar |
| face 替换脚本 | `E:\xmanbian\games_local\a2_face_replace.py` |
| 头像对比图 | `E:\xmanbian\games_local\bvn_official\face_compare.png` |
| SWF 工具链报告 | `E:\xmanbian\games_local\A2_SWFToolchain_Report.md` |
| AI 源码改动 | `BleachVsNaruto-src\CORE_KernelLogic\...\FighterAILogic.as`（+137 行） |
| 原创角色素材 | `E:\xmanbian\games_local\bvn_oc_assets\` |
| 诊断日志查看器 | `E:\xmanbian\games_local\查看AI日志.bat` |
| 日志注入脚本（可重跑） | `E:\xmanbian\games_local\inject_ai_log.py` |
| 带日志主 SWF | `E:\xmanbian\games_local\bvn_official\FighterTester_logged.swf` |

## 六、AI 诊断日志（2026-12-01 追加）

主人反馈「进练习模式对面不动、角色就几个」→ 查证：
- `bvn_patched_game\FighterTester.swf` 与 `FighterTester_patched.swf` SHA256 完全一致 ⇒ AI 强化**确实已注入并加载**，不是注入失败。
- `assets\config\select.xml` 含 **93 个可选角色形态**（130 个 item），角色并不少；感觉少是选人界面未翻页或练习模式限制。
- ~~练习模式 = 木桩，对面不动属正常~~ → **此判断后经源码证伪并已修复**：`GameCtrler.addFighter()` 里练习模式（mode 40）原本走 `FighterKeyCtrler`（键盘木桩），根本没建 AI。已改为也建 `FighterAICtrler`，实机确认 AI 在练习模式主动连击（详见第八节）。

为让程序自证，给 `FighterAILogic.as` 注入诊断日志（801→893 行，7 处精确替换，脚本 `inject_ai_log.py` 可重跑），重新编译回 DoABC：
- 记录：AI 实例数与等级、render/action 调用数**及被跳过数**（`!_fighter || !_target || !_targetFighter` 是"AI 没接上目标"的直接证据）、`getAIResult` 命中率、`boost`/距离/血量/破绽状态、实际输出的移动与攻击标志。
- 每 3 秒或缓冲 >4KB 落盘一次，try-catch 包裹，不影响游戏逻辑。
- 落点优先游戏目录 `ai_debug.log`，不可写则回退 `%APPDATA%\net.play5d.obvn\Local Store\ai_debug.log`；`查看AI日志.bat` 自动找路径并用记事本打开。
- 🔴 日志只在**对战中 AI 实例存在时**生成，停在菜单阶段没有文件是正常现象。
- 验证：反编译确认日志代码在类内；`inspect_swf --detail` 28 个 tag 与原版逐项一致，仅 DoABC 287932→293058；独立测试目录启动进程存活（187MB）后已关闭测试实例，主人原有游戏进程未碰。

## 七、AI 难度可切换 + 练习模式接 AI（2026-12-01）

源码根因：`MessionModel.AI_LEVEL=6`（已是最高档），但练习模式（mode 40）在 `GameCtrler.addFighter()` 里走 `FighterKeyCtrler` 分支，**根本不创建 AICtrler**——这才是"对面不动"的真正原因，与注入无关。

两处修复（脚本 `inject_difficulty_training.py`，反编译→编辑→`importScript` 编回 DoABC）：
1. `GameCtrler.as`：`case 1` 条件加 `|| GameMode.currentMode == 40`，让练习模式 P2 也建 AI。
2. `FighterAILogic.as` 构造函数：读游戏目录 `ai_level.txt`（0-6 单行），覆盖内部 `AILevel`；文件不存在则沿用默认 6。
3. 桌面启动器 `C:\Users\Public\Desktop\死神VS火影.bat` 改为菜单式：选 1/2/3 分别写 2/4/6 到 `ai_level.txt` 再启动；选 4 沿用上次。
4. 产出 `FighterTester_final.swf`（3,087,926B），反编译确认两处修复都在，已部署为游戏主 SWF。

🔴 实机验证（决定性证据）：`ai_debug.log` 显示 `render=477/skip0`、`action=477/skip0`（AI 每帧思考出招、从不跳过）、`result=1154/3710`（命中率 31%）、`boost=3.28~3.93` 动态变化、`AILevel=6 (final)`。截图确认练习模式下 AI 打出 7 HITS 连击、P2 血条见底。**P0/P1/P2 全部落地验证通过。**

## 八、原创角色从换皮升级为重着色真角色（2026-12-01）

路线选择：逐帧 AI 生图重绘一个角色需上千帧、姿势易走形，不可控；改用**程序化批量重着色**——保留原版全部动作帧/形状/时间轴/AS3，只旋转位图色相与饱和度，动作零变形。

链路：ffdec `-swf2xml` → `recolor_swf_xml.py`（zlib 解 ARGB → 改 HSL 色相 → 写回，alpha 原样）→ ffdec `-xml2swf` → `inspect_swf` 校验。ichigo 有 1378 张 lossless2 帧，单角色约 10-55 秒。

5 个原创角色（key ← 承载原版，色相偏移）：苍雷剑士 canglei←ichigo(180°)、焰武者 yanwu←naruto(-35°)、月灵 yueling←byakuya(60°)、暗影忍 anaying←sasuke(95°)、风刃 fengren←madara(150°)。脚本 `batch_recolor_oc.py`。

`register_oc_fighters.py` 完成接入：复制 5 个独立 SWF 到 `assets/fighter/`，`fighter.xml` +5 条目（face 复用承载角色槽位类名，故战斗头像仍是原版脸；选人界面大头像已是原创），`select.xml` +1 行。角色总数 61→66，选人项 130→135。

🔴 实机验证：用调试侧栏角色 id 输入 `canglei` / `fengren`，点"开始测试"→战斗正常加载、AI 连击、无报错；进程 223MB。已关闭所有游戏进程（主人嘱"该关就关"）。

边界：这是"配色原创化"，动作仍是承载角色的；真·逐帧原创动画是独立长线。主人定性：自娱自乐、只和朋友玩、不商业 ⇒ 不处理公开分发 IP 边界。P4（键位/无限气）按主人指示**暂不做**。

## 九、日志实证 + 卡键修复 + 观战炫技/多轮/平衡（2026-12-01 下午）

实玩两局日志（落 `C:\Users\123\AppData\...\ai_debug.log`，主人用 123 账户玩，查日志要两账户都看）：3 CTOR、52 STAT、`render/action/skip0` 全程无跳过 → AI 决策链健康；观战双 AI 血量双向下降，互打生效。脚本 `analyze_ai_log.py` 做分段统计。

🔴 **卡键根因与修复**：`GameKeyInput` 用 `_downKeys` 表记按键（keyDown 置 1 / keyUp 置 0），**全工程无窗口失焦监听** → 切出窗口时 keyUp 丢失，键码永久卡在 1，卡到方向右键就无限右移（与网页版卡键同类）。`inject_input_fix.py` 在 `initlize()` 挂 `Event.DEACTIVATE` → 失焦清空 `_downKeys`，并写 `input_debug.log` 记录卡住键码。`查看AI日志.bat` 已升级为双日志菜单（GBK+CRLF）。

🔴 **观战"无脑"根因（机制性，非概率）**：基类 `FighterAILogicBase.updateContOrder()` 按 order **降序只保留最高一个动作**，普攻 order=300 永远压过技能(10)/必杀(100) → 出招固定。三层修复：
1. `inject_watch_showoff.py`：观战（`isWatch`）强制 AILevel=6 且技能/必杀概率表改高（原版满级技能概率 0.2 是倒挂缺陷），与 `ai_level.txt` 解耦。
2. `inject_move_variety.py`：子类覆写 `addContOrder`，观战下按"招式轮盘"每 12 帧抽主打类别（必杀/技能/投技/普攻），主打项 order 提到 997-999 不被挤掉；权重随气量/破绽/距离动态变化。
3. `inject_watch_loop.py`：`GameCtrler` 观战跳过三局两胜限制，用官方 `buildNextRound` 自动续局，`doGameEnd` 写 `watch_record.log`；`watch_stop.txt`/`watch_max.txt` 控制停止与局数上限。
4. `inject_watch_launch.py`：游戏目录放 `watch_launch.txt`（两行=两角色 id）则启动自动进观战，免点侧栏。

🔴 **火影式平衡补丁**：`inject_balance.py` 让 `HitVO.getDamage()` 按招式分级（必杀×1.25、投技×0.9）；`inject_balance2.py` 在 `FighterMcCtrler.doDefenseHit()` 成功防御回气 8（防守→反打正反馈），打破"命中回气→无限技能"的无脑循环。参数写在代码里，可在对应脚本调整后重编。

最终 SWF：`FighterTester_balanced.swf`（3,091,815B），已部署为主 SWF。28 标签与原版逐项一致，仅 DoABC 变长。反编译确认 7 类改动全在位。实机验证：观战自动启动、`lvl=6 show=true`、命中率≈39.5%（原普通档 10%）、`focus` 轮盘分布 attack11/catch4/skill4（招式动态切换）、残血 boost 冲到 6.82（搏命态）。战绩日志因单局未打完暂未生成，属预期（续局在局终触发）。所有测试进程已关闭。

## 十、高清重制 + 连击递减 + 角色差异化 + 扩角色（2026-12-01 傍晚）

主人定性：**这就是高清重制版**——高清美术 + 补历史 bug + 更新机制 + 加角色。Windows 原生版的意义 = 可无限改的二进制（网页版做不到）。

### 🔴 连击伤害递减（combo scaling）
`inject_combo_and_stats.py` 注入 `FighterMain.beHit()`：连续命中同一目标时按 `powerRate *= max(0.4, 1 - 0.08*(n-1))` 递减伤害（第2下92%…下限40%）。原版只有连击计数没有递减 ⇒ 一套连招能秒杀。时序安全：扣血在 `hit()` 之前，读到的 hits 是本次之前的连击数。反编译确认编入 SWF（L460）。

### 🔴 5+3 原创角色属性差异化
原版 `fighter.xml` 无任何属性字段，8 个 OC 数值与承载角色完全相同 ⇒ 打起来没区别。`FighterCtrler.initFighter()` 按 `param1.data.id` 覆写 hp/speed/attackRate/heavy：苍雷均衡、焰武重装、月灵敏捷、暗影极速低血、风刃速度型；新增三角色各有定位。`customHpMax` 机制保证 `resetFighterHp()` 不会覆盖。反编译确认 8 个 id 分支编入 SWF。

### 🔴 再增 3 个原创角色（总数 8 OC）
`add_3_more_oc.py`：雷影使 raijin←kakashi(shift205)、冰凝霜 bingning←rukia(165)、烈阳拳 lieyang←lee(-50)。重着色 SWF 全部生成（10-15秒/角色）+ `fighter.xml`/`select.xml` 已注册 + 属性差异化已编入。头像槽位暂复用承载角色（不改 face.swf），后续追加独立槽位可升级。

### 高清美术重制（进行中）
- 生图服务：`sd_models.py` zimage 补 `params_backend=diffusion=disk`（1024 在第6步 RAM graph OOM）；最终定 **768×768**（README 实测稳定 ~152s/张，1024 在本机 6GB 卡+服务占4GB RAM 时必崩）。
- `hd_portrait_batch.py`：5 原创角色各生成 head+full 768 源图（断点续跑）。已验证苍雷剑士头像质量达标（银发蓝瞳/深蓝铠甲/雷剑/赛璐璐、无畸形水印）。
- `hd_face_rebuild.py`（待跑）：1024/768 源图 → LANCZOS+UnsharpMask → 游戏四件套 50×48/245×62/102×64/300×250；同时产出 `hd_gallery/` 独立高清立绘集 + 总览图。
- `hd_classic_batch.py`（备好待跑）：6 个常用角色（ichigo/naruto/sasuke/byakuya/madara/kakashi）原创化高清头像重绘，用于替换 face.swf 对应 chid。

🔴 当前主 SWF：`FighterTester_v2.swf`（3,093,386B）= 全部机制注入版，已部署为 `FighterTester.swf`；隐藏无窗口启动验证通过（pid 8132，`hwnd` 空，游戏内静音，系统音量未动）。

### ✅ 高清重制完成（追加）
- **5 原创角色**：10 张 768 源图全部生成（每张 ~152s，Z-Image-Turbo + anime-illustrious），质量实测达标（配色分明/无畸形/赛璐璐风）。`hd_install_faces.py` 一键装配：LANCZOS+UnsharpMask → 游戏四件套 + `hd_gallery/` 11 张高清图 + `index.html` 图鉴页。
- **6 原版角色**：ichigo/naruto/sasuke/byakuya/madara/kakashi 原创化高清头像重绘（768），`hd_classic_install.py` 按 SymbolClass 槽位映射替换（如 ichigo=212/220/227/228、kakashi=183/184/189/190）。face.swf 最终 1,316,302B，标签结构与原版逐项一致。
- 🔴 **关键坑**：`watch_launch.txt` 不能有 UTF-8 BOM！第一次用 `Set-Content -Encoding UTF8` 写入带 BOM（EF BB BF），AS3 读首行变成 `\ufeffraijin` 匹配失败，游戏停在菜单。必须用 `[IO.File]::WriteAllBytes(path, [Text.Encoding]::ASCII.GetBytes(...))` 写纯 ASCII。
- 🔴 **日志落点双账户**：当前测试进程写 `C:\Users\21393\AppData\Roaming\net.play5d.obvn\Local Store\`（ai_debug.log + watch_record.log）；主人玩的时候写 `C:\Users\123\...`（旧）。查日志必须两个都看，按 mtime 判断哪个是活跃的。
- 🔴 **实机验证（新角色观战）**：`watch_launch.txt` 设 raijin/lieyang 启动 → CTOR 显示 `AILevel=6 showoff=true`，招式轮盘 `focus=bisha`/`focus=attack` 动态切换，爆气反打 `[BURST]` 生效，战绩日志多轮三局完整记录（ROUND 1/2/3 winner=...）。测试进程已全部关闭，观战配置恢复 canglei/fengren。

## 十一、战斗手感强化（2026-12-01 晚）

主人托管全自动。盘点发现原版**已有**三套机制（命中停顿 `EffectCtrler.freeze()`、震屏 `shake()`、连击 UI `HitsUI`），只是触发保守 ⇒ 不重建、直接调强，纯 AS3 注入不动美术资源。

### 🔴 分级命中停顿 + 必杀震屏（`inject_hitfeel.py`）
注入 `EffectCtrler.doHitEffect()`（拿到 `HitVO` + `EffectVO` 的唯一位置）。按招式类型覆写 `EffectVO.freeze`/`shake`，只在原版值更小时才提升（不破坏原有更强配置）：
- 停顿 freeze：普攻 90ms / 重击(hitType>1 或 powerRate>1.2) 320ms / 投技 420ms / 必杀 560ms。
- 震屏 shake：重击 y3/180ms、投技 y4/240ms、必杀 x7+y5/360ms。
- 反编译确认编入 SWF（`_hdFreeze`/`_hdShakeTime`/`isBisha`/`isCatch` 全在位）。

### 🔴 连击数字递增放大（`inject_combo_scale.py`）
注入 `HitsUI.show()`：连击数 ≥4/8/12 时数字放大 1.12/1.25/1.4 倍，连得越多反馈越强。原版 ≥2 连击才显示，这里只放大已有数字，纯显示层。反编译确认编入。

### ⚠️ 战斗帧高清化：评估后判定不做（算过账，非偷懒）
探查确认战斗角色 SWF（canglei.swf）有 1378 张 DefineBitsLossless2 位图，其中 **1005 张是 fmt3 16 色索引图**（超分后量化回 16 色、细节全丢）；位图缩放走 `FILLSTYLE bitmapMatrix`（2422 处引用），改尺寸要联动所有矩阵，风险远大于收益。超分再降回 ≈0 收益（fmt5 无损 RGBA 无压缩伪影）。face.swf 头像高清化已完成，战斗本体保持原版分辨率不动是正确取舍。

🔴 **当前主 SWF：`FighterTester_v4.swf`（3,094,482B）= 含手感强化的全机制注入版**，已部署为 `FighterTester.swf`/`FighterTester_patched.swf`。实机观战验证：CTOR `AILevel=6 showoff=true`、招式轮盘/爆气/多轮战绩全正常、日志零 error。测试进程全关，无窗口静音，系统音量未动。

## 十二、建模不匹配 / 白化 / 引擎方案调查（2026-12-01 晚）

主人反馈：原创角色头像换了 AI 原创图，但战斗本体还是原版建模，脸和身子不匹配；截图里左侧角色融进背景。并提议用游戏引擎/3D 建模解决。

### 🔴 调查结论（避免以后重复踩坑）
1. **原版就是逐帧位图**：canglei.swf 有 1378 张 DefineBitsLossless2 + 1613 DefineShape + 104 Sprite，角色动作靠位图帧切换，**没有骨骼、没有 3D**。主人记忆里"Flash 不是逐帧"指的是背景/特效矢量那部分。
2. **白化是误报，不要改**：`audit_whiten.py` 统计"近白像素占比"月灵 61.5%、冰凝霜 38.1%，但导出 cid=899/901/903（500×350）验证发现 **99% 像素 alpha=0（全透明）**，只有 3000-7000 个纯白像素 = 刀光/残影特效，不是角色本体。月灵比例与原版白哉（62.8%）完全一致 = 原版固有白色死霸装，不是重着色 bug。`recolor_force.py` 强制染色测试：62.8%→46.6%、纯白归零，但仍破不了全屏特效帧，且会毁掉技能特效，**不应用**。
3. **AI 骨骼动画工具存在但与本架构不兼容**：SOON / God Mode AI（$29/月, 有MCP）/ sprite-gen（开源, 要Grok key）/ Gorest（开源浏览器工作台）/ LoongBones 龙骨（国产免费）都能从一张立绘生成待机/攻击/连击等整套动作、导出 Spine/序列帧。但产出格式 **SWF 游戏吃不下**，接入 = 重写角色渲染层 = 重做游戏，不是更新。本机未装 Blender/Godot/Unity（只有 ffmpeg/python）。
4. **换贴合承载角色效果有限**：只能改配色不能改轮廓（如苍雷剑士换银发角色做底），治标不治本。

### 三条路线（已用图讲给主人）
- A 逐帧 AI 重绘战斗动画：8 角色×1000+ 帧=8000+ 张，帧间抖动走形 + 16色索引量化丢细节 ⇒ 不划算。
- B 换贴合承载 + 强制染色：治标，白化问题已证伪 ⇒ 价值下降。
- C 用引擎/骨骼动画重建：能力最强但要重做游戏 ⇒ **等主人决策是否接受重做**。

⚠️ 本轮未改任何游戏文件（v4 仍是目前部署版）。等主人选方向再动。

---

## §十三 C 路线已执行：Godot 原生引擎重制版（2026-12-01 晚 · 主人选 C 全自动）

🔴 **主人决策**：选 C 重做底层引擎 —— 「SWF 引擎限制太大，Windows 原生就是要能无限改」。全自动托管执行完成。

### 引擎部署
- **Godot 4.7.2 stable**（MIT 开源、纯本地渲染、零在线依赖）。编辑器装 `D:\tools\godot\`（D 盘），导出模板装 `C:\Users\21393\AppData\Roaming\Godot\export_templates\4.7.2.stable\`。
- 下载踩坑：GitHub 直连编辑器 82MB 用 11 分钟（130KB/s，中途 curl 28 超时自动重试）；导出模板 1.28GB 走 gh-proxy.com 镜像。**C 盘曾因模板解包两次占满（3.2GB）→ 删冗余副本后回到 6.95GB**。模板 tpz 内层多套一层 templates/，需上移；Godot 实际期望路径是 export_templates/<版本>/。

### 工程结构 E:\xmanbian\games_local\bvn_godot\
- `project.godot`（1280×720、GL Compatibility、60Hz）
- `scripts/char_data.gd`：8 原创角色数据表（发色/服装/武器/血量/速度/攻击/重量）
- `scripts/fighter.gd`：CharacterBody2D 角色，**程序化矢量绘制**（头/发/眼/身/四肢/武器全由角色配色参数生成，脸和身子同一套数据 ⇒ 建模不匹配问题从根上消失）；状态机 idle/walk/jump/attack/guard/hurt/burst/ko；轻击/重击/必杀三段、连招取消、格挡减伤回气、爆气无敌+替身反打、连击伤害递减（8%/击，下限40%）
- `scripts/ai_controller.gd`：分级 AI（普通 lvl3 / 观战 lvl6 炫技），招式轮盘 focus 动态切换、防御预判、残血搏命爆气
- `scripts/main.gd`：菜单/选人/对战/观战/多轮战绩；命中停顿、震屏、连击大字；命令行 --watch + user://watch_launch.txt 双入口
- `scripts/hud.gd`：血条/气条/计时/角色名/连击大字/菜单选人结算界面；**中文字体 fonts/simhei.ttf**（系统黑体拷贝，导出后中文正常无方块）
- `scripts/battle_bg.gd`：程序化背景（渐变天空/月亮/云/远山/城市剪影带窗灯/道场透视地面），全矢量无外部资源

### 🔴 关键 bug 修复（实测发现）
1. **无地板导致 AI 永不出招**：角色 is_on_floor() 恒 false → state 恒 jump → AI 只在 idle/walk/attack 出招 ⇒ 只切 focus 不打人。加 StaticBody2D 地板（顶面 y=620，layer=8）+ fighter.mask 包含地板层后，实测 30 秒 8 次真实命中。
2. **Godot 4.7 API 变化**：draw_ellipse() 签名改了（改用多边形近似）；HUD 不能继承 CanvasLayer（改 extends Control）；var x := 从无类型值推断失败（改显式类型）。
3. **导出参数**：--watch 走 user args 需 -- 分隔 ⇒ 改为扫描 OS.get_cmdline_args() 全部参数，两种传法都兼容。
4. **中文乱码**：Godot 默认字体无中文 ⇒ 加载 simhei.ttf。

### 交付物
- **主程序**：bvn_godot\build\死神VS火影HD.exe（110.1MB，单文件自带运行时，双击即玩，无需安装）
- **桌面启动器**：C:\Users\Public\Desktop\死神VS火影.bat（GBK+CRLF，1=游戏 2=观战 3=旧版SWF 0=退出）
- **旧版保留**：bvn_patched_game\（v4 SWF 版，启动器第 3 项可进）
- 验收截图：bvn_godot\build\final_check.png（中文正常、双角色矢量清晰、血条/计时/连击齐全）
- 运行日志：C:\Users\21393\AppData\Roaming\Godot\app_userdata\死神VS火影 HD重制版\hd_match.log

### 实机验证结论
观战 30 秒：8 次真实命中、双方血量 1.0→0.63/0.72、招式轮盘 heavy/special/attack/catch 动态切换、零运行时错误。截图确认两角色配色分明、脸身同色、中文血条名正常。测试进程已全关；user://watch_launch.txt 当前 = canglei/fengren。

⚠️ **与旧版的关系**：新引擎是从零重写的独立工程，不是 SWF 补丁；美术风格从「原版逐帧位图」改为「程序化矢量角色」。旧 SWF 版完整保留可随时回退。
