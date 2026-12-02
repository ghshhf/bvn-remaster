# 死神VS火影 Windows 原生版 — 三线进展总览

日期：2026-12-01

## ✅ A1 — 5 个原创角色头像（已交付）

产出目录：`games_local\bvn_oc_assets\<角色名>\face\`

| 角色 | 设定 | 四件套 |
|---|---|---|
| 苍雷剑士 canglei | 银发冰瞳/深蓝铠甲/雷剑 | ✅ 50×48 / 245×62 / 102×64 / 300×250 |
| 焰武者 yanwu | 红发/赤黑武士甲/火刀 | ✅ 同上 |
| 月灵 yueling | 紫发/白衣/月杖 | ✅ 同上 |
| 暗影忍 anaying | 黑发/暗色忍装/双匕 | ✅ 同上 |
| 风刃 fengren | 青发/白青武服/风刃臂铠 | ✅ 同上 |

- 共 20 个 PNG，`verify_assets.py` 验收全部通过；总预览 `bvn_oc_assets\preview_all.png`。
- 生成脚本：`gen_oc_batch.py`（改 `CHARACTERS` 列表即可扩角色；Z-Image-Turbo + anime-illustrious LoRA）。
- 🔴 关键参数：`--params-backend diffusion=disk`（否则 z-image 权重超 sd-cli 默认 RAM 预算报 `RAM weight capacity exceeded`）。

## ✅ A2 — 战斗动画工具链打通，绕开 Adobe Animate（已验证）

完整报告：`A2_SWFToolchain_Report.md`；结构分析：`A2_Analysis.md`

链路：`SWF --ffdec--> PNG + SWFXML --替换像素--> ffdec --> 新 SWF`，标签结构与原版逐字节一致（含 DoABC/SymbolClass/Sprite）。

- ffdec CLI：`games_local\tools\ffdec\ffdec-cli.exe`（v26.3.0，配 JRE8；勿用 ffdec.bat）
- 替换脚本：`a2_png_replace.py`（支持 DefineBitsLossless2 format5 ARGB / format3 索引色）
- 备选：swfmill 0.3.6（`tools\swfmill\swfmill.exe`）
- 验证产物：`a2_replaced_ichigo.swf`（替换一张脸部帧，AST/导出类 SHA256 与原版一致）
- 🔴 纠正：角色 SWF **含内嵌 AS3（DoABC）+ 导出类**，不能从零重建，只能"替换图片重打包"。
- 未验证：新 SWF 在真实 Flash Player/游戏引擎的播放效果。

## ✅ A3 — 强化 AI 对战逻辑（已改代码）

改动文件：`BleachVsNaruto-src\...\ai\FighterAILogic.as`（+137 行纯新增，git 可回滚）
说明：`A3_AI_Upgrade_Report.md`

在概率判定入口注入战术倍率 `_boost`：难度加成 / 抓破绽×1.9 / 搏命×1.6 / 乘胜追击×1.2 / 预判格挡 / 阈值封顶 9.999。语法核验通过（括号配对、字段常量均存在）。
🔴 未做真机编译验证（本机无 Adobe Animate/Flex SDK）。

## 下一步（待主人定）

1. **打包 Windows exe**：仍卡在官方主程序需 Adobe Animate 编译 FlashSrc 的 8 个组件 SWF（component/shared/sound/effect + 5 字体）。可选：找官方现成 exe 二进制（官网网盘）作外壳，再用 mod 机制替换角色/AI；或想办法用 ffdec 生成这 8 个组件 SWF。
2. **真实运行验证**：把 AI 强化代码编进 SWF、把原创角色接入 `config/packs.json`，需在构建环境齐全后做。
3. **战斗动画替换**：A2 已打通链路，但一个角色可达上千帧，AI 生图逐帧替换成本高；建议先替换静态头像/ASSA 图，逐帧动画作为长线。
