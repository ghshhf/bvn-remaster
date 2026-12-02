# -*- coding: utf-8 -*-
"""把 AI 生成的高清远景图写回地图 SWF 的背景位图(chid=1)。
背景层编码有两种:
  - DefineBitsTag            (JPEG, 如 Forest, 800x600)
  - DefineBitsLosslessTag    (tagId20, 24bit RGB, 如 GenSe, 600x400)
统一在 XML 层替换位图数据, 再 xml2swf 回包。同时更新选人缩略图 PNG。
用法:
    py install_hd_bg.py GenSe
    py install_hd_bg.py all
"""
import json, os, re, subprocess, sys, shutil, zlib
from PIL import Image

GAME = r"E:\xmanbian\games_local\bvn_patched_game"
MAP = os.path.join(GAME, "assets", "map")
RAWHD = r"E:\xmanbian\games_local\bvn_oc_assets\raw_hd\bg_hd"
JAR = r"E:\xmanbian\games_local\tools\ffdec\ffdec-cli.jar"
WORK = r"E:\xmanbian\games_local\_hd_bg_work"
BACKUP = r"E:\xmanbian\games_local\_hd_bg_backup"


def get_attr(tag, name):
    m = re.search(r'\b' + name + r'="([^"]*)"', tag)
    return m.group(1) if m else None


def build_lossless_rgb(im, w, h):
    """DefineBitsLossless format=5: 24bit RGB, 每像素 B,G,R (XOR 解码后), 无 alpha。
    FFDEC 的 zlibBitmapData 存的是已 XOR 解码的 raw, 字节序 BGR。"""
    im = im.convert("RGB").resize((w, h), Image.LANCZOS)
    px = im.load()
    out = bytearray(w * h * 3)
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            i = (y * w + x) * 3
            out[i], out[i+1], out[i+2] = b, g, r   # BGR
    return zlib.compress(bytes(out), 9).hex()


def replace_bg(xml_path, out_path, png_path):
    s = open(xml_path, encoding="utf-8").read()
    # 找背景层 chid=1 的位图 tag (DefineBitsTag 或 DefineBitsLosslessTag)
    m = re.search(r'<item type="(DefineBitsTag|DefineBitsLosslessTag|DefineBitsLossless2Tag)"[^>]*characterID="1"[^>]*>', s)
    if not m:
        return None
    tag = m.group(0)
    typ = get_attr(tag, "type")
    im = Image.open(png_path).convert("RGBA")
    if typ == "DefineBitsTag":
        # JPEG: 复用 a2_face_replace 的 jpeg3 逻辑(这里直接用完整 JPEG)
        import io
        w0 = int(get_attr(tag, "jpegWidth") or 0) or im.width
        buf = io.BytesIO()
        im.convert("RGB").resize((800, 600), Image.LANCZOS).save(buf, "JPEG", quality=90, subsampling=0)
        hexdata = buf.getvalue().hex()
        nt = re.sub(r'jpegData="[0-9a-fA-F]*"', 'jpegData="' + hexdata + '"', tag, count=1)
    elif typ == "DefineBitsLossless2Tag":
        # 32bit ARGB (format=5), FFDEC zlibBitmapData 存 ARGB 字节序
        fmt = int(get_attr(tag, "bitmapFormat") or "5")
        w = int(get_attr(tag, "bitmapWidth"))
        h = int(get_attr(tag, "bitmapHeight"))
        if fmt != 5:
            return None
        im2 = im.convert("RGB").resize((w, h), Image.LANCZOS)
        px = im2.load()
        out = bytearray(w * h * 4)
        for y in range(h):
            for x in range(w):
                r, g, b = px[x, y]
                i = (y * w + x) * 4
                out[i], out[i+1], out[i+2], out[i+3] = 255, r, g, b  # A,R,G,B
        hexdata = zlib.compress(bytes(out), 9).hex()
        nt = re.sub(r'zlibBitmapData="[0-9a-fA-F]+"', 'zlibBitmapData="' + hexdata + '"', tag, count=1)
    else:
        fmt = int(get_attr(tag, "bitmapFormat") or "5")
        w = int(get_attr(tag, "bitmapWidth"))
        h = int(get_attr(tag, "bitmapHeight"))
        if fmt == 5:
            hexdata = build_lossless_rgb(im, w, h)
        elif fmt == 3:
            # 8bit 索引: 保留原调色板, 量化到最近色(背景图色彩多, 效果有限)
            old_hex = re.search(r'zlibBitmapData="([0-9a-fA-F]+)"', tag).group(1)
            raw = zlib.decompress(bytes.fromhex(old_hex))
            ncolors = int(get_attr(tag, "bitmapColorTableSize") or "255") + 1
            pal = [tuple(raw[i*4:i*4+4]) for i in range(ncolors)]
            im2 = im.convert("RGB").resize((w, h), Image.LANCZOS)
            px = im2.load()
            out = bytearray(raw[:ncolors*4])
            for yy in range(h):
                for xx in range(w):
                    rr, gg, bb = px[xx, yy]
                    best, bd = 0, 1<<30
                    for ci, (b_, g_, r_, a_) in enumerate(pal):
                        d = (rr-r_)**2 + (gg-g_)**2 + (bb-b_)**2
                        if d < bd: bd, best = d, ci
                    out.append(best)
            hexdata = zlib.compress(bytes(out), 9).hex()
        else:
            return None
        nt = re.sub(r'zlibBitmapData="[0-9a-fA-F]+"', 'zlibBitmapData="' + hexdata + '"', tag, count=1)
    s2 = s[:m.start()] + nt + s[m.end():]
    open(out_path, "w", encoding="utf-8").write(s2)
    return typ


def install_one(sid):
    png = os.path.join(RAWHD, sid + ".png")
    swf = os.path.join(MAP, sid + ".swf")
    if not os.path.exists(png):
        print("[SKIP-NOPNG]", sid, flush=True); return False
    if not os.path.exists(swf):
        print("[SKIP-NOSWF]", sid, flush=True); return False
    for d in (WORK, BACKUP):
        os.makedirs(d, exist_ok=True)
    bak = os.path.join(BACKUP, sid + ".swf")
    if not os.path.exists(bak):
        shutil.copy2(swf, bak)
    xml = os.path.join(WORK, sid + ".xml")
    newxml = os.path.join(WORK, sid + ".new.xml")
    newswf = os.path.join(WORK, sid + ".new.swf")
    r = subprocess.run(["java", "-jar", JAR, "-swf2xml", swf, xml],
                       capture_output=True, text=True, timeout=180)
    if not os.path.exists(xml):
        print("[FAIL-XML]", sid, r.stdout[-150:], r.stderr[-150:], flush=True); return False
    try:
        typ = replace_bg(xml, newxml, png)
    except Exception as e:
        print("[FAIL-REPLACE]", sid, type(e).__name__, e, flush=True); return False
    if not typ:
        print("[FAIL-NOBG]", sid, flush=True); return False
    r = subprocess.run(["java", "-jar", JAR, "-xml2swf", newxml, newswf],
                       capture_output=True, text=True, timeout=180)
    if not os.path.exists(newswf):
        print("[FAIL-SWF]", sid, r.stdout[-200:], r.stderr[-200:], flush=True); return False
    shutil.copy2(newswf, swf)
    try:
        Image.open(png).convert("RGB").resize((450,240), Image.LANCZOS).save(os.path.join(MAP, sid+".png"))
    except Exception:
        pass
    print("[OK]", sid, typ, "swf=%dKB" % (os.path.getsize(swf)//1024), flush=True)
    return True


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "all":
        keys = [os.path.splitext(f)[0] for f in os.listdir(RAWHD) if f.endswith(".png")]
    else:
        keys = mode.split(",")
    ok = 0
    for k in keys:
        if install_one(k): ok += 1
    print("[DONE] %d/%d" % (ok, len(keys)), flush=True)


if __name__ == "__main__":
    main()
