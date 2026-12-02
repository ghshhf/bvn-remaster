#!/usr/bin/env python3
"""Replace a bitmap inside a JPEXS SWFXML with a PNG image.

Usage:
    py a2_png_replace.py <swfxml> <characterID> <png> [outxml]

Workflow this supports:
    1. ffdec-cli.exe -swf2xml <in.swf> <in.swf.xml>
    2. py a2_png_replace.py <in.swf.xml> <characterID> <ai_image.png> <out.swf.xml>
    3. ffdec-cli.exe -xml2swf <out.swf.xml> <out.swf>

Requires Pillow (PIL). Byte order verified as ARGB for DefineBitsLossless2.
"""
import re
import sys
import zlib
from PIL import Image

TAG_RE = re.compile(
    r'<item type="DefineBitsLossless2Tag"[^>]*characterID="%d"[^>]*>' )


def get_attr(tag, name):
    m = re.search(r'\b' + name + r'="([^"]*)"', tag)
    return m.group(1) if m else None


def set_attr(tag, name, value):
    return re.sub(r'(\b' + name + r'=")[^"]*(")', r'\g<1>' + str(value) + r'\g<2>', tag, count=1)


def nearest_index(px, palette):
    a, r, g, b = px
    best_i, best_d = 0, 1 << 30
    for i, (pa, pr, pg, pb) in enumerate(palette):
        d = (a - pa) ** 2 + (r - pr) ** 2 + (g - pg) ** 2 + (b - pb) ** 2
        if d < best_d:
            best_d, best_i = d, i
    return best_i


def build_raw(im, fmt, orig_raw, color_table_size):
    w, h = im.size
    px = im.load()
    if fmt == 5:
        # 32-bit ARGB: 4 bytes per pixel in A,R,G,B order
        out = bytearray(w * h * 4)
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                i = (y * w + x) * 4
                out[i], out[i + 1], out[i + 2], out[i + 3] = a, r, g, b
        return bytes(out), None

    if fmt == 3:
        # 8-bit indexed: ARGB color table followed by one index byte per pixel
        ncolors = color_table_size + 1
        table_bytes = orig_raw[:ncolors * 4]
        palette = []
        for i in range(ncolors):
            a, r, g, b = table_bytes[i * 4:i * 4 + 4]
            palette.append((a, r, g, b))
        out = bytearray(table_bytes)
        for y in range(h):
            for x in range(w):
                out.append(nearest_index(px[x, y], palette))
        return bytes(out), None

    raise ValueError('unsupported bitmapFormat=%d (only 3 and 5)' % fmt)


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        return 1
    xml_path, char_id, png_path = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    out_path = sys.argv[4] if len(sys.argv) > 4 else xml_path.replace('.xml', '.replaced.xml')

    s = open(xml_path, encoding='utf-8').read()
    m = re.compile(r'<item type="DefineBitsLossless2Tag"[^>]*characterID="%d"[^>]*>' % char_id).search(s)
    if not m:
        print('ERROR: DefineBitsLossless2Tag with characterID=%d not found' % char_id)
        return 1
    tag = m.group(0)

    fmt = int(get_attr(tag, 'bitmapFormat'))
    w = int(get_attr(tag, 'bitmapWidth'))
    h = int(get_attr(tag, 'bitmapHeight'))
    cts = int(get_attr(tag, 'bitmapColorTableSize') or '0')
    old_hex = re.search(r'zlibBitmapData="([0-9a-fA-F]+)"', tag).group(1)
    orig_raw = zlib.decompress(bytes.fromhex(old_hex))

    im = Image.open(png_path).convert('RGBA')
    if im.size != (w, h):
        print('resizing PNG %s -> (%d,%d)' % (str(im.size), w, h))
        im = im.resize((w, h), Image.LANCZOS)

    raw, _ = build_raw(im, fmt, orig_raw, cts)
    new_hex = zlib.compress(raw, 9).hex()

    new_tag = tag.replace('zlibBitmapData="' + old_hex + '"', 'zlibBitmapData="' + new_hex + '"')
    s2 = s[:m.start()] + new_tag + s[m.end():]
    open(out_path, 'w', encoding='utf-8').write(s2)

    print('updated characterID=%d format=%d size=%dx%d' % (char_id, fmt, w, h))
    print('zlib hex: %d -> %d chars' % (len(old_hex), len(new_hex)))
    print('wrote', out_path)
    return 0


if __name__ == '__main__':
    sys.exit(main())
