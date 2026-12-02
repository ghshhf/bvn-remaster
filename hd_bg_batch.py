# -*- coding: utf-8 -*-
"""本地生图批量重绘 16 个战斗场景的高清远景层。
服务: http://127.0.0.1:8085/sdapi/v1/txt2img (zimage + anime-illustrious)
用法:
    py hd_bg_batch.py GenSe       # 单张验证
    py hd_bg_batch.py all         # 全部(断点续跑, 已存在则跳过)
    py hd_bg_batch.py list
生成图 768x576(4:3), 替换时脚本会 resize 回原 SWF 位图尺寸(通常 800x600)。
关键: 只画远景(天空/建筑/山/树冠), 下半部用暗雾渐变, 不画地面平台/角色,
      这样前景平台层叠上去自然, 不破坏角色站立判定。
"""
import json, os, sys, time, urllib.request, base64

OUT = r"E:\xmanbian\games_local\bvn_oc_assets\raw_hd\bg_hd"
API = "http://127.0.0.1:8085/sdapi/v1/txt2img"
LORA = "lora:anime-illustrious:1.0"
NEG = ("blurry, low quality, watermark, text, signature, jpeg artifacts, deformed, "
       "people, person, character, fighting, ground platform, floor tiles, ui, hud, "
       "oversaturated, noisy, jpeg block, cartoon outline, flat colors")

# 每个场景: 远景为主体, 下半部暗雾, 不画平台
SCENES = {
    "GenSe": "bright daytime modern Japanese city skyline, clear blue sky with soft white clouds, "
             "distant skyscrapers and television tower, warm sunlight, cel-shaded anime background art, "
             "detailed architecture, lower third fading into soft blue-gray mist, no foreground platform",
    "Rukongai": "rundown old Japanese town alley, wooden houses with weathered roofs, dusty warm afternoon light, "
                "distant hills, power lines, cel-shaded anime background art, lower third fading into dust haze, "
                "no foreground platform",
    "Seireitei": "grand ancient Japanese castle city, white plaster walls and tiled roofs, distant tall towers, "
                 "clear sky with drifting clouds, ceremonial atmosphere, cel-shaded anime background art, "
                 "lower third fading into soft shadow, no foreground platform",
    "Sokyoku": "huge ancient execution hill with stone pillars and chains, dramatic red dusk sky, "
               "distant city silhouette, swirling clouds, cel-shaded anime background art, "
               "lower third fading into dark mist, no foreground platform",
    "DanGai": "surreal white void dimension, endless white corridor with strange curved walls, "
              "floating geometric rings and glowing particles, pale cyan light, dreamlike, "
              "cel-shaded anime background art, lower third fading into white mist, no foreground platform",
    "ZangetsuHaka": "graveyard of countless sealed swords, rows of stone markers and blades stuck in ground, "
                    "overcast gray sky, drifting mist, solemn mood, cel-shaded anime background art, "
                    "lower third fading into gray fog, no foreground platform",
    "GoteiJusantai": "row of elegant samurai division barracks, wooden verandas and banners, "
                     "clear morning sky, distant cherry trees, cel-shaded anime background art, "
                     "lower third fading into soft shadow, no foreground platform",
    "UchinaruSekai": "inner spiritual world, surreal dark cave with glowing blue crystals and floating rock islands, "
                     "mysterious purple light, swirling energy, cel-shaded anime background art, "
                     "lower third fading into dark mist, no foreground platform",
    "KonohaMura": "peaceful ninja village, wooden houses with curved roofs, distant mountainous forest, "
                  "warm clear sky, hokage monument silhouette, cel-shaded anime background art, "
                  "lower third fading into soft green haze, no foreground platform",
    "HotSpring": "outdoor Japanese hot spring surrounded by rocks and bamboo, steam rising, "
                 "evening sky with warm colors, distant mountains, cel-shaded anime background art, "
                 "lower third fading into white steam, no foreground platform",
    "ShumatsuNoTani": "valley with two giant stone warrior statues and a roaring waterfall, "
                      "mist and rainbow, dramatic sky, cel-shaded anime background art, "
                      "lower third fading into waterfall mist, no foreground platform",
    "Roof": "rooftop view of a Japanese city at sunset, water towers and antennas, "
            "orange-pink sky with long clouds, distant skyline, cel-shaded anime background art, "
            "lower third fading into warm haze, no foreground platform",
    "UchihaMura": "traditional Japanese village at dusk, tiled roofs and narrow streets, "
                  "distant hills with red autumn leaves, moody purple sky, cel-shaded anime background art, "
                  "lower third fading into dark mist, no foreground platform",
    "Forest": "dense dark forest interior, tall ancient trees with green canopy, shafts of sunlight, "
              "moss and ferns, cel-shaded anime background art, "
              "lower third fading into green shadow, no foreground platform",
    "KirinoMura": "foggy mist village in the mountains, wooden houses barely visible through thick white fog, "
                  "cold blue-gray atmosphere, distant silhouettes, cel-shaded anime background art, "
                  "lower third fading into dense fog, no foreground platform",
    "DanGai2": "flowing white energy tunnel, twisting ribbon-like currents of light, "
               "endless perspective, pale gold and white, ethereal, cel-shaded anime background art, "
               "lower third fading into glow, no foreground platform",
}


def gen(sid: str, prompt: str, seed: int) -> bool:
    out = os.path.join(OUT, sid + ".png")
    if os.path.exists(out) and os.path.getsize(out) > 10000:
        print("[SKIP]", sid, flush=True)
        return True
    body = json.dumps({
        "prompt": LORA + " " + prompt,
        "negative_prompt": NEG,
        "steps": 8, "cfg_scale": 1.0,
        "width": 768, "height": 576,
        "sampler_name": "Euler", "seed": seed, "save_images": False,
    }).encode("utf-8")
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    t0 = time.time()
    print("[RUN] %s ..." % sid, flush=True)
    try:
        with opener.open(req, timeout=600) as r:
            data = json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print("[ERROR]", sid, type(e).__name__, e, flush=True)
        return False
    imgs = data.get("images") or []
    if not imgs:
        print("[FAIL]", sid, str(data)[:200], flush=True)
        return False
    raw = imgs[0].split(",", 1)[1] if imgs[0].startswith("data:") and "," in imgs[0] else imgs[0]
    with open(out, "wb") as f:
        f.write(base64.b64decode(raw))
    print("[OK] %s %.1fs size=%d" % (sid, time.time() - t0, os.path.getsize(out)), flush=True)
    return True


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "list"
    os.makedirs(OUT, exist_ok=True)
    if mode == "list":
        for k in SCENES:
            print(k)
        return
    if mode == "all":
        keys = list(SCENES.keys())
    else:
        keys = [k for k in mode.split(",") if k in SCENES]
    ok = 0
    for i, k in enumerate(keys):
        if gen(k, SCENES[k], 1000 + i):
            ok += 1
    print("[DONE] %d/%d" % (ok, len(keys)), flush=True)


if __name__ == "__main__":
    main()
