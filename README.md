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
- 高清地图背景：对原版位图做 2 倍超分（Real-ESRGAN），保留原版构图与画风，
  同时等比缩放贴图矩阵，显示尺寸不变、渲染分辨率提升
- 中文招式表：替换原版英文标签，界面文案全中文

## 目录

- `*.py` — 补丁注入与素材生成脚本
- `*.md` — 工具链说明与报告
- `bvn_patched_game/` — 可直接运行的改造版游戏（exe + SWF + 素材）
- `BleachVsNaruto-src/` — 上游 GPL 源码
- `BleachVsNaruto-TagAssets/` — 上游开源素材
- `bvn_oc_assets/` — 生成的原创角色头像与高清背景
- `sr_pipeline/` — 背景超分与界面中文化工具链
- `docs/GAMEPLAY.md` — 玩法、配置项与原创角色说明

## 高清背景的实现方式

![原版与超分对比](docs/hd_compare.png)

地图 SWF 的背景是 `DefineBitsLossless` / `DefineBitsTag` 位图，通过 shape 的
bitmap fill 贴到 800×600 的舞台区域。处理流程：

1. 从上游 GPL 素材中提取原始背景位图（按 `bitmapFormat` 正确解码像素格式）
2. Real-ESRGAN x4plus 放大，再重采样到 2 倍目标尺寸
3. 写回位图 tag 并把 tag 尺寸改为新尺寸
4. 同步把引用该位图的 `bitmapMatrix` 缩放值除以 2，保持显示尺寸不变

只放大到 2 倍是刻意取舍：舞台显示区仅 800×600，2 倍已提供 1.5× 超采样，
同时把解压后显存占用控制在安全范围（4 倍时 15 张地图合计约 225 MB）。

## 运行

双击 `bvn_patched_game/FighterTester.exe`，或用根目录的「启动死神VS火影.bat」。

## 许可

GPL-3.0，沿用上游项目。详见 `LICENSE`。
