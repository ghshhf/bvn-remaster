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

## 统计

- 图片总数：91 张（已清除调试废片）
- 总大小：约 63 MB
- 格式：PNG / JPG / WEBP

## 生图环境

- 引擎：`E:\xmanbian\_tools\sdcpp`（stable-diffusion.cpp，CUDA）
- 服务：`python serve.py start`（无窗口，监听 127.0.0.1:8085）
- 模型：`F:\_models\image-gen\z-image\z-image-turbo-Q4_K_M.gguf` + Qwen3-4B 文本编码器 + VAE
- LoRA：anime-illustrious / anime-redmond / anime-lineart / anime-ghibli
- 客户端：`D:\de\tools\img.py`（本地零积分，不调用云端）

## 约定

以后所有生成的图片一律放进本图库对应目录，并同步推送到 GitHub。过程废片和临时截图不入库。
