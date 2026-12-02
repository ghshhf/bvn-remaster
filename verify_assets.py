#!/usr/bin/env python3
"""验收 5 个原创角色的四件套：文件存在 + 尺寸符合官方规格。"""
from PIL import Image
import os

BASE = r'E:\xmanbian\games_local\bvn_oc_assets'
PAIRS = [('苍雷剑士', 'canglei'), ('焰武者', 'yanwu'), ('月灵', 'yueling'),
         ('暗影忍', 'anaying'), ('风刃', 'fengren')]
SPEC = {'': (50, 48), '_b': (245, 62), '_m': (102, 64), '_w': (300, 250)}

ok = bad = 0
for ch, cid in PAIRS:
    row = []
    for suf, (w, h) in SPEC.items():
        path = os.path.join(BASE, ch, 'face', cid + suf + '.png')
        label = suf or 'main'
        if os.path.exists(path):
            size = Image.open(path).size
            good = size == (w, h)
            row.append('%s:%s%s' % (label, size, 'OK' if good else 'BAD'))
            ok += good
            bad += (not good)
        else:
            row.append('%s:MISSING' % label)
            bad += 1
    print('%s  %s' % (ch, '  '.join(row)))
print('TOTAL ok=%d bad=%d' % (ok, bad))
