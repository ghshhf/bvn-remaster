# P2 Bug 修复报告（2026-12-05）

> 范围：`CORE_KernelLogic` 全量 AS3 源码（286 个 .as 文件）。
> 方法：6 个只读侦察代理按模块并行扫描 → 逐条人工读源码验证调用链 → 只保留可静态证明的真 bug → 字节级最小改动修复（保持各文件原始行尾）→ git diff 核验。
> 原则：不臆造、不改数值平衡、不做无意义防御性声明；每个修复都能指出"什么情况下必然出错"。

## 本轮修复清单（22 处 / 18 个文件）

### AI 逻辑（4）

1. **AI 缓存写错对象** `fighter/ctrler/ai/FighterAILogicBase.as:197,201`
   - `isHitDownAct()` 读的是 `_hitDownActCache[hitId]`，写入的却是 `_breakActCache[hitId]`。
   - 后果：击倒动作缓存永不命中（每次重算），且反过来污染 `isBreakAct()` 的破防缓存——AI 连招权重表在 `R_SK_B*`/`R_SK_N*` 之间错误切换。
   - 改：`_breakActCache[hitId]` → `_hitDownActCache[hitId]`（2 处）。

2. **specialSkill 状态残留** `fighter/ctrler/ai/FighterAILogic.as:744`
   - `updateSpecialSkill()` 只在"受击 + 血量≤60% + 气≥150"分支赋值，其余多个 `return` 路径不清零；`FighterAICtrl.specailSkill()` 每帧对外暴露。
   - 后果：一旦触发过被打反击，脱离受击后仍每帧返回 true，气满即无限自动召唤援助，绕过概率判定。
   - 改：函数入口加 `specialSkill = false;`。

3. **ghostStep 状态残留** `fighter/ctrler/ai/FighterAILogic.as:775`
   - `updateGhostStep()` 三处提前 `return`（距离过远/气不足/状态不符）都不清零 `ghostStep`，而同方法的 `ghostJump`/`ghostJumpDowm` 都有 `else` 清零——明显遗漏。
   - 后果：幽步触发后气降到 200 以下，AI 逻辑已不该触发，残留 true 仍反复幽步扣资源。
   - 改：函数入口加 `ghostStep = false;`。

4. **敌方小兵 AI 移动标志残留** `fighter/ctrler/EnemyFighterAICtrl.as:73,226`
   - `_moveLeft/_moveRight/_jump/_jumpDown` 只在 `renderMove()` 内赋值；目标消失（`!_target`）与停止跟随（`!_following`）两条 `return` 路径都不清零，而 getter 每帧读取旧值。
   - 后果：目标死亡/停止跟随后，小兵持续按上一帧方向移动或跳跃。
   - 改：两条 `return` 前补清零。

### 战斗判定（4）

5. **攻击体 Y 轴钳制基准用错** `fighter/FighterAttacker.as:304-310`
   - `yDis = ty - _owner.y` 按 owner 算距离，但钳制回写 `ty = target.y + rangeY.x/y`，X 轴对照实现用的是 `_owner.x`。基准不一致。
   - 后果：目标与 owner 垂直距离大时，Y 方向距离钳制失效，攻击体位置错误。
   - 改：`target.y + rangeY.*` → `_owner.y + rangeY.*`。

6. **特效重试丢失层级参数** `fighter/ctrler/FighterEffectCtrl.as:271`
   - `addFollowEffect(mcName, isUnderBody)` 在 mc 未就绪时重试，闭包里只调 `addFollowEffect(mcName)`，漏传 `isUnderBody`。
   - 后果：延迟创建的跟随特效层级错误（应贴身下层的跑到上层）。
   - 改：重试时补传 `isUnderBody`。

7. **dash 方向键判定用逗号表达式** `fighter/ctrler/FighterKeyCtrl.as:92`
   - `!(GameInputer.up(...), GameInputer.down(...))` 是逗号表达式，整体只取 `down` 的值，`up` 被丢弃，等价于 `!down`。
   - 后果：同时按上+Dash 仍能触发瞬步（本意是上下键都不按时才能 Dash）。
   - 改：展开为 `!up && !down`。

8. **破防扣血后未检查死亡** `fighter/ctrler/mc/FighterMcHurtCtrl.as:837`
   - `doBreakDefense()` 扣血后直接返回，而 `doHurt()`/`doSteelHurt()` 都有 `checkFighterDie` + `die()`。
   - 后果：低血量被破防致死时角色仍存活、不发死亡事件。
   - 改：补死亡检查（与同类一致）。

### 流程 / 数据（4）

9. **BGM 加载进度上报局部变量** `ctrler/SoundCtrl.as:235`
   - 算出总进度 `p = cur / sndLen` 却上报单项进度 `v`，而 `GameStageLoadCtrl` 按总进度消费。
   - 后果：加载多首战斗 BGM 时进度条每首归零回退。
   - 改：`progress(v)` → `progress(p)`。

10. **援助建模忽略 clone 参数** `data/AssisterModel.as:50`
    - `getAssister(id, clone)` 的 `clone` 参数完全没用，而 `FighterModel.getFighter` 同签名会 clone；`GameCtrl` P1/P2 建队时都传 `true`。
    - 后果：P1/P2 选同一援助时共享同一 VO，染色等改动互相污染。
    - 改：按 `FighterModel` 同款实现 clone 分支。

11. **无双存档初始化覆盖** `data/musou/player/MusouPlayerData.as:41`
    - 启动序 `loadSaveData()`（读存档）→ `initData()` → `musouData.init()` 无条件重置金币为 3000、重复 push 起始角色、重建队伍。
    - 后果：二次启动进无双，金币回退、角色重复、队伍顺序丢失，保存后污染存档。
    - 改：`init()` 开头加 `_fighterData.length > 0` 守卫。

12. **卍解结束不恢复滤镜层** `ctrler/effect/EffectBlackBackHandler.as:234`
    - `wanKai()` 里 `setVisibleByClass(BitmapFilterView, false)`，`endBisha()` 有对应 `true` 恢复，`endWanKai()` 遗漏。
    - 后果：卍解结束后角色发光/滤镜层一直隐藏。
    - 改：`endWanKai()` 补 `setVisibleByClass(BitmapFilterView, true)`。

### UI / 工具（8）

13. **玩家指示器 Y 越界钳错轴** `ui/fight/FightUI.as:573`
    - `if (pos.y > 上限) pos.x = ...`，判断 y 却写 x。
    - 后果：角色贴近画面下沿时指示器横向突跳，纵向仍出界。
    - 改：`pos.x` → `pos.y`。

14. **事件移除回调引用不符** `ui/menu/MenuBtn.as:155`
    - 注册的是 `selfHandler`，`removeAllEventListener()` 移除的却是原始 listener。
    - 后果：菜单重建后旧回调仍挂在 UI 上，重复交互 + 内存泄漏。
    - 改：移除 `selfHandler`。

15. **残影淡出遍历中 splice** `views/effects/ShadowEffectView.as:118`
    - 正向遍历 `_bps` 同时 `removeBitmap()` 做 `splice`，跳过下一个元素。
    - 后果：多个残影同帧淡出时跳元素，淡出不齐、多留一帧。
    - 改：倒序遍历。

16. **Boss 列表遍历中 splice** `ui/musou/MusouUI.as:125`
    - `for each` 中 `splice` 同一 Vector，跳过相邻元素。
    - 后果：相邻 Boss 同时死亡时第二个移不掉，血条残留。
    - 改：倒序下标遍历。

17. **SPECIAL 键名不一致** `ui/settings/SetCtrlBtnUI.as:134`
    - 注册键 `jiaohue`，读取键 `beckons`，VO 字段实际叫 `beckons`。
    - 后果：`updateKeyMapping()` 对不存在的键 setKey，SPECIAL 键位设置不刷新。
    - 改：`jiaohue` → `beckons`。

18. **双指触摸回调用错表/键** `utils/TouchUtils.as:208,217`
    - `_callTwoBackMap` 以 DisplayObject 为键，`_twoFingerMap` 以 touchId 为键；代码却用 `TouchPoint` 查前者、用 `p1.target` 查后者。
    - 后果：双指移动/结束回调完全不执行。
    - 改：`_callTwoBackMap[p1]` → `[p1.target]`；`_twoFingerMap[p1.target]` → `_callTwoBackMap[p1.target]`。

19. **对话框构造重复 build** `ui/dialog/AlertUI.as:22`
    - 基类 `MusouConfrimUI` 构造函数已虚调用 `build()`（会分派到子类 override），子类构造又调一次。
    - 后果：`super.build()` 执行两次，创建两个 `_cnTxt` 叠在一起，旧文本泄漏。
    - 改：去掉子类构造中的 `build()`。

20. **KO 震屏时长单位错误** `ui/fight/FightUI.as`
    - `shake(5, 0, 1.5)` 第三参是毫秒整数，handler 用 `time * 0.001 * FPS` 算帧数，1.5 被当成 1ms。
    - 后果：KO 时几乎看不到震屏。
    - 改：`1.5` → `1500`。

> 注：20 个独立缺陷，其中 P2-04（敌方 AI 清零）、P2-01（缓存 2 行）含多处语句，合计 22 处代码改动。
> 精确 diff 统计：18 文件，+38 / -23 行，无行尾污染、无整文件重写。

## 已排除的候选（未改，附理由）

- `hurtBreakHit()` 无 null 检查：调用链入口 `renderHurtBreak()` 先调 `getLastHurtHitVO().isBisha()`，若 `_currentHurts` 为空会先在那里抛错，属同一前置条件，非独立 bug；列入开发方向统一加固。
- 多处 `i.target == target`、`i.id == id` 等"自比较"：实为循环变量与函数参数同名，语义正确。
- `switch` 两处"贯穿"：`SetBtnGroup`/`FollowEffectView` 均有 break 或为末尾 default，脚本误报。
- `defult` 拼写：全工程一致，非 bug。
- `updateTactics()` 双刷新：刻意设计。
- **联机锁帧输入缓存区间错位一帧**（`LockFrameServerLogic`/`ClientLogic` + `LockFrameInputCache.fill`）：涉及同步协议时序，静态无法 100% 证明，且改错会破坏联机——**列入下方开发方向，待实机验证后再动**。
- UDP 短包未校验长度：健壮性增强，非必然 bug，列入开发方向。

## 后续开发方向（按优先级）

### P1 — 需实机验证后修复

1. **联机锁帧区间错位**：`fill(from, to)` 是左闭右开，KEYFRAME=3 时填 0/1/2，但双方先 `++` 再 `renderUpdate()`，实际用 1/2/3，第 3 帧无缓存导致输入回退上一帧。需在真机联机环境验证后，将 `fill` 区间整体 +1。
2. **首包延迟虚高**：`LockFrameClientLogic._delayTimer` 初始为 0，首个 INPUT_UPDATE 把从播放器启动至今的全部时间当 RTT。建议在 `init()`/`reset()` 里初始化为 `getTimer()`。

### P2 — 确定性小修，下一轮可直接做

3. `LanInputSyncCodec` / `LockFrameClientLogic.receiveUpdate` 读包前无 `bytesAvailable` 长度校验，短包会抛 EOFError 逃逸到网络事件处理。
4. `JoySticker.isDown/checkDownValue` 用 `key.id > device.numControls`，合法索引是 `0..numControls-1`，`==` 时会越界；应改 `>=`。
5. `hurtBreakHit()` 等受击查询方法统一加 null 守卫（当前依赖调用顺序隐含保证）。
6. `AssetManager.loadBasic` 的 preload.json / 字体加载失败回调未触发 `back()`，资源失败时加载流程卡死。

### P3 — 架构 / 质量

7. AI 权重表（R_SK_*/R_BS_* 等）硬编码在 `FighterAILogic`，可抽到配置，便于按 AI 等级调参而不改代码。
8. 把本轮用到的启发式扫描脚本沉淀为 `tools/` 下的可选检查脚本，用于回归（需人工确认结果，不作门禁）。
9. 特效/残影缓存的生命周期回归测试覆盖"同帧多对象销毁"路径。
