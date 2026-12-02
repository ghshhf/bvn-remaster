#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成原创角色头像素材（Z-Image-Turbo）并按官方 BVN 规格裁切四件套。"""
import os, subprocess, time, sys

CLI  = r"E:\xmanbian\_tools\sdcpp-engine-1117-0d71f96\sd-cli.exe"
ZIMG = r"F:\_models\image-gen\z-image"
DIT  = os.path.join(ZIMG, "z-image-turbo-Q4_K_M.gguf")
TE   = os.path.join(ZIMG, "Qwen3-4B-Instruct-2507-Q4_K_M.gguf")
VAE  = os.path.join(ZIMG, "ae.safetensors")
LORA_DIR = os.path.join(ZIMG, "loras")
RAW = r"E:\xmanbian\games_local\bvn_oc_assets\raw"
OUT = r"E:\xmanbian\games_local\bvn_oc_assets\cang lei jian shi\face"
os.makedirs(RAW, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

NEG = "blurry, low quality, watermark, text, jpeg artifacts, deformed hands, extra limbs, ugly, distorted face, multiple characters"

# 立绘（用于 face_w 大图）：半身战斗姿态
FULL = ("anime fighting game character illustration, original character, silver-white long hair, "
        "ice blue eyes, deep navy blue armor with gold trim, holding a thunder-patterned long sword, "
        "dynamic battle stance, cel shading, clean lineart, vivid colors, dark blue lightning aura, "
        "simple dark background, upper body portrait, game character key visual, high detail")

# 头像特写（用于 face / face_b / face_m）
HEAD = ("anime fighting game portrait, original character, silver-white hair, ice blue eyes, "
        "deep navy armor, determined expression, cel shading, clean lineart, head and shoulders, "
        "simple dark background, character select portrait, high detail")

SPECS = {
    "canglei.png"     : (50, 48),
    "canglei_b.png"   : (245, 62),
    "canglei_m.png"   : (102, 64),
    "canglei_w.png"   : (300, 250),
}

def gen(name, prompt, lora, w, h):
    out = os.path.join(RAW, name + ".png")
    full_prompt = prompt + ", <lora:%s:0.7>" % lora
    cmd = [CLI, "--diffusion-model", DIT, "--vae", VAE, "--llm", TE,
           "--lora-model-dir", LORA_DIR, "-p", full_prompt, "-n", NEG,
           "--steps", "8", "--cfg-scale", "1.0", "--sampling-method", "euler",
           "-W", str(w), "-H", str(h), "-s", "42", "-o", out, "--log-level", "warn"]
    t0 = time.time()
    print("[RUN] %s" % name, flush=True)
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    r = subprocess.run(cmd, cwd=os.path.dirname(CLI), creationflags=flags,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    ok = r.returncode == 0 and os.path.exists(out)
    print(("[OK] %s %.1fs" % (name, time.time()-t0)) if ok
          else "[FAIL] %s rc=%s\n%s" % (name, r.returncode, r.stdout.decode("utf-8","replace")[-800:]), flush=True)
    return out if ok else None

def crop():
    from PIL import Image, ImageOps
    full = os.path.join(RAW, "full.png")
    head = os.path.join(RAW, "head.png")
    for fname, (w, h) in SPECS.items():
        src = head if fname in ("canglei.png", "canglei_b.png", "canglei_m.png") else full
        if not os.path.exists(src):
            print("[SKIP] %s (missing %s)" % (fname, src), flush=True)
            continue
        im = Image.open(src).convert("RGBA")
        # 居中裁切到目标宽高比再缩放
        ratio = w / h
        iw, ih = im.size
        if iw / ih > ratio:
            nw = int(ih * ratio); left = (iw - nw)//2
            im = im.crop((left, 0, left+nw, ih))
        else:
            nh = int(iw / ratio); top = (ih - nh)//2
            im = im.crop((0, top, iw, top+nh))
        im = im.resize((w, h), Image.LANCZOS)
        im.save(os.path.join(OUT, fname))
        print("[SAVE] %s %dx%d" % (fname, w, h), flush=True)

if __name__ == "__main__":
    gen("full", FULL, "anime-illustrious", 768, 640)
    gen("head", HEAD, "anime-illustrious", 640, 640)
    crop()
    print("[DONE]", flush=True)
