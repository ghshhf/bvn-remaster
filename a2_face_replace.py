#!/usr/bin/env python3
"""Replace face.swf bitmap(s) in a JPEXS SWFXML with AI-generated PNG portraits.

Supports both DefineBitsJPEG3 (JPEG + zlib alpha) and DefineBitsLossless2
(zlib raw ARGB / indexed). Byte order verified as ARGB for Lossless2 format 5.

Usage:
    py a2_face_replace.py <face.xml> <mapping.json> <out.xml>

mapping.json format:
    {
      "263": "E:/xmanbian/games_local/bvn_oc_assets/_w.png",
      "264": ".../_m.png",
      ...
    }
    Keys are characterID (string), values are absolute paths to PNG files.
"""
import io
import json
import re
import sys
import zlib
from PIL import Image


def get_attr(tag, name):
    m = re.search(r'\b' + name + r'="([^"]*)"', tag)
    return m.group(1) if m else None


def nearest_index(px, palette):
    a, r, g, b = px
    best_i, best_d = 0, 1 << 30
    for i, (pa, pr, pg, pb) in enumerate(palette):
        d = (a - pa) ** 2 + (r - pr) ** 2 + (g - pg) ** 2 + (b - pb) ** 2
        if d < best_d:
            best_d, best_i = d, i
    return best_i


def jpeg_dims(jpg_bytes):
    """Parse SOF0/SOF2 marker to get (width, height)."""
    i = 2
    while i < len(jpg_bytes) - 9:
        if jpg_bytes[i] != 0xFF:
            i += 1
            continue
        marker = jpg_bytes[i + 1]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3):
            h = int.from_bytes(jpg_bytes[i + 5:i + 7], 'big')
            w = int.from_bytes(jpg_bytes[i + 7:i + 9], 'big')
            return w, h
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seglen = int.from_bytes(jpg_bytes[i + 2:i + 4], 'big')
        i += 2 + seglen
    return None


def build_jpeg3(im, orig_jpg):
    """Return (imageData_hex, alphaData_hex) for DefineBitsJPEG3."""
    w, h = im.size
    orig_w, orig_h = jpeg_dims(orig_jpg) or (w, h)
    if (w, h) != (orig_w, orig_h):
        im = im.resize((orig_w, orig_h), Image.LANCZOS)
        w, h = orig_w, orig_h
    rgb = im.convert('RGB')
    buf = io.BytesIO()
    rgb.save(buf, format='JPEG', quality=92, subsampling=0)
    jpg = buf.getvalue()
    alpha = im.convert('RGBA').getchannel('A').tobytes()
    return jpg.hex(), zlib.compress(alpha, 9).hex()


def build_lossless2(im, fmt, orig_raw, cts):
    w, h = im.size
    px = im.load()
    if fmt == 5:
        out = bytearray(w * h * 4)
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                i = (y * w + x) * 4
                out[i], out[i + 1], out[i + 2], out[i + 3] = a, r, g, b  # ARGB
        return zlib.compress(bytes(out), 9).hex()
    if fmt == 3:
        ncolors = cts + 1
        table_bytes = orig_raw[:ncolors * 4]
        palette = []
        for i in range(ncolors):
            palette.append(tuple(table_bytes[i * 4:i * 4 + 4]))
        out = bytearray(table_bytes)
        for y in range(h):
            for x in range(w):
                out.append(nearest_index(px[x, y], palette))
        return zlib.compress(bytes(out), 9).hex()
    raise ValueError('unsupported bitmapFormat=%d' % fmt)


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        return 1
    xml_path, map_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    mapping = json.load(open(map_path, encoding='utf-8-sig'))
    s = open(xml_path, encoding='utf-8').read()

    done, failed = [], []
    for cid, png_path in mapping.items():
        pat = re.compile(
            r'<item type="DefineBits(?:JPEG3|Lossless2|)Tag"[^>]*characterID="%s"[^>]*>' % cid)
        m = pat.search(s)
        if not m:
            failed.append((cid, 'tag not found'))
            continue
        tag = m.group(0)
        typ = get_attr(tag, 'type')
        im = Image.open(png_path).convert('RGBA')

        if typ in ('DefineBitsTag', 'DefineBitsJPEG3Tag'):
            data_attr = 'jpegData' if typ == 'DefineBitsTag' else 'imageData'
            old_hex = get_attr(tag, data_attr)
            old_jpg = bytes.fromhex(old_hex)
            new_jpg, new_alpha = build_jpeg3(im, old_jpg)
            nt = re.sub(data_attr + r'="[0-9a-fA-F]*"', data_attr + '="' + new_jpg + '"', tag, count=1)
            if typ == 'DefineBitsJPEG3Tag':
                nt = re.sub(r'bitmapAlphaData="[0-9a-fA-F]*"', 'bitmapAlphaData="' + new_alpha + '"', nt, count=1)
            dims = jpeg_dims(bytes.fromhex(new_jpg)) or (0, 0)
            info = '%s %dx%d' % (typ, dims[0], dims[1])
        else:
            fmt = int(get_attr(tag, 'bitmapFormat'))
            w = int(get_attr(tag, 'bitmapWidth'))
            h = int(get_attr(tag, 'bitmapHeight'))
            cts = int(get_attr(tag, 'bitmapColorTableSize') or '0')
            old_hex = re.search(r'zlibBitmapData="([0-9a-fA-F]+)"', tag).group(1)
            orig_raw = zlib.decompress(bytes.fromhex(old_hex))
            if im.size != (w, h):
                im = im.resize((w, h), Image.LANCZOS)
            new_hex = build_lossless2(im, fmt, orig_raw, cts)
            nt = re.sub(r'zlibBitmapData="[0-9a-fA-F]+"', 'zlibBitmapData="' + new_hex + '"', tag, count=1)
            info = 'Lossless2 fmt=%d %dx%d' % (fmt, w, h)

        s = s[:m.start()] + nt + s[m.end():]
        done.append((cid, info))

    open(out_path, 'w', encoding='utf-8').write(s)
    for cid, info in done:
        print('OK chid=%s %s' % (cid, info))
    for cid, err in failed:
        print('FAIL chid=%s %s' % (cid, err))
    print('wrote', out_path)
    return 0 if not failed else 2


if __name__ == '__main__':
    sys.exit(main())
