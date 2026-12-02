#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""批量生成原创格斗角色头像（Z-Image-Turbo），按官方 BVN 规格裁切四件套。

每个角色生成 2 张原图：head(640x640) + full(768x640)，再裁出：
  <id>.png     50x48   选人小头像
  <id>_b.png  245x62   名字条/血条头像
  <id>_m.png  102x64   中头像
  <id>_w.png  300x250  大立绘头像
"""
import os, subprocess, time, sys

CLI  = r"E:\xmanbian\_tools\sdcpp-engine-1117-0d71f96\sd-cli.exe"
ZIMG = r"F:\_models\image-gen\z-image"
DIT  = os.path.join(ZIMG, "z-image-turbo-Q4_K_M.gguf")
TE   = os.path.join(ZIMG, "Qwen3-4B-Instruct-2507-Q4_K_M.gguf")
VAE  = os.path.join(ZIMG, "ae.safetensors")
LORA_DIR = os.path.join(ZIMG, "loras")
BASE = r"E:\xmanbian\games_local\bvn_oc_assets"
RAW  = os.path.join(BASE, "raw")
os.makedirs(RAW, exist_ok=True)

NEG = ("blurry, low quality, watermark, text, signature, jpeg artifacts, deformed hands, "
       "extra limbs, ugly, distorted face, multiple characters, cropped, out of frame")

LORA = "anime-illustrious"

# 角色设定：每个角色独立配色/武器/特征，风格统一为日式赛璐璐格斗游戏
CHARACTERS = [
    {
        "id": "canglei", "name": "苍雷剑士",
        "feature": "silver-white long hair, ice blue eyes, deep navy blue armor with gold trim, thunder-patterned long sword, dark blue lightning aura",
        "expr": "determined expression",
    },
    {
        "id": "yanwu", "name": "焰武者",
        "feature": "short crimson hair, amber eyes, red-and-black samurai armor, burning katana, flame aura",
        "expr": "fierce aggressive expression",
    },
    {
        "id": "yueling", "name": "月灵",
        "feature": "long violet hair, glowing purple eyes, flowing white-and-silver robe, crescent moon staff, violet mist aura",
        "expr": "calm mysterious expression",
    },
    {
        "id": "anaying", "name": "暗影忍",
        "feature": "black spiky hair, cold green eyes, dark fitted ninja garb, twin curved daggers, shadow smoke aura",
        "expr": "stoic sharp expression",
    },
    {
        "id": "fengren", "name": "风刃",
        "feature": "light teal spiky hair, bright green eyes, light white-and-teal martial arts uniform, wind blade gauntlets, swirling wind aura",
        "expr": "confident smirk",
    },
]

SPECS = {
    "":    (50, 48),
    "_b":  (245, 62),
    "_m":  (102, 64),
    "_w":  (300, 250),
}


def gen(tag, prompt, w, h):
    """生成一张原图，返回绝对路径或 None。"""
    out = os.path.join(RAW, tag + ".png")
    full_prompt = prompt + ", <%s:0.7>" % LORA
    cmd = [CLI, "--diffusion-model", DIT, "--vae", VAE, "--llm", TE,
           "--lora-model-dir", LORA_DIR, "-p", full_prompt, "-n", NEG,
           "--steps", "8", "--cfg-scale", "1.0", "--sampling-method", "euler",
           "--params-backend", "diffusion=disk",
           "-W", str(w), "-H", str(h), "-s", "42", "-o", out, "--log-level", "warn"]
    if os.path.exists(out):
        print("[SKIP-EXIST] %s" % tag, flush=True)
        return out
    t0 = time.time()
    print("[RUN] %s (%dx%d)" % (tag, w, h), flush=True)
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    r = subprocess.run(cmd, cwd=os.path.dirname(CLI), creationflags=flags,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    ok = r.returncode == 0 and os.path.exists(out)
    print(("[OK] %s %.1fs" % (tag, time.time() - t0)) if ok
          else "[FAIL] %s rc=%s\n%s" % (tag, r.returncode, r.stdout.decode("utf-8", "replace")[-800:]), flush=True)
    return out if ok else None


def crop_char(ch):
    """把一个角色的 head/full 原图裁成四件套。"""
    from PIL import Image
    cid = ch["id"]
    outdir = os.path.join(BASE, ch["name"], "face")
    os.makedirs(outdir, exist_ok=True)
    head = os.path.join(RAW, cid + "_head.png")
    full = os.path.join(RAW, cid + "_full.png")
    for suffix, (w, h) in SPECS.items():
        src = full if suffix == "_w" else head
        if not os.path.exists(src):
            print("[SKIP] %s%s missing %s" % (cid, suffix, src), flush=True)
            continue
        im = Image.open(src).convert("RGBA")
        ratio = w / h
        iw, ih = im.size
        if iw / ih > ratio:
            nw = int(ih * ratio); left = (iw - nw) // 2
            im = im.crop((left, 0, left + nw, ih))
        else:
            nh = int(iw / ratio); top = (ih - nh) // 2
            im = im.crop((0, top, iw, top + nh))
        im = im.resize((w, h), Image.LANCZOS)
        dest = os.path.join(outdir, cid + suffix + ".png")
        im.save(dest)
        print("[SAVE] %s %dx%d" % (os.path.basename(dest), w, h), flush=True)


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    targets = [c for c in CHARACTERS if (only is None or c["id"] == only)]
    print("[BATCH] %d characters" % len(targets), flush=True)
    for ch in targets:
        cid, feat, expr = ch["id"], ch["feature"], ch["expr"]
        head_prompt = ("anime fighting game character portrait, original character, " + feat + ", " + expr +
                       ", cel shading, clean lineart, head and shoulders, simple dark background, "
                       "character select portrait, high detail")
        full_prompt = ("anime fighting game character illustration, original character, " + feat + ", " + expr +
                       ", dynamic battle stance, cel shading, clean lineart, vivid colors, "
                       "simple dark background, upper body portrait, game character key visual, high detail")
        gen(cid + "_head", head_prompt, 640, 640)
        gen(cid + "_full", full_prompt, 768, 640)
        crop_char(ch)
        print("[CHAR-DONE] %s %s" % (cid, ch["name"]), flush=True)
    print("[ALL-DONE]", flush=True)


if __name__ == "__main__":
    main()
