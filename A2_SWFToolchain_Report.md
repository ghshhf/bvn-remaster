# A2 战斗动画素材工具链验证报告

日期：2026-12-01
目标：验证能否用开源工具绕开 Adobe Animate，把 PNG / AI 生成图替换进角色战斗 SWF。

## 结论

**可行。** 已跑通完整链路：`SWF → (ffdec) → PNG + SWFXML → (改像素) → (ffdec) → 新 SWF`。新 SWF 全量扫描结构合法，且 **DoABC(AS3代码) 与 SymbolClass 载荷哈希与原始逐字节一致**，AS3 反编译输出也完全一致——即替换位图**不会破坏角色内嵌的 AS3 逻辑和导出类**。

关键事实（来自 team-lead 的全量扫描纠正）：36 个 fighters 角色 SWF **全部含 DoABC(tag82) + SymbolClass(tag76)**，此前"无 AS3 代码"的判断是只解析前 60 个标签导致的误判。ichigo.swf 实际有 **72 个 DefineSprite、最大子动画 1260 帧**（`inspect_swf.py --detail` 只显示前 60 标签，会低估）。因此不能用 swfmill 从零重建（会丢 AS3），必须用 ffdec 的 XML 往返方式来只替换图片。

---

## 一、工具链路径

| 工具 | 路径 | 版本 | 说明 |
|---|---|---|---|
| ffdec CLI | `E:\xmanbian\games_local\tools\ffdec\ffdec-cli.exe` | 26.3.0 | 主工具，自带查找 Java 能力，无需手动配 PATH |
| ffdec 完整目录 | `E:\xmanbian\games_local\tools\ffdec\` | 26.3.0 | 从 `C:\Program Files (x86)\FFDec` 复制而来 |
| Java 8 JRE | `C:\Program Files\Java\jre1.8.0_503\bin\java.exe` | 8.0.5030.1 | winget 作为 ffdec 依赖自动安装；`ffdec-cli.exe` 能自动找到它 |
| swfmill（备选） | `E:\xmanbian\games_local\tools\swfmill\swfmill.exe` | 0.3.6 | 原生 exe，无需 Java，已验证 `-h` 可运行 |
| 像素替换辅助脚本 | `E:\xmanbian\games_local\a2_png_replace.py` | - | 需 Pillow（已装 13.0.0） |

**注意**：`ffdec.bat` 依赖 PATH 中的 `java`，当前会话 PATH 是旧的（JAVA_HOME 仍指向已移除的 G 盘），所以**一律使用 `ffdec-cli.exe`**，不要用 `ffdec.bat`。

---

## 二、下载过程踩坑记录（重要）

1. **仓库名纠正**：正确仓库是 `jindrapetrik/jpexs-decompiler`，不是任务描述里的 `jpexs/decompiler-flash`（后者 WebFetch 返回 404）。
2. **SourceForge 不可用**：`sourceforge.net/projects/ffdec/files/` 只有一个 2008 年的 `1.10461 Beta1`，没有现代版本。
3. **curl 直连 GitHub 超时 / SSL 错误**：根因是环境变量 `ALL_PROXY` 和 `NO_PROXY` 被设成了**空字符串**，curl 会把它当成空代理地址。解决办法：所有 curl 命令加 `--noproxy '*'`。加完后 `https://github.com` 返回 200。
4. **ffdec 实际安装方式**：curl 下载 GitHub release 仍不稳定，改用 `winget install --id JPEXS.FFDec --version 26.3.0`（winget 自己能下载 GitHub release），成功后复制安装目录到 tools 下。
5. **swfmill 获取**：官网 `swfmill.org` 下载页有 PHP 报错，但直接 URL 可用：
   `https://www.swfmill.org/releases/swfmill-0.3.6-win32.zip`（7.2MB，curl 加 `--noproxy '*'` 下载成功）。

---

## 三、可用的确切命令

以下 `<CLI>` = `E:\xmanbian\games_local\tools\ffdec\ffdec-cli.exe`
`<SWF>` = `E:\xmanbian\games_local\BleachVsNaruto-TagAssets\shared\assets\assets\packs\fighters\ichigo\ichigo.swf`

### 1. 查看帮助
```
"<CLI>" -help
"<CLI>" -help -export
"<CLI>" -help -xml2swf
```

### 2. 导出全部位图为 PNG/JPG
```
"<CLI>" -export image "E:\xmanbian\games_local\a2_export_ichigo" "<SWF>"
```
实测输出：`Exported image 1110/1110 ... Export finished`，得到 1071 个 PNG + 39 个 JPG（6.1 秒）。
文件名带语义，例如 `5_bsface9.png`、`10_bsface4.png`（169×120，是角色脸部动画帧）。

### 3. 导出 SWFXML
```
"<CLI>" -swf2xml "<SWF>" "E:\xmanbian\games_local\a2_export_ichigo\ichigo.swf.xml"
```
实测得到 7.84MB XML。位图在 XML 里是 `<item type="DefineBitsLossless2Tag" ... bitmapFormat="5" bitmapWidth="169" bitmapHeight="120" zlibBitmapData="78da..."/>`，像素数据为 zlib 压缩后的十六进制。

### 4. 用 AI 图替换某张位图，再打包回 SWF
```
py "E:\xmanbian\games_local\a2_png_replace.py" ^
   "E:\xmanbian\games_local\a2_export_ichigo\ichigo.swf.xml" ^
   5 ^
   "E:\xmanbian\games_local\a2_test_gradient.png" ^
   "E:\xmanbian\games_local\a2_export_ichigo\ichigo_replaced.swf.xml"

"<CLI>" -xml2swf "E:\xmanbian\games_local\a2_export_ichigo\ichigo_replaced.swf.xml" "E:\xmanbian\games_local\a2_replaced_ichigo.swf"
```
说明：`5` 是 characterID；PNG 会被自动 resize 到目标尺寸。

### 5. 检查新 SWF 结构
```
py "E:\xmanbian\games_local\inspect_swf.py" --detail "E:\xmanbian\games_local\a2_replaced_ichigo.swf"
```
注意：`inspect_swf.py` 默认只解析前 60 个标签，会低估 Sprite 数量并漏掉后面的 DoABC；**判断 AS3 是否存在必须用全量扫描**（见下）。

### 6. 全量扫描 + AS3 保真验证（关键）
```
py -c "import sys; sys.path.insert(0,r'E:\xmanbian\games_local'); import scan_all_swf as S; print(S.scan(r'<swf路径>'))"
"<CLI>" -dumpAS3 "<SWF>"
```
`S.scan()` 遍历全部标签，返回 `has_abc / has_symbolclass / sprites / sprite_frames` 等；`-dumpAS3` 输出反编译后的类名列表，可对比原始与重建版是否一致。

### 7. swfmill（备选，备用 XML↔SWF）
```
"E:\xmanbian\games_local\tools\swfmill\swfmill.exe" -h
"E:\xmanbian\games_local\tools\swfmill\swfmill.exe" swf2xml in.swf out.xml
"E:\xmanbian\games_local\tools\swfmill\swfmill.exe" xml2swf in.xml out.swf
```
未用于本次主验证（ffdec 已足够）；swfmill 更适合从零生成 SWF，对已有复杂 SWF 的标签保真度未验证。

---

## 四、验证结果

| 验证项 | 结果 |
|---|---|
| ffdec 导出位图 | 成功，1110 张（1071 PNG + 39 JPG），PNG 文件头 `89 50 4E 47...` 合法 |
| ffdec 导出 SWFXML | 成功，7.84MB，含全部 1110 个位图标签 |
| SWFXML → SWF 往返 | 成功，输出 1,810,617 B（原 1,810,568 B），标签数与原始完全一致 |
| 替换像素 → 重建 | 成功，`5_bsface9.png` 由 32,906 B / hash `68752a2f58cd` 变为 24,919 B / hash `b62b6dba8e15`；其他 1109 张图逐字节不变 |
| 新 SWF 结构检查（全量） | 用 `scan_all_swf.py` 的 `scan()` 全量遍历（不受 60 标签限制）：原始 / 往返 / 替换 / helper 四个 SWF 均为 `abc=True, sym=True, sprites=72, maxframes=1260` |
| **DoABC 载荷保真** | 原始与三个重建 SWF 的 DoABC(tag82) 数据 SHA256 前16位**全部为 `b95ada73d9f91327`**，完全一致 |
| **SymbolClass 载荷保真** | 原始与三个重建 SWF 的 SymbolClass(tag76) 数据 SHA256 前16位**全部为 `64a17d5a387ce256`**，完全一致 |
| **AS3 可反编译性** | `ffdec-cli.exe -dumpAS3` 对原始与替换后 SWF 输出均为 369 字符 / 24 行，**逐字节一致**（类 `bsface1..10`, `ichigo_fla.*`, `main_mc` 全部保留） |
| 视觉确认 | 导出替换后的 `5_bsface9.png` 可见渐变色块，证明像素确实被替换 |

**结论**：ffdec 的 `-swf2xml → -xml2swf` 往返**完整保留 AS3 代码、SymbolClass 导出类映射和全部 72 个 Sprite/1260 帧时间轴**，只改了目标位图。角色 SWF 不可从零重建的限制不影响本路线。

关键中间产物（均保留，未删除任何原文件）：
- `E:\xmanbian\games_local\a2_export_ichigo\`（原始导出）
- `E:\xmanbian\games_local\a2_roundtrip_ichigo.swf`（往返对照）
- `E:\xmanbian\games_local\a2_replaced_ichigo.swf`（替换后成品）
- `E:\xmanbian\games_local\a2_export_replaced\`（替换后导出的图片）

---

## 五、技术细节与限制

1. **像素字节序**：`DefineBitsLossless2` format 5（32位）的 `zlibBitmapData` 解压后字节序为 **ARGB**（A,R,G,B 四字节一组）。这是用原图往返比对得出的（非透明像素 94.5% 完全一致，剩余差异来自 ffdec 导出 PNG 时的颜色处理）。
2. **两种位图格式**：ichigo.swf 共 1045 个 `DefineBitsLossless2`：format 5 = 246 个，format 3（8位索引色）= 799 个。辅助脚本两种都支持：
   - format 5：直接按 ARGB 写像素；
   - format 3：保留原调色板，把新 PNG 每个像素映射到最接近的原有颜色（不扩充调色板，避免改动 `bitmapColorTableSize`）。
3. **AI 图接入方式**：AI 生图工具产出的 PNG 先 resize 到目标帧尺寸，再用 `a2_png_replace.py` 替换对应 characterID，最后 `-xml2swf` 打包。**不需要 Animate / XFL**。
4. **若需整段动画批量替换**：对 XML 中所有目标 characterID 循环调用辅助脚本即可；ffdec 导出文件名带 `_bsfaceN` / 角色名前缀，可据此建立 characterID ↔ 帧序号映射表。
5. **可加载性代理验证**：已确认 `-dumpAS3` 逐字节一致、DoABC/SymbolClass 载荷哈希一致、72 个 Sprite 与 1260 帧时间轴完整——这些是 AS3 逻辑未受损的强证据。**真正未验证项**：新 SWF 在真实 Flash Player / 游戏引擎里的实际播放效果（本任务范围仅限文件结构与素材替换工具链）。DefineBitsJPEG3（带 alpha 的 JPEG）的替换未实测，但 ffdec 同样支持导出/导入。
6. **备选方案（若 ffdec 不可用）**：Python 库 `pyswf` / `swfmm` 可直接读写 SWF 标签；或 swfmill 从 XFL 重建。本次未启用，因为 ffdec 链路已完全跑通。
