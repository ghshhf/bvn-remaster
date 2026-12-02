# -*- coding: utf-8 -*-
"""分析原创角色导出的 PNG：统计 alpha 分布、白色占比，判断是否渲染异常"""
import os, sys, glob
from PIL import Image

folder = sys.argv[1]
files = glob.glob(os.path.join(folder, '*.png'))
print('total png:', len(files))

opaque_white = 0      # 全不透明白
transparent = 0
normal = 0
samples = []
for f in files[:400]:
    im = Image.open(f).convert('RGBA')
    px = list(im.getdata())
    n = len(px)
    a_zero = sum(1 for p in px if p[3] < 10)
    # 非透明像素中接近纯白的比例
    vis = [p for p in px if p[3] >= 200]
    white = sum(1 for p in vis if p[0] > 235 and p[1] > 235 and p[2] > 235) if vis else 0
    ratio_white = white / len(vis) if vis else 0
    if a_zero == n:
        transparent += 1
    elif ratio_white > 0.8:
        opaque_white += 1
        if len(samples) < 8:
            samples.append((os.path.basename(f), round(ratio_white, 2), len(vis)))
    else:
        normal += 1

print('sampled:', min(400, len(files)))
print('transparent(full):', transparent)
print('opaque_white(>80%):', opaque_white)
print('normal:', normal)
print('white samples:', samples)

# 对比原版 ichigo
if len(sys.argv) > 2:
    folder2 = sys.argv[2]
    files2 = glob.glob(os.path.join(folder2, '*.png'))
    w2 = 0; n2 = 0
    for f in files2[:400]:
        im = Image.open(f).convert('RGBA')
        px = list(im.getdata())
        vis = [p for p in px if p[3] >= 200]
        if not vis: continue
        white = sum(1 for p in vis if p[0] > 235 and p[1] > 235 and p[2] > 235)
        if white / len(vis) > 0.8: w2 += 1
        else: n2 += 1
    print('ORIGINAL white(>80%):', w2, 'normal:', n2)
