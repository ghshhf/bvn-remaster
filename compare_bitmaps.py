# -*- coding: utf-8 -*-
"""对比原版与重着色版 SWF 的位图：找出哪些 characterID 被改坏（变全白）"""
import re, sys, zlib

def load_tags(path):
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

if __name__ == '__main__':
    a = load_tags(sys.argv[1])
    b = load_tags(sys.argv[2])
    print('orig tags:', len(a), 'recolor tags:', len(b))
    common = set(a) & set(b)
    print('common:', len(common))
    same = 0; changed = 0; broken = 0
    for cid in sorted(common):
        fa, ha = a[cid]; fb, hb = b[cid]
        if ha == hb:
            same += 1
            continue
        changed += 1
        try:
            raw = zlib.decompress(bytes.fromhex(hb))
            if fb == 5:
                # ARGB: 检查非透明像素的 RGB
                n = len(raw) // 4
                vis = 0; white = 0
                for i in range(n):
                    alpha, r, g, bl = raw[i*4:i*4+4]
                    if alpha >= 200:
                        vis += 1
                        if r > 235 and g > 235 and bl > 235:
                            white += 1
                if vis > 0 and white / vis > 0.8:
                    broken += 1
                    if broken <= 12:
                        print('  BROKEN cid=%d white=%d/%d' % (cid, white, vis))
        except Exception as e:
            if broken <= 12:
                print('  DECOMPRESS FAIL cid=%d %s' % (cid, e))
    print('same:', same, 'changed:', changed, 'broken(white):', broken)
