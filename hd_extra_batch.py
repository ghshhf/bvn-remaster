# -*- coding: utf-8 -*-
"""补生成 Godot 版缺失的 3 个原创角色立绘 + 战斗场景背景图。
服务：http://127.0.0.1:8085/sdapi/v1/txt2img (zimage + anime-illustrious)
用法：py hd_extra_batch.py chars | py hd_extra_batch.py bg
"""
import json, os, sys, time, urllib.request, base64

RAWHD = r"E:\xmanbian\games_local\bvn_oc_assets\raw_hd"
API = "http://127.0.0.1:8085/sdapi/v1/txt2img"
NEG = ("blurry, low quality, watermark, text, signature, jpeg artifacts, deformed hands, "
       "extra limbs, ugly, distorted face, multiple characters, cropped, out of frame, "
       "lowres, bad anatomy, bad proportions, duplicate, morbid")
LORA = "lora:anime-illustrious:1.0"

CHARS = [
    ("raijin", "silver-white spiky short hair, glowing golden eyes, indigo-purple armored gi with gold trim, "
               "crackling golden lightning gauntlets on both fists, electric sparks around body, "
               "fierce fast-attack stance, cel shading, clean lineart, vivid colors, "
               "simple dark background, upper body portrait, game character key visual, ultra high detail, sharp focus, 8k"),
    ("bingning", "ice-pale blue long hair, deep sapphire eyes, flowing white-and-pale-blue frost robe with silver trim, "
                 "ornate crystalline ice fan in hand, swirling snowflakes and cold mist aura, "
                 "calm elegant expression, cel shading, clean lineart, vivid colors, "
                 "simple dark background, upper body portrait, game character key visual, ultra high detail, sharp focus, 8k"),
    ("lieyang", "golden spiky hair, burning amber eyes, orange-red martial arts gi with dark brown trim, "
                "blazing boxing gloves, solar flame aura radiating heat, muscular heavyweight build, "
                "fierce determined expression, cel shading, clean lineart, vivid colors, "
                "simple dark background, upper body portrait, game character key visual, ultra high detail, sharp focus, 8k"),
]
BG_PROMPT = ("anime fighting game stage background, night Japanese shrine courtyard overlooking a futuristic city skyline, "
             "huge glowing full moon, drifting clouds, distant mountain silhouettes, neon-lit skyscrapers with warm window lights, "
             "stone lanterns, traditional wooden dojo fighting platform in foreground, cinematic cel shading, "
             "ultra high detail, no characters, no people, no text")


def generate(tag: str, prompt: str, seed: int, w: int = 768, h: int = 768, neg: str = NEG) -> bool:
    out = os.path.join(RAWHD, tag + ".png")
    if os.path.exists(out) and os.path.getsize(out) > 10000:
        print("[SKIP]", tag, flush=True)
        return True
    body = json.dumps({
        "prompt": LORA + " " + prompt,
        "negative_prompt": neg,
        "steps": 8, "cfg_scale": 1.0,
        "width": w, "height": h,
        "sampler_name": "Euler", "seed": seed, "save_images": False,
    }).encode("utf-8")
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    t0 = time.time()
    print("[RUN] %s %dx%d ..." % (tag, w, h), flush=True)
    try:
        with opener.open(req, timeout=600) as r:
            data = json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print("[ERROR]", tag, type(e).__name__, e, flush=True)
        return False
    imgs = data.get("images") or []
    if not imgs:
        print("[FAIL]", tag, str(data)[:300], flush=True)
        return False
    raw = imgs[0].split(",", 1)[1] if imgs[0].startswith("data:") and "," in imgs[0] else imgs[0]
    with open(out, "wb") as f:
        f.write(base64.b64decode(raw))
    print("[OK] %s %.1fs size=%d" % (tag, time.time() - t0, os.path.getsize(out)), flush=True)
    return True


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "chars"
    os.makedirs(RAWHD, exist_ok=True)
    if mode == "chars":
        for i, (cid, prompt) in enumerate(CHARS):
            generate(cid + "_full", prompt, 300 + i)
    elif mode == "bg":
        generate("battle_bg", BG_PROMPT, 777, 768, 432)
    else:
        print("usage: chars|bg")
    print("[ALL-DONE]", flush=True)


if __name__ == "__main__":
    main()
