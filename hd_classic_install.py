# -*- coding: utf-8 -*-
"""常用原版角色 768 高清头像 -> face.swf 对应 chid 替换。

槽位映射（来自 find_face_chid.py）：
  ichigo   w=212 m=220 b=227 base=228
  naruto   w=119 m=128 b=135 base=136
  sasuke   w=50  m=55  b=60  base=61
  byakuya  w=255 m=256 b=261 base=262
  madara   w=143 m=144 b=145 base=146
  kakashi  w=183 m=184 b=189 base=190

源图：bvn_oc_assets/raw_hd/<id>_head.png (768)
装配：按四件套尺寸裁切+锐化 -> 写 mapping.json -> a2_face_replace.py
"""
import os, sys, json, subprocess
from pathlib import Path
from PIL import Image, ImageFilter

G = Path(r"E:\xmanbian\games_local")
BASE = G / "bvn_oc_assets"
RAWHD = BASE / "raw_hd"
WORK = G / "face_hd_work"
WORK.mkdir(exist_ok=True)
FFDEC = G / "tools" / "ffdec" / "ffdec-cli.exe"

# id -> (w_chid, m_chid, b_chid, base_chid)
SLOTS = {
    "ichigo":  (212, 220, 227, 228),
    "naruto":  (119, 128, 135, 136),
    "sasuke":  (50, 55, 60, 61),
    "byakuya": (255, 256, 261, 262),
    "madara":  (143, 144, 145, 146),
    "kakashi": (183, 184, 189, 190),
}
# 顺序与 SLOTS 值对应：w(300x250), m(102x64), b(245x62), base(50x48)
SPECS = [(300, 250), (102, 64), (245, 62), (50, 48)]


def crop_sharp(im, w, h):
    iw, ih = im.size
    ratio = w / h
    if iw / ih > ratio:
        nw = int(ih * ratio); left = (iw - nw) // 2
        im = im.crop((left, 0, left + nw, ih))
    else:
        nh = int(iw / ratio); top = int((ih - nh) * 0.35)
        im = im.crop((0, top, iw, top + nh))
    im = im.resize((w, h), Image.LANCZOS)
    pct = 130 if w <= 102 else 85
    return im.filter(ImageFilter.UnsharpMask(radius=1.0 if w <= 102 else 1.4, percent=pct, threshold=2))


def run(cmd, timeout=180):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    out = (r.stdout + r.stderr).strip()
    if out:
        print(out[-400:], flush=True)
    return r.returncode == 0


def main():
    only = sys.argv[1:] or list(SLOTS)
    mapping = {}
    made = []
    for cid in only:
        if cid not in SLOTS:
            continue
        src = RAWHD / (cid + "_head.png")
        if not src.exists():
            print("[SKIP] %s no source" % cid, flush=True)
            continue
        im = Image.open(src).convert("RGBA")
        for suffix, (chid, (w, h)) in enumerate(zip(SLOTS[cid], SPECS)):
            out = WORK / ("classic_%s_%d.png" % (cid, suffix))
            crop_sharp(im, w, h).save(out)
            mapping[str(chid)] = str(out)
        made.append(cid)
        print("[READY] %s chids=%s" % (cid, SLOTS[cid]), flush=True)
    if not made:
        print("[FAIL] no sources", flush=True)
        return 1

    map_path = WORK / "classic_map.json"
    map_path.write_text(json.dumps(mapping, ensure_ascii=False, indent=2), encoding="utf-8")

    face = G / "bvn_patched_game" / "assets" / "face.swf"
    xml = WORK / "face.xml"
    if not xml.exists():
        run([str(FFDEC), "-swf2xml", str(face), str(xml)])
    out_xml = WORK / "face_classic.xml"
    if not run([sys.executable, str(G / "a2_face_replace.py"), str(xml), str(map_path), str(out_xml)]):
        return 1
    out_swf = WORK / "face_classic.swf"
    if not run([str(FFDEC), "-xml2swf", str(out_xml), str(out_swf)]):
        return 1
    if not out_swf.exists() or out_swf.stat().st_size < 500000:
        print("[FAIL] output small", flush=True)
        return 1
    import shutil
    shutil.copy2(out_swf, face)
    print("[DONE] %d classic chars -> face.swf (%d bytes)" % (len(made), out_swf.stat().st_size), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
