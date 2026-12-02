# -*- coding: utf-8 -*-
"""高清重制 step2：从 raw_hd 的 1024 源图装配游戏四件套 + 独立高清立绘集。

游戏位图尺寸是引擎写死的，所以：
  - 游戏内：1024 源图 -> LANCZOS + unsharp mask -> 50x48/245x62/102x64/300x250
    （每个尺寸档像素最优，这是引擎限制下的最高清晰度）
  - 独立图集：1024 原图直接产出，供查看/壁纸/后续逐帧重绘参考

输出：
  bvn_oc_assets/<中文名>/face/<id>*.png        游戏四件套（覆盖旧版）
  bvn_oc_assets/hd_gallery/<id>_head_hd.png     1024 高清头像
  bvn_oc_assets/hd_gallery/<id>_full_hd.png     1024 高清立绘
  bvn_oc_assets/hd_gallery/contact_sheet.png    5 角色总览
"""
import os, sys
from PIL import Image, ImageFilter, ImageOps, ImageDraw

BASE = r"E:\xmanbian\games_local\bvn_oc_assets"
RAWHD = os.path.join(BASE, "raw_hd")
GAL = os.path.join(BASE, "hd_gallery")
os.makedirs(GAL, exist_ok=True)

CHARS = [
    ("canglei", "苍雷剑士"),
    ("yanwu", "焰武者"),
    ("yueling", "月灵"),
    ("anaying", "暗影忍"),
    ("fengren", "风刃"),
]
SPECS = {"": (50, 48), "_b": (245, 62), "_m": (102, 64), "_w": (300, 250)}


def smart_crop(im, ratio):
    """居中按比例裁切，优先保留脸部（上 40%）。"""
    iw, ih = im.size
    if iw / ih > ratio:
        nw = int(ih * ratio)
        left = (iw - nw) // 2
        return im.crop((left, 0, left + nw, ih))
    else:
        nh = int(iw / ratio)
        # 头图/立绘都偏上半身，裁切时上移 15% 避免切掉头顶
        top = max(0, int((ih - nh) * 0.35))
        return im.crop((0, top, iw, top + nh))


def sharpen(im, radius=1.2, percent=110, threshold=3):
    return im.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=threshold))


def rebuild_char(cid, name):
    head = os.path.join(RAWHD, cid + "_head.png")
    full = os.path.join(RAWHD, cid + "_full.png")
    if not os.path.exists(head) or not os.path.exists(full):
        print("[SKIP] %s missing raw_hd" % cid, flush=True)
        return False

    # 独立高清集：直接复制 1024 原图
    for tag, src in (("head", head), ("full", full)):
        im = Image.open(src).convert("RGBA")
        im.save(os.path.join(GAL, "%s_%s_hd.png" % (cid, tag)))
    print("[GALLERY] %s head/full 1024 saved" % cid, flush=True)

    # 游戏四件套：LANCZOS + 轻锐化
    outdir = os.path.join(BASE, name, "face")
    os.makedirs(outdir, exist_ok=True)
    for suffix, (w, h) in SPECS.items():
        src = full if suffix == "_w" else head
        im = Image.open(src).convert("RGBA")
        im = smart_crop(im, w / h)
        im = im.resize((w, h), Image.LANCZOS)
        # 小尺寸头像锐化强一点，大立绘轻一点（避免锯齿）
        pct = 130 if w <= 102 else 85
        im = sharpen(im, radius=1.0 if w <= 102 else 1.4, percent=pct, threshold=2)
        dest = os.path.join(outdir, cid + suffix + ".png")
        im.save(dest)
        print("[FACE] %s%s %dx%d" % (cid, suffix, w, h), flush=True)
    return True


def contact_sheet():
    cards = []
    for cid, name in CHARS:
        p = os.path.join(GAL, "%s_full_hd.png" % cid)
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert("RGB").resize((384, 384), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 350, 384, 384), fill=(16, 18, 28))
        # PIL 默认字体不支持中文，用 id 保证标签可读
        d.text((10, 358), cid.upper(), fill=(240, 240, 250))
        cards.append(im)
    if not cards:
        return
    cols = 3
    rows = (len(cards) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 384, rows * 384), (12, 12, 18))
    for i, im in enumerate(cards):
        sheet.paste(im, ((i % cols) * 384, (i // cols) * 384))
    p = os.path.join(GAL, "contact_sheet.png")
    sheet.save(p)
    print("[SHEET] %s" % p, flush=True)


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    ok = 0
    for cid, name in CHARS:
        if only and cid != only:
            continue
        if rebuild_char(cid, name):
            ok += 1
    contact_sheet()
    print("[DONE] %d/%d chars rebuilt" % (ok, len(CHARS)), flush=True)


if __name__ == "__main__":
    main()
