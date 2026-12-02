# -*- coding: utf-8 -*-
"""找大面积白化帧（可见像素>100 且>80%纯白）= 角色身体变白"""
import os, sys, glob
from PIL import Image

def scan(folder, label):
    files = sorted(glob.glob(os.path.join(folder, '*.png')))
    big_white = []
    for f in files:
        im = Image.open(f).convert('RGBA')
        px = im.get_flattened_data() if hasattr(im, 'get_flattened_data') else list(im.getdata())
        vis = [p for p in px if p[3] >= 200]
        if len(vis) < 100:
            continue
        white = sum(1 for p in vis if p[0] > 235 and p[1] > 235 and p[2] > 235)
        if white / len(vis) > 0.75:
            big_white.append((os.path.basename(f), len(vis), round(white/len(vis), 2)))
    print('%s: total=%d big_white=%d' % (label, len(files), len(big_white)))
    for x in big_white[:15]:
        print('   ', x)
    return big_white

scan(sys.argv[1], 'OC')
if len(sys.argv) > 2:
    scan(sys.argv[2], 'ORIG')
