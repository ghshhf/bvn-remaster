#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""招式表收尾：把每格右上角原版灰字压暗到接近背景（保留结构，不补丁）。"""
import sys
from PIL import Image, ImageDraw, ImageFont

SRC = sys.argv[1] if len(sys.argv) > 1 else r'E:\xmanbian\games_local\_sr_work\movelist_cn_hd.png'
DST = sys.argv[2] if len(sys.argv) > 2 else r'E:\xmanbian\games_local\_sr_work\movelist_final.png'

im = Image.open(SRC).convert('RGB')
W, H = im.size
px = im.load()

BANDS = [(66, 86), (218, 236), (370, 387)]
COLS = [(0, 241), (267, 508), (534, W)]
DIM = 0.30


def lum(p):
    return (p[0] * 299 + p[1] * 587 + p[2] * 114) // 1000


n = 0
for (ys, ye) in BANDS:
    for (cs, ce) in COLS:
        for x in range(cs + 148, min(ce, W)):
            for y in range(ys - 3, ye + 4):
                if not (0 <= y < H):
                    continue
                p = px[x, y]
                if lum(p) > 96:
                    px[x, y] = (int(p[0] * DIM), int(p[1] * DIM), int(p[2] * DIM))
                    n += 1

TB = (118, 120, 122)
for y in range(0, 44):
    for x in range(0, W):
        px[x, y] = TB

dr = ImageDraw.Draw(im)
try:
    ft = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 27)
except Exception:
    ft = ImageFont.load_default()
dr.text((10, 4), '\u62db\u5f0f\u8868', font=ft, fill=(28, 108, 216))

im.save(DST)
print('dimmed=%d -> %s' % (n, DST))
