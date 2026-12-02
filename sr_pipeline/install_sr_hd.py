#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 Real-ESRGAN 超分后的原版背景写回地图 SWF —— 真高清模式。

与 install_hd_bg.py 的区别：
  旧脚本把超分图 resize 回原 tag 尺寸（600x400 / 800x600），相当于白做超分；
  本脚本把 tag 尺寸改成超分图实际尺寸（x4），同时把引用该位图的
  bitmapMatrix 的 scaleX/scaleY 除以放大倍数，显示尺寸保持不变，
  但渲染分辨率真正提升 4 倍。

支持：
  DefineBitsTag            JPEG   -> jpegData / jpegWidth / jpegHeight
  DefineBitsLosslessTag    RGB(A) -> zlibBitmapData / bitmapWidth / bitmapHeight
  DefineBitsLossless2Tag   32bit  -> 同上
用法：
  py install_sr_hd.py GenSe
  py install_sr_hd.py all
"""
import os, re, sys, shutil, subprocess, zlib, io, json
from PIL import Image

GAME = r"E:\xmanbian\games_local\bvn_patched_game"
MAP = os.path.join(GAME, "assets", "map")
SR = r"E:\xmanbian\games_local\_sr_work\sr_bg2"
JAR = r"E:\xmanbian\games_local\tools\ffdec\ffdec-cli.jar"
WORK = r"E:\xmanbian\games_local\_sr_work\hd_work"
BACKUP = r"E:\xmanbian\games_local\_sr_work\hd_backup"


def attr(tag, name):
    m = re.search(r'\b' + name + r'="([^"]*)"', tag)
    return m.group(1) if m else None


def set_attr(tag, name, val):
    if re.search(r'\b' + name + r'="[^"]*"', tag):
        return re.sub(r'(\b' + name + r'=")[^"]*(")', r'\g<1>' + str(val) + r'\g<2>', tag, count=1)
    # 不存在则在 type 后插入
    return re.sub(r'(<item type="[^"]+")', r'\1 ' + name + '="' + str(val) + '"', tag, count=1)


def enc_lossless(im, fmt, w, h):
    """返回 zlibBitmapData 的 hex。fmt=5 -> 4字节/px；注意 ffdec 存的是 ARGB 顺序。"""
    if fmt == 5:
        im2 = im.convert("RGB").resize((w, h), Image.LANCZOS)
        # 用 bytes 直拼，比逐像素快
        r, g, b = im2.split()
        a = Image.new("L", (w, h), 255)
        out = Image.merge("RGBA", (a, r, g, b)).tobytes()  # A,R,G,B
        return zlib.compress(out, 6).hex()
    raise ValueError("unsupported fmt %s" % fmt)


def enc_jpeg(im, w, h, quality=92):
    buf = io.BytesIO()
    im.convert("RGB").resize((w, h), Image.LANCZOS).save(buf, "JPEG", quality=quality, subsampling=0)
    return buf.getvalue().hex()


def scale_matrixes(s, chid, rx, ry):
    """把所有 bitmapId=chid 的 bitmapMatrix 的 scale 除以 rx/ry；
    以及 PlaceObject2Tag characterId=chid 的 matrix 同样处理。返回处理条数。"""
    n = 0
    # A. FILLSTYLE 里的 bitmapMatrix（紧跟 bitmapId="chid" 之后）
    def fix_fill(m):
        nonlocal n
        block = m.group(0)
        if 'hasScale="false"' in block or 'scaleX=' not in block:
            # 显式写入 scale（1 -> 1/rx）
            block = block.replace('hasScale="false"', 'hasScale="true"')
            block = block.replace('<bitmapMatrix type="MATRIX"',
                                  '<bitmapMatrix type="MATRIX" scaleX="%g" scaleY="%g"' % (20.0 / rx, 20.0 / ry), 1)
        else:
            def div(mm):
                sx = float(mm.group(1)); sy = float(mm.group(2))
                return 'scaleX="%g" scaleY="%g"' % (sx / rx, sy / ry)
            block = re.sub(r'scaleX="([-\d.eE+]+)" scaleY="([-\d.eE+]+)"', div, block, count=1)
        n += 1
        return block

    pat = re.compile(r'<item type="FILLSTYLE" bitmapId="%d".*?</item>' % chid, re.S)
    s = pat.sub(fix_fill, s)

    # B. PlaceObject2Tag 直接放位图
    def fix_place(m):
        nonlocal n
        block = m.group(0)
        mm = re.search(r'<matrix type="MATRIX".*?/>', block, re.S)
        if not mm:
            return block
        mx = mm.group(0)
        if 'hasScale="false"' in mx:
            new = mx.replace('hasScale="false"', 'hasScale="true"')
            new = new.replace('<matrix type="MATRIX"',
                              '<matrix type="MATRIX" scaleX="%g" scaleY="%g"' % (1.0 / rx, 1.0 / ry), 1)
        else:
            def div(mm2):
                return 'scaleX="%g" scaleY="%g"' % (float(mm2.group(1)) / rx, float(mm2.group(2)) / ry)
            new = re.sub(r'scaleX="([-\d.eE+]+)" scaleY="([-\d.eE+]+)"', div, mx, count=1)
        n += 1
        return block.replace(mx, new)

    pat2 = re.compile(r'<item type="PlaceObject2Tag"[^>]*characterId="%d"[^>]*>.*?</item>' % chid, re.S)
    s = pat2.sub(fix_place, s)
    return s, n


SCALE = 2   # 目标倍数：显示区 800x600，2 倍 = 1200x800 位图，1.5x 超采样且显存安全


def replace(xml_path, out_path, png_path, report=None):
    s = open(xml_path, encoding="utf-8").read()
    m = re.search(r'<item type="(DefineBitsTag|DefineBitsLosslessTag|DefineBitsLossless2Tag)"[^>]*characterID="1"[^>]*>',
                  s, re.S)
    if not m:
        return None
    tag = m.group(0)
    typ = attr(tag, "type")
    im = Image.open(png_path).convert("RGB")

    if typ == "DefineBitsTag":
        w0 = int(attr(tag, "jpegWidth") or 0)
        h0 = int(attr(tag, "jpegHeight") or 0)
        if not (w0 and h0):
            # 多数地图的 JPEG tag 不带尺寸属性，需从 JPEG 头解析
            mj = re.search(r'jpegData="([0-9a-fA-F]+)"', tag)
            if not mj:
                return None
            try:
                w0, h0 = Image.open(io.BytesIO(bytes.fromhex(mj.group(1)))).size
            except Exception:
                return None
    else:
        w0 = int(attr(tag, "bitmapWidth") or 0)
        h0 = int(attr(tag, "bitmapHeight") or 0)
    if not (w0 and h0):
        return None

    nw, nh = w0 * SCALE, h0 * SCALE    # 目标位图尺寸（超分图会 resize 到此）
    rx, ry = float(SCALE), float(SCALE)

    if typ == "DefineBitsTag":
        hexdata = enc_jpeg(im, nw, nh)
        nt = re.sub(r'jpegData="[0-9a-fA-F]*"', lambda _: 'jpegData="' + hexdata + '"', tag, count=1)
        # 不写入 jpegWidth/Height：尺寸由 JPEG 头自带，避免 ffdec 属性冲突
    else:
        fmt = int(attr(tag, "bitmapFormat") or "5")
        hexdata = enc_lossless(im, fmt, nw, nh)
        nt = re.sub(r'zlibBitmapData="[0-9a-fA-F]+"', lambda _: 'zlibBitmapData="' + hexdata + '"', tag, count=1)
        nt = set_attr(nt, "bitmapWidth", nw)
        nt = set_attr(nt, "bitmapHeight", nh)

    s2 = s[:m.start()] + nt + s[m.end():]
    s2, nmat = scale_matrixes(s2, 1, rx, ry)
    open(out_path, "w", encoding="utf-8").write(s2)
    if report is not None:
        report.update(dict(tag=typ, old="%dx%d" % (w0, h0), new="%dx%d" % (nw, nh),
                           ratio=round(rx, 3), matrix_patched=nmat))
    return typ


def install_one(sid, dry=False):
    png = os.path.join(SR, sid + ".png")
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
    newxml = os.path.join(WORK, sid + ".hd.xml")
    newswf = os.path.join(WORK, sid + ".hd.swf")
    r = subprocess.run(["java", "-jar", JAR, "-swf2xml", swf, xml], capture_output=True, text=True, timeout=300)
    if not os.path.exists(xml):
        print("[FAIL-XML]", sid, r.stdout[-200:], flush=True); return False
    rep = {}
    try:
        typ = replace(xml, newxml, png, rep)
    except Exception as e:
        print("[FAIL-REPLACE]", sid, type(e).__name__, e, flush=True); return False
    if not typ:
        print("[FAIL-NOBG]", sid, flush=True); return False
    print("[PLAN]", sid, json.dumps(rep, ensure_ascii=False), flush=True)
    if dry:
        return True
    r = subprocess.run(["java", "-jar", JAR, "-xml2swf", newxml, newswf], capture_output=True, text=True, timeout=300)
    if not os.path.exists(newswf):
        print("[FAIL-SWF]", sid, r.stdout[-300:], flush=True); return False
    shutil.copy2(newswf, swf)
    # 选人缩略图（450x240）
    try:
        Image.open(png).convert("RGB").resize((450, 240), Image.LANCZOS).save(os.path.join(MAP, sid + ".png"))
    except Exception:
        pass
    print("[OK]", sid, typ, "%dKB" % (os.path.getsize(swf) // 1024), flush=True)
    return True


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    dry = "--dry" in sys.argv
    for i, a in enumerate(sys.argv):
        if a == "--scale" and i + 1 < len(sys.argv):
            SCALE = int(sys.argv[i + 1])
    if mode == "all":
        keys = sorted(os.path.splitext(f)[0] for f in os.listdir(SR) if f.endswith(".png"))
    else:
        keys = mode.split(",")
    ok = 0
    for k in keys:
        if install_one(k, dry): ok += 1
    print("[DONE] %d/%d" % (ok, len(keys)), flush=True)
