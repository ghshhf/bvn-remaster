# -*- coding: utf-8 -*-
"""
强制染色重着色：专门解决"白底角色"（白哉/露琪亚类）换色后仍全白的问题。
原理：近白/近灰像素不再跳过，而是保留其明暗层次(luma)，用目标色相重新上色。
这样白色死霸装会被染成主题色，同时保留褶皱/高光/阴影的体积感。

用法：
  py recolor_force.py <in.xml> <out.xml> <target_h> <target_s> [dark_guard]
  target_h: 目标色相 0-360 (如 月紫=275, 冰蓝=200, 雷蓝=225)
  target_s: 目标饱和度 0-1 (如 0.55)
  dark_guard: 是否保护近黑轮廓(1=保护, 默认1)
"""
import re, sys, zlib, colorsys

TAG_RE = re.compile(r'<item type="DefineBitsLossless2Tag"[^>]*characterID="(\d+)"[^>]*>')

def attr(tag, name):
    m = re.search(r'\b' + name + r'="([^"]*)"', tag)
    return m.group(1) if m else None

def force_color(r, g, b, th, ts, dark_guard):
    a = max(r, g, b); mn = min(r, g, b)
    mx = a
    # 近黑轮廓保护（眼睛/描边/胡子），保留原样
    if dark_guard and mx < 30:
        return (r, g, b)
    # 计算原始亮度（感知加权），保留明暗层次
    luma = (0.299*r + 0.587*g + 0.114*b) / 255.0
    # 原色有明确色相且饱和度足够 -> 也强制染到目标色相，但保留其亮度
    # 这样整张图统一到主题色，不会一半白一半原色
    # 亮度映射：暗部压一点，亮部保留高光，避免全糊成一片
    l2 = 0.10 + luma * 0.80          # 0..1 -> 0.10..0.90
    l2 = min(0.92, max(0.08, l2))
    # 高饱和原色（如红腰带/蓝饰品）略微保留，避免全图死板单色
    if mx > 30 and (mx - mn) > 70:
        oh, ol, osat = colorsys.rgb_to_hls(r/255.0, g/255.0, b/255.0)
        # 混合：70% 目标色相 + 30% 原色相，保留服装层次
        dh = (th + oh) / 2.0
        s2 = min(1.0, ts * 1.05)
    else:
        dh = th
        s2 = ts
    nr, ng, nb = colorsys.hls_to_rgb(dh % 1.0, l2, s2)
    return (int(nr*255), int(ng*255), int(nb*255))

def recolor_fmt5(raw, th, ts, dg):
    n = len(raw)//4; out = bytearray(len(raw))
    for i in range(n):
        a, r, g, b = raw[i*4:i*4+4]
        nr, ng, nb = force_color(r, g, b, th, ts, dg)
        out[i*4:i*4+4] = bytes((a, nr, ng, nb))
    return bytes(out)

def recolor_fmt3(raw, cts, th, ts, dg):
    n = cts + 1; table = bytearray(raw[:n*4])
    for i in range(n):
        a, r, g, b = table[i*4:i*4+4]
        nr, ng, nb = force_color(r, g, b, th, ts, dg)
        table[i*4:i*4+4] = bytes((a, nr, ng, nb))
    return bytes(table) + raw[n*4:]

def main():
    if len(sys.argv) < 5:
        print(__doc__); return 1
    inp, outp = sys.argv[1], sys.argv[2]
    th = float(sys.argv[3]) / 360.0
    ts = float(sys.argv[4])
    dg = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    s = open(inp, encoding='utf-8', errors='ignore').read()
    changed = 0; failed = 0
    for m in reversed(list(TAG_RE.finditer(s))):
        tag = m.group(0)
        fmt = int(attr(tag, 'bitmapFormat') or '5')
        hm = re.search(r'zlibBitmapData="([0-9a-fA-F]+)"', tag)
        if not hm: failed += 1; continue
        try:
            raw = zlib.decompress(bytes.fromhex(hm.group(1)))
            if fmt == 5: new_raw = recolor_fmt5(raw, th, ts, dg)
            elif fmt == 3:
                cts = int(attr(tag, 'bitmapColorTableSize') or '0')
                new_raw = recolor_fmt3(raw, cts, th, ts, dg)
            else: continue
            new_hex = zlib.compress(new_raw, 9).hex()
            s = s[:m.start()] + tag.replace(hm.group(1), new_hex) + s[m.end():]
            changed += 1
        except Exception as e:
            failed += 1
            if failed <= 2: print('  fail:', e)
    open(outp, 'w', encoding='utf-8', errors='ignore').write(s)
    print('force-colored %d tags, failed %d -> %s' % (changed, failed, outp))
    return 0

if __name__ == '__main__':
    sys.exit(main())
