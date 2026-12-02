# -*- coding: utf-8 -*-
import re, collections
s = open(r'E:\xmanbian\games_local\canglei_audit.xml', encoding='utf-8', errors='ignore').read()

sizes = collections.Counter()
for m in re.finditer(r'<item[^>]*type="(DefineBits\w*Tag)"[^>]*>', s):
    t = m.group(0); typ = m.group(1)
    w = re.search(r'bitmapWidth="(\d+)"', t)
    h = re.search(r'bitmapHeight="(\d+)"', t)
    if w and h:
        sizes[(typ, int(w.group(1)), int(h.group(1)))] += 1
print('=== bitmap size distribution top20 ===')
for (typ, w, h), c in sizes.most_common(20):
    print('%s %dx%d count=%d' % (typ, w, h, c))
print('total bitmaps:', sum(sizes.values()))
print('DefineSprite count:', s.count('DefineSpriteTag'))
print('FrameTag count:', s.count('<item type="FrameTag"'))
print('shape count:', s.count('DefineShape'))
