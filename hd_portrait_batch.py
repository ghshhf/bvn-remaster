# -*- coding: utf-8 -*-
"""高清重制 step1：用本地生图 API 批量生成 5 原创角色的 1024 源图。

服务：http://127.0.0.1:8085  (zimage, 1024x1024, steps8)
每个角色 2 张：_head(面部特写) + _full(半身立绘)
输出：bvn_oc_assets/raw_hd/<id>_head.png / <id>_full.png
已存在的自动跳过（可断点续跑）。
"""
import json, os, sys, time, urllib.request, base64

BASE = r"E:\xmanbian\games_local\bvn_oc_assets"
RAWHD = os.path.join(BASE, "raw_hd")
os.makedirs(RAWHD, exist_ok=True)
API = "http://127.0.0.1:8085/sdapi/v1/txt2img"

NEG = ("blurry, low quality, watermark, text, signature, jpeg artifacts, deformed hands, "
       "extra limbs, ugly, distorted face, multiple characters, cropped, out of frame, "
       "lowres, bad anatomy, bad proportions, duplicate, morbid")

LORA = "lora:anime-illustrious:1.0"

CHARS = [
    ("canglei", "silver-white long hair, ice blue eyes, deep navy blue armor with gold trim, thunder-patterned long sword, dark blue lightning aura", "determined expression"),
    ("yanwu", "short crimson hair, amber eyes, red-and-black samurai armor, burning katana, flame aura", "fierce aggressive expression"),
    ("yueling", "long violet hair, glowing purple eyes, flowing white-and-silver robe, crescent moon staff, violet mist aura", "calm mysterious expression"),
    ("anaying", "black spiky hair, cold green eyes, dark fitted ninja garb, twin curved daggers, shadow smoke aura", "stoic sharp expression"),
    ("fengren", "light teal spiky hair, bright green eyes, light white-and-teal martial arts uniform, wind blade gauntlets, swirling wind aura", "confident smirk"),
]


def generate(tag, prompt, seed=42):
    out = os.path.join(RAWHD, tag + ".png")
    if os.path.exists(out) and os.path.getsize(out) > 10000:
        print("[SKIP] %s" % tag, flush=True)
        return out
    body = json.dumps({
        "prompt": LORA + " " + prompt,
        "negative_prompt": NEG,
        "steps": 8,
        "cfg_scale": 1.0,
        # 1024 在本机 6GB 卡 + 服务占 4GB RAM 时会 OOM
        # (RAM graph capacity exceeded)，README 实测 768x768 稳定 147s
        "width": 768,
        "height": 768,
        "sampler_name": "Euler",
        "seed": seed,
        "save_images": False,
    }).encode("utf-8")
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # 绕过系统代理，直连 127.0.0.1
    t0 = time.time()
    print("[RUN] %s (768x768) ..." % tag, flush=True)
    try:
        with opener.open(req, timeout=600) as r:
            data = json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print("[ERROR] %s %s: %s" % (tag, type(e).__name__, e), flush=True)
        return None
    imgs = data.get("images") or []
    if not imgs:
        print("[FAIL] %s no image in response: %s" % (tag, str(data)[:400]), flush=True)
        return None
    raw = imgs[0]
    if "," in raw and raw.startswith("data:"):
        raw = raw.split(",", 1)[1]
    with open(out, "wb") as f:
        f.write(base64.b64decode(raw))
    print("[OK] %s %.1fs size=%d" % (tag, time.time() - t0, os.path.getsize(out)), flush=True)
    return out


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    targets = [c for c in CHARS if (only is None or c[0] == only)]
    print("[HD-BATCH] %d chars x2 = %d images" % (len(targets), len(targets) * 2), flush=True)
    for i, (cid, feat, expr) in enumerate(targets):
        head_prompt = ("anime fighting game character portrait, original character, " + feat + ", " + expr +
                       ", cel shading, clean lineart, head and shoulders, simple dark background, "
                       "character select portrait, ultra high detail, sharp focus, 8k")
        full_prompt = ("anime fighting game character illustration, original character, " + feat + ", " + expr +
                       ", dynamic battle stance, cel shading, clean lineart, vivid colors, "
                       "simple dark background, upper body portrait, game character key visual, "
                       "ultra high detail, sharp focus, 8k")
        generate(cid + "_head", head_prompt, seed=42 + i)
        generate(cid + "_full", full_prompt, seed=100 + i)
        print("[CHAR-DONE] %s" % cid, flush=True)
    print("[ALL-DONE]", flush=True)


if __name__ == "__main__":
    main()
