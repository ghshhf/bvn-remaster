# -*- coding: utf-8 -*-
"""追加 Godot 重制版到今日工作区记忆"""
from pathlib import Path

note = r'''

## 2026-12-01 深夜 · C 路线重做引擎 = Godot 原生版（已完成交付）
- 🔴 主人选 C（重做底层引擎）：「SWF 限制太大，Windows 原生就是要能无限改」，全自动托管。
- 🔴 **交付**：`E:\xmanbian\games_local\bvn_godot\build\死神VS火影HD.exe`（110MB 单文件 Godot 4.7.2，双击即玩）。桌面启动器已改为默认新引擎（1游戏/2观战/3旧SWF）。旧版完整保留可回退。
- 🔴 **核心方案**：角色从「原版逐帧位图换色」改为**程序化矢量绘制**（fighter.gd），发色/服装/武器全由角色数据参数生成 ⇒ 脸和身子同一套配色，建模不匹配问题从根上消失，且矢量天然高清。
- 🔴 **已原生实现**：轻/重/必杀三段攻击、连招取消、格挡回气、爆气无敌+替身反打、连击伤害递减、命中停顿、震屏、连击大字、分级AI(lvl3/lvl6炫技)、招式轮盘、观战多轮战绩。
- 🔴 **踩坑（重要）**：① 无地板 StaticBody2D → is_on_floor 恒false → state恒jump → AI只在idle/walk/attack出招 → **只切focus不打人**，加地板+mask含layer8后修复（实测30秒8次命中）；② Godot4.7 API：draw_ellipse签名变、HUD需extends Control不能CanvasLayer、var推断要显式类型；③ 导出参数 --watch 需扫描全部 OS.get_cmdline_args()；④ 默认字体无中文→加载 simhei.ttf；⑤ 模板tpz内层多套templates/层需上移到 export_templates/4.7.2.stable/；⑥ C盘被模板解包占满→删冗余副本回6.95GB。
- 🔴 **引擎路径**：编辑器 D:\tools\godot\；模板 %APPDATA%\Godot\export_templates\4.7.2.stable\；导出命令 `Godot_console.exe --headless --path <proj> --export-release "Windows Desktop" <out.exe>`。
- ⚠️ 新引擎与旧SWF是独立工程，不是补丁关系。状态全本 §十三。
'''

p = Path(r"E:\xmanbian\.workbuddy\memory\2026-12-01.md")
s = p.read_text(encoding="utf-8")
p.write_text(s.rstrip() + "\n" + note, encoding="utf-8")
print("appended", len(note), "chars ->", p)
