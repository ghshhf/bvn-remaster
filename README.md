# 死神 VS 火影 — Windows 增强整合版

基于 GPL-3.0 开源项目《Bleach vs Naruto》的补丁工具链与独立 Windows 运行版。

## 这是什么

原作是一款 GPL-3.0 的 AIR/Flash 格斗游戏。本仓库收录用于修改其 SWF 的脚本、生成的素材，以及原生运行所需的配置，属于整合与改造工具集，非官方发布。

角色设计、美术与游戏素材版权归原权利人所有。本仓库的改造内容仅供非商业、个人学习与研究使用。

## 功能

- 独立 Windows 启动器：游戏 / 观战 / 退出
- 强化 AI：可调难度、观战模式、练习模式
- 游戏内静音、连击递减、伤害调节、打击感与震屏调整
- 原创角色：独立头像槽位 + 本地生成的高清头像
- AI 重绘的高清地图背景

## 目录

- `*.py` — 补丁注入与素材生成脚本
- `*.md` — 工具链说明与报告
- `bvn_patched_game/` — 可直接运行的改造版游戏（exe + SWF + 素材）
- `BleachVsNaruto-src/` — 上游 GPL 源码
- `BleachVsNaruto-TagAssets/` — 上游开源素材
- `bvn_oc_assets/` — 生成的原创角色头像与高清背景

## 运行

双击 `bvn_patched_game/FighterTester.exe`，或用根目录的「启动死神VS火影.bat」。

## 许可

GPL-3.0，沿用上游项目。详见 `LICENSE`。
