# Cities: Skylines 1 拆解记录（存档城市：大县）

时间：2026-09-26 · 拆解对象：F:\steam\steamapps\common\Cities_Skylines + 本机存档

---

## 一、资产结构（本体 16.5 GB）

| 部分 | 体积 | 说明 |
|---|---|---|
| `Cities_Data/` | 13 GB | Unity 资产包（模型/贴图/音频，`.assets` + `.resS`） |
| `Files/` | 3.5 GB | 可读写资源区 |
| ├ `Maps/` | 105 张 `.crp` | 全部官方地图（含各 DLC/创作者包） |
| ├ `Scenarios/` | 14 个 `.crp` | 剧情挑战图 |
| ├ `Radio/` | 856 MB | 84 首 OGG（4 电台：Cities/Classical/GoldFM/Mars）——按你的判断**未保留** |
| ├ `Audio/` | 1.9 GB | `.raw` 未压缩音频，无标签，实用性低——**未保留** |
| ├ `Locale/` | 9 语言 | `.locale` 打包二进制（非 CSV，需 Unity 解包才能读） |
| └ `Templates/` | FBX | 市民/动物骨骼模板（做自定义资产用） |

已装模组（从存档元数据读出）：81 Tiles、Move It、Fine Road Tool / Anarchy、TMPE、Find It、Extra Landscaping Tools、Camera Control，另开 UnlimitedMoney / UnlockAll / UnlimitedSoil / UnlimitedOilAndOre。

---

## 二、逆向成果：`.crp` 容器格式（本次实测）

`.crp` = Colossal Order 自研 CRAP 包，存档与地图通用。结构：

```
char[4] "CRAP" · uint16 version · 长度前缀字符串(steam_id/unknown/mod_name)
uint32 num_files · uint64 end_header_offset
file_table[num_files]: { 文件名, 16B 摘要, uint32, uint64 偏移, uint64 长度 }
```

包内固定 4 片：

| 分片 | 内容 | 可解性 |
|---|---|---|
| `<name>_Data` | 主模拟/地形数据 | **LZ4 分块压缩**，实测熵 7.1–7.2 bits/byte，**纯脚本不可解** |
| `<name>_SteamPreview` | 大预览图 | Unity 序列化头 + 内嵌 PNG，**可提取** |
| `<name>_Snapshot` | 快照（400×400） | 同上，**可提取** |
| `<name>` | 元数据 | Unity BinaryFormatter **明文**，可直接正则读取 |

实测从元数据读出：城市名**大县** · environment=**Tropical** · 时间戳 2026-09-26 03:37 · mods/assets 列表。

工具已固化：`E:\xmanbian\tools_and_notes\csl_crp_unpack.py`
（用法：`python csl_crp_unpack.py <file.crp> --png --meta`）

**结论**：想拿到完整地形/路网，唯一干净路径是游戏内用 CSL Map View mod 导出 `.cslmap`（矢量 XML）。二进制路线到此为止，不再投入。

---

## 三、你提的两个问题，准确定位

### 1. 寻路为什么"感觉烂"——不是 AI 蠢，是规则太死

| 机制 | 实际行为 |
|---|---|
| 路径锁定 | 出发瞬间算好全程，**途中不重新评估**；旁边空路也不改道 |
| 无机会性变道 | 进了哪条车道就一路到底，旁边车道空出来也不换（CO 内部测试过"中途变道"，结果更糟，砍了） |
| 变道决策过晚 | 到路口才发现走错车道 → 三车道横切左转，一次堵一整条 |
| 拥堵兜底 | 车辆卡死到一定程度**直接传送回起点**（防死锁，但很出戏） |
| agent 硬上限 | CS1 **6.5 万**活跃 agent；超了就伪造交通（车凭空出现/消失），此时你看到的拥堵已不是真实需求 |

⇒ 你的直觉是对的：**这是框架层的取舍——用"刚性规则"换可运行的性能**。TM:PE 之所以被称为必需品，就是它让你手动接管这些规则（车道箭头、路口限制、红绿灯、停车 AI）。你已装。

### 2. 电影模式

原版**没有**完整的电影镜头系统——`C` 键运镜来自社区 mod **Cinematic Camera Extended**（打点 → 插值运镜 → 可锁帧率让模拟与录制同步 → 播放时隐藏 UI）。原版只有：
- `F11` 截图 · `F12` Steam 截图 · `Shift+F12` 高清截图
- 自由视角：`WASD` 平移 · `Q/E` 旋转 · `R/F` 升降 · `Z/X` 缩放 · 中键旋转

---

## 四、CS1 真正站得住的几个特点

1. **分区连锁反馈** —— 住宅/商业/工业/办公的需求互相咬合，教育水平直接决定产业升级，这是全作最扎实的系统。
2. **分区政策** —— 按片区独立设税率、禁重工业、鼓励高科技、限停车，是唯一能做出"城市治理感"的地方。
3. **多模式公交** —— 公交/地铁/电车/火车/轮渡/缆车能真正接驳换乘，把车流压下来是这游戏最爽的时刻。
4. **81 Tiles + 地图编辑器 + 2 万+ mod** —— 内容天花板由社区撑起，本体只是骨架。
5. **资产编辑器** —— FBX 直接导入做自定义建筑/车辆（Templates 里的骨骼就是为此）。

---

## 五、已抢救清单（24.7 MB / 151 文件）

```
games_local/csl_skyline/
├ saves/     你的 2 个存档 .crp + 4 张城市快照（大县新档 / 5月旧档）
├ maps/      105 张官方地图快照 PNG
├ templates/ 市民 + 动物 FBX 骨骼模板
└ locale/    中英 .locale 原件
```

配套工具：`tools_and_notes/csl_crp_unpack.py`
