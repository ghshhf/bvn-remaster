# 图库（Image Vault）

本机 AI 生成图片的统一归档。所有通过本地生图引擎（sdcpp / Z-Image-Turbo）或外部渠道生成的图片，都汇总在这里，并同步到 GitHub 仓库，方便日后检索、复用与跨设备取用。

## 目录结构

| 目录 | 内容 |
|---|---|
| `references/` | 人工收集的参考图（角色立绘风格参考） |
| `generated/_img_out/` | 本地生图 API 主输出（含角色、场景、LoRA 测试） |
| `generated/sdcpp_test/` | sdcpp 引擎测试输出 |
| `generated/sd_out/` | D:\de\sd-out 早期输出 |
| `generated/douyin/` | 抖音封面／排版相关输出 |
| `phone/` | 从手机（Redmi K60）提取的第一批 50 张二次元角色图 |
| `phone_new/` | 第二批 17 张二次元图（含椰羊、阿尼亚、猫娘等） |
| `phone_videos/` | 从手机提取的 2 个动漫视频（智乃·小小服务生、狗妈6） |

## 统计

- 图片总数：158 张（91 张本地生成 + 67 张手机收集，已清除现实照片和调试废片）
- 视频：2 个（约 17 MB）
- 总大小：约 136 MB
- 格式：PNG / JPG / WEBP / MP4

## 来源说明

`phone/` 与 `phone_new/` 是主人过去收集的第二方素材（非本机制作），统一归档便于检索复用；现实照片不入库。

## 游戏立绘

`anime_card_game` 的 12 名角色立绘取自 `phone/`，按编号匹配属性气质，已安装到 `game/assets/portraits/`。

## 生图环境

- 引擎：`E:\xmanbian\_tools\sdcpp`（stable-diffusion.cpp，CUDA）
- 服务：`python serve.py start`（无窗口，监听 127.0.0.1:8085）
- 模型：`F:\_models\image-gen\z-image\z-image-turbo-Q4_K_M.gguf` + Qwen3-4B 文本编码器 + VAE
- LoRA：anime-illustrious / anime-redmond / anime-lineart / anime-ghibli
- 客户端：`D:\de\tools\img.py`（本地零积分，不调用云端）

## 约定

以后所有生成的图片一律放进本图库对应目录，并同步推送到 GitHub。过程废片和临时截图不入库。
