# -*- coding: utf-8 -*-
"""追加 Godot 重制版状态到 WINDOWS_NATIVE_STATUS.md"""
from pathlib import Path

note = r'''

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
'''

p = Path(r"E:\xmanbian\games_local\WINDOWS_NATIVE_STATUS.md")
s = p.read_text(encoding="utf-8")
p.write_text(s.rstrip() + note, encoding="utf-8")
print("appended", len(note), "chars")
