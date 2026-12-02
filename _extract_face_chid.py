# -*- coding: utf-8 -*-
"""从当前 face.swf 提取指定 characterID 的位图, 存 PNG 供肉眼验证."""
import sys, os, re, zlib, subprocess, io
from pathlib import Path
from PIL import Image

G = Path(r"E:\xmanbian\games_local")
FACE = G / "bvn_patched_game" / "assets" / "face.swf"
JAR = G / "tools" / "ffdec" / "ffdec-cli.jar"
WORK = G / "face_hd_work"
XML = WORK / "current_face_verify.xml"
OUT = WORK / "verify_chids"
OUT.mkdir(exist_ok=True)

CHIDS = sys.argv[1:] or ["212", "119", "50", "255", "143", "183"]


def get_attr(tag, name):
    m = re.search(r'\b' + name + r'="([^"]*)"', tag)
    return m.group(1) if m else None


def main():
    if not XML.exists():
        print("[EXPORT] face.swf -> xml ...", flush=True)
        r = subprocess.run(["java", "-jar", str(JAR), "-swf2xml", str(FACE), str(XML)],
                           capture_output=True, text=True, timeout=300)
        print("  rc=%d" % r.returncode, flush=True)
    s = XML.read_text(encoding="utf-8")
    for cid in CHIDS:
        m = re.search(r'<item type="DefineBits(?:JPEG3|Lossless2|)Tag"[^>]*characterID="%s"[^>]*>' % cid, s)
        if not m:
            print("[MISS] chid=%s" % cid, flush=True)
            continue
        tag = m.group(0)
        typ = get_attr(tag, "type")
        out = OUT / ("chid_%s.png" % cid)
        if typ in ("DefineBitsTag", "DefineBitsJPEG3Tag"):
            attr = "jpegData" if typ == "DefineBitsTag" else "imageData"
            jpg = bytes.fromhex(get_attr(tag, attr))
            im = Image.open(io.BytesIO(jpg)).convert("RGBA")
        else:
            fmt = int(get_attr(tag, "bitmapFormat"))
            w = int(get_attr(tag, "bitmapWidth"))
            h = int(get_attr(tag, "bitmapHeight"))
            raw = zlib.decompress(bytes.fromhex(re.search(r'zlibBitmapData="([0-9a-fA-F]+)"', tag).group(1)))
            if fmt == 5:
                buf = bytearray(w * h * 4)
                for i in range(w * h):
                    a, r_, g, b = raw[i*4:i*4+4]
                    buf[i*4:i*4+4] = (r_, g, b, a)
                im = Image.frombytes("RGBA", (w, h), bytes(buf))
            else:
                print("[SKIP] chid=%s fmt=%d indexed" % (cid, fmt), flush=True)
                continue
        im.save(out)
        print("[OK] chid=%s %s %s -> %s" % (cid, typ, im.size, out.name), flush=True)


if __name__ == "__main__":
    main()
