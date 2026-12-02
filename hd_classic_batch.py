# -*- coding: utf-8 -*-
"""常用原版角色头像高清重绘（原创化风格，不照搬 IP 形象）。

对 6 个承载/常用角色生成 768 头像，降采样替换 face.swf 对应 chid：
  ichigo  一护系槽位 (212/220/227/228)
  naruto  鸣人系槽位 (119/128/135/136)
  sasuke  佐助系槽位 (50/55/60/61)
  byakuya 白哉系槽位 (255/256/261/262)
  madara  斑系槽位   (143/144/145/146)
  kakashi 卡卡西系   (需从 face.xml 查 chid)

风格：保留配色识别度（橙/蓝/黑/白/红/银），但用原创化的赛璐璐设计，
避免直接复刻 IP 形象——本机自娱自乐，但美术上走「高清重制」而非照搬。

输出：bvn_oc_assets/raw_hd/<id>_head.png  (复用 hd_face_rebuild 的装配链路)
"""
import json, os, sys, time, urllib.request, base64

BASE = r"E:\xmanbian\games_local\bvn_oc_assets"
RAWHD = os.path.join(BASE, "raw_hd")
os.makedirs(RAWHD, exist_ok=True)
API = "http://127.0.0.1:8085/sdapi/v1/txt2img"
LORA = "lora:anime-illustrious:1.0"
NEG = ("blurry, low quality, watermark, text, signature, jpeg artifacts, deformed hands, "
       "extra limbs, ugly, distorted face, multiple characters, cropped, out of frame")

# id, 视觉特征（原创化描述，保留配色识别度）
CHARS = [
    ("ichigo",   "spiky orange hair, sharp brown eyes, black-and-white shinigami robe, large black blade, determined face"),
    ("naruto",   "spiky bright gold hair, blue eyes, orange-and-black ninja jacket, whisker marks, energetic grin"),
    ("sasuke",   "dark navy spiky hair, black eyes, dark blue fitted ninja outfit, calm cold expression"),
    ("byakuya",  "short black hair, brown eyes, flowing white silver shinigami robe, elegant noble posture"),
    ("madara",   "long crimson hair, red sharingan-like eyes, dark red armored robe, imposing warlord presence"),
    ("kakashi",  "silver-gray hair, dark eye mask, dark blue ninja vest, one visible sharp eye, relaxed stance"),
]


def generate(cid, feat, seed):
    out = os.path.join(RAWHD, cid + "_head.png")
    if os.path.exists(out) and os.path.getsize(out) > 10000:
        print("[SKIP] %s" % cid, flush=True)
        return True
    prompt = (LORA + " anime fighting game character portrait, original redesign, " + feat +
              ", cel shading, clean lineart, head and shoulders, simple dark background, "
              "character select portrait, ultra high detail, sharp focus")
    body = json.dumps({"prompt": prompt, "negative_prompt": NEG, "steps": 8,
                       "cfg_scale": 1.0, "width": 768, "height": 768,
                       "sampler_name": "Euler", "seed": seed, "save_images": False}).encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    t0 = time.time()
    print("[RUN] %s (768) ..." % cid, flush=True)
    try:
        with opener.open(req, timeout=600) as r:
            data = json.loads(r.read().decode())
        img = data["images"][0]
        if "," in img and img.startswith("data:"):
            img = img.split(",", 1)[1]
        open(out, "wb").write(base64.b64decode(img))
    except Exception as e:
        print("[ERROR] %s %s: %s" % (cid, type(e).__name__, e), flush=True)
        return False
    print("[OK] %s %.1fs" % (cid, time.time() - t0), flush=True)
    return True


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else None
    targets = [c for c in CHARS if (only is None or c[0] == only)]
    print("[CLASSIC-HD] %d chars" % len(targets), flush=True)
    for i, (cid, feat) in enumerate(targets):
        generate(cid, feat, 300 + i)
    print("[DONE]", flush=True)
