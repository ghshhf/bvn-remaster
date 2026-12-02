# A2 — 战斗动画 SWF 结构分析（绕开 Adobe Animate 的可行性评估）

## 一、实测数据（py scan_all_swf.py / inspect_swf.py）

素材仓库：`BleachVsNaruto-TagAssets`（112 MB），路径
`shared\assets\assets\packs\fighters\<角色>\<角色>.swf`

| 指标 | 实测值 |
|---|---|
| 全部 SWF 文件 | 119 个（成功解析 56，CWS 格式 63 个因压缩差异未解析） |
| 角色战斗 SWF | 36 个（全部 ZWS/LZMA 压缩、ver20、1 帧、30fps） |
| fighters 含 DoABC（内嵌 AS3） | **36/36 全部含** |
| fighters 含 SymbolClass（导出类） | 36/36 |
| fighters 含 Sprite 子动画 | 36/36，最多 1730 帧 |
| ichigo.swf 精确标签统计 | 2362 个标签；DoABC×1、SymbolClass×1、DefineSprite×72、DefineShape×895、DefineBitsJPEG3×26、DefineBitsLossless2(tag36)×872、DefineBitsJPEG2×39、DefineSound×67 |
| ichigo.swf 解压后大小 | 2,162,322 字节（压缩后 1,810,568） |

### 纠正记录
早期只读前 60 个标签时误判"角色 SWF 无 AS3 代码、是纯素材容器"。
全量扫描证明**角色 SWF 内嵌完整 AS3 逻辑（DoABC）+ 导出类（SymbolClass）**。
因此不能从零用 swfmill 重建（会丢失 AS3 与导出类），必须从原 SWF 出发做资源替换。

## 二、ZWS 解压算法（已实现于 inspect_swf.py / scan_all_swf.py）

```
ZWS = "ZWS" + ver(1B) + uncompressed_len(4B LE) + compressed_len(4B LE) + LZMA_props(5B) + RAW_LZMA
props[0] -> lc = p%9, lp = (p//9)%5, pb = (p//9)//5
props[1:5] -> dict_size (LE)
用 lzma.FORMAT_RAW + FILTER_LZMA1 解压 raw[17:]，得到的数据拼接在 raw[:8] 之后即为标准 FWS 内容。
```
CWS 用 zlib 解压 raw[8:]；本次 63 个 assists SWF 报 "incomplete/truncated"，疑似分段或不同封装，暂不影响主线。

## 三、结论：A2 可行路线

**路线 = ffdec（JPEXS Free Flash Decompiler，GPL）做"图片资源替换重打包"**

1. ffdec 打开原角色 SWF → 导出其内嵌图片资源（PNG/JPEG）
2. 用 AI 生成的原创图（或高清重绘）替换指定图片标签
3. ffdec 重新打包导出 SWF —— **保留全部 DoABC/SymbolClass/时间轴/Sprite 动画**
4. 用 inspect_swf.py 验证新 SWF 结构合法（仍有 DoABC、SymbolClass、Sprite）

这条路绕开了 Adobe Animate（无需商业软件编译 fla），且保留角色全部招式逻辑。
ffdec 正确仓库：`jindrapetrik/jpexs-decompiler`（不是 jpexs/decompiler-flash）。

## 四、仍需验证 / 风险

- ffdec 命令行版 `ffdec-cli.exe` 的批量替换图片命令语法（工具链 agent 验证中）
- Java 依赖：本机无 java，需自带 JRE 的独立版或便携 JRE
- 替换图片后 SWF 内尺寸/坐标系是否与原图一致（需逐角色核对 DefineBits 尺寸）
- 逐帧动画＝图+时间轴：Sprite 帧结构由原 SWF 保留，AI 只需替换"每一帧的图片"，工作量≈角色帧数（可达上千帧），故近期优先替换**静态头像/立绘**（游戏直接读 PNG），战斗动画替换作为长线。

## 五、IP 边界
死神/火影为有版权动漫 IP。原作是非商业同人、GPL 开源。本地自建版本自玩无碍；
对外分发需换原创角色与素材——本项目 A1 批量生成的原创角色正是为此准备。
