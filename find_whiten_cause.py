# -*- coding: utf-8 -*-
"""找出：原版正常（<50%白）但重着色后大片白化（>75%）的 cid，dump 其原始像素颜色分布"""
import re, zlib, sys
from collections import Counter

def load(path):
    s = open(path, encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'<item type="DefineBitsLossless2Tag"[^>]*characterID="(\d+)"[^>]*>', s):
        tag = m.group(0)
        cid = int(m.group(1))
        fmt = int(re.search(r'bitmapFormat="(\d+)"', tag).group(1)) if re.search(r'bitmapFormat="(\d+)"', tag) else 5
        hm = re.search(r'zlibBitmapData="([0-9a-fA-F]+)"', tag)
        if hm:
            out[cid] = (fmt, hm.group(1))
    return out

def white_ratio(fmt, hexdata):
    raw = zlib.decompress(bytes.fromhex(hexdata))
    if fmt != 5:
        return 0, Counter()
    vis = 0; white = 0; colors = Counter()
    for i in range(len(raw)//4):
        a, r, g, b = raw[i*4:i*4+4]
        if a >= 200:
            vis += 1
            colors[(r//32*32, g//32*32, b//32*32)] += 1
            if r > 235 and g > 235 and b > 235:
                white += 1
    return (white/vis if vis else 0), colors

a = load(sys.argv[1])  # orig
b = load(sys.argv[2])  # recolored
bad = []
for cid in sorted(set(a) & set(b)):
    fa, ha = a[cid]; fb, hb = b[cid]
    ra, ca = white_ratio(fa, ha)
    rb, cb = white_ratio(fb, hb)
    if ra < 0.5 and rb > 0.75:
        bad.append((cid, ra, rb, ca))

print('turned white count:', len(bad))
for cid, ra, rb, colors in bad[:12]:
    print('cid=%d  orig_white=%.2f -> new_white=%.2f' % (cid, ra, rb))
    print('   top orig colors:', colors.most_common(6))
