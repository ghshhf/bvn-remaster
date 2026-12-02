# -*- coding: utf-8 -*-
"""
批量重着色角色 SWF 的全部位图（DefineBitsLossless2 format5/3）。
原理：解 zlib -> 读 ARGB -> 只改色相/饱和度（alpha 原样保留）-> 写回 zlib。
动作帧、形状、坐标、时间轴、AS3 全部不动，所以动作零变形。

用法：
  py recolor_swf_xml.py <in.xml> <out.xml> <hue_shift_deg> [sat_mul] [hue_center] [hue_span]

hue_shift_deg : 色相旋转角度（0-360）
sat_mul       : 饱和度倍率（默认 1.15）
hue_center    : 只旋转该色相附近的像素（默认 -1 = 全图）
hue_span      : 生效色相范围半宽（默认 60 度）
"""
import re, sys, zlib
from PIL import Image

TAG_RE = re.compile(r'<item type="DefineBitsLossless2Tag"[^>]*characterID="(\d+)"[^>]*>')


def get_attr(tag, name):
    m = re.search(r'\b' + name + r'="([^"]*)"', tag)
    return m.group(1) if m else None


def hue_rotate(r, g, b, shift, sat_mul, center, span):
    import colorsys
    # 保护近白/近黑/近灰像素：这些是铠甲高光、刀身、阴影轮廓。
    # 强行色相旋转会把它们推到纯白，导致角色身体"没渲染出来"般发白。
    mx = max(r, g, b); mn = min(r, g, b)
    # 近白/高亮像素一律不动：刀身、铠甲高光、须佐/闪光特效都在此列。
    # 之前阈值(235/210)太窄，0.76~0.88 白的特效帧被 HLS 舍入推成纯白。
    if mn > 150 or (mx > 200 and mn > 150):
        return (r, g, b)
    if mx < 25:                    # 近黑轮廓 -> 原样保留
        return (r, g, b)
    if (mx - mn) < 12:             # 近灰（低饱和）-> 原样保留
        return (r, g, b)
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    hd = h * 360.0
    if center >= 0:
        diff = abs((hd - center + 180) % 360 - 180)
        if diff > span:
            return (r, g, b)
    hd = (hd + shift) % 360
    s = min(1.0, s * sat_mul)
    # 限制亮度区间，避免 HLS 往返把中间调推到纯白
    l = min(0.85, max(0.12, l))
    nr, ng, nb = colorsys.hls_to_rgb(hd / 360.0, l, s)
    return (int(nr * 255), int(ng * 255), int(nb * 255))


def recolor_fmt5(raw, shift, sat_mul, center, span):
    n = len(raw) // 4
    out = bytearray(len(raw))
    for i in range(n):
        a, r, g, b = raw[i * 4:i * 4 + 4]
        nr, ng, nb = hue_rotate(r, g, b, shift, sat_mul, center, span)
        out[i * 4:i * 4 + 4] = bytes((a, nr, ng, nb))
    return bytes(out)


def recolor_fmt3(raw, color_table_size, shift, sat_mul, center, span):
    ncolors = color_table_size + 1
    table = bytearray(raw[:ncolors * 4])
    for i in range(ncolors):
        a, r, g, b = table[i * 4:i * 4 + 4]
        nr, ng, nb = hue_rotate(r, g, b, shift, sat_mul, center, span)
        table[i * 4:i * 4 + 4] = bytes((a, nr, ng, nb))
    return bytes(table) + raw[ncolors * 4:]


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        return 1
    inp, outp = sys.argv[1], sys.argv[2]
    shift = float(sys.argv[3])
    sat_mul = float(sys.argv[4]) if len(sys.argv) > 4 else 1.15
    center = float(sys.argv[5]) if len(sys.argv) > 5 else -1
    span = float(sys.argv[6]) if len(sys.argv) > 6 else 60.0

    s = open(inp, encoding='utf-8').read()
    tags = list(TAG_RE.finditer(s))
    print('found %d lossless2 tags' % len(tags))
    changed = 0
    failed = 0
    # 从后往前替换，避免偏移
    for m in reversed(tags):
        tag = m.group(0)
        fmt = int(get_attr(tag, 'bitmapFormat') or '5')
        old_hex_m = re.search(r'zlibBitmapData="([0-9a-fA-F]+)"', tag)
        if not old_hex_m:
            failed += 1
            continue
        old_hex = old_hex_m.group(1)
        try:
            raw = zlib.decompress(bytes.fromhex(old_hex))
            if fmt == 5:
                new_raw = recolor_fmt5(raw, shift, sat_mul, center, span)
            elif fmt == 3:
                cts = int(get_attr(tag, 'bitmapColorTableSize') or '0')
                new_raw = recolor_fmt3(raw, cts, shift, sat_mul, center, span)
            else:
                continue
            new_hex = zlib.compress(new_raw, 9).hex()
            new_tag = tag.replace('zlibBitmapData="' + old_hex + '"', 'zlibBitmapData="' + new_hex + '"')
            s = s[:m.start()] + new_tag + s[m.end():]
            changed += 1
        except Exception as e:
            failed += 1
            if failed <= 3:
                print('  fail charID=%s fmt=%s: %s' % (get_attr(tag, 'characterID'), fmt, e))
    open(outp, 'w', encoding='utf-8').write(s)
    print('recolored %d, failed %d -> %s' % (changed, failed, outp))
    return 0


if __name__ == '__main__':
    sys.exit(main())
