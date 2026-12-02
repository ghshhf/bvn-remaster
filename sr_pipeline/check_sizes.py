#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""列出 patched 地图当前 chid=1 位图尺寸，识别基准是否被放大过。"""
import os, re, subprocess, json, io
from PIL import Image

JAR = r'E:\xmanbian\games_local\tools\ffdec\ffdec-cli.jar'
MAP = r'E:\xmanbian\games_local\bvn_patched_game\assets\map'
UP = r'E:\xmanbian\games_local\BleachVsNaruto-TagAssets\shared\assets\assets\packs\maps'
WORK = r'E:\xmanbian\games_local\_sr_work\_sizes'
os.makedirs(WORK, exist_ok=True)
OUT = os.path.join(WORK, 'sizes.json')


def info(swf):
    xml = os.path.join(WORK, 'tmp.xml')
    if os.path.exists(xml):
        os.remove(xml)
    subprocess.run(['java', '-jar', JAR, '-swf2xml', swf, xml],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not os.path.exists(xml):
        return None
    s = open(xml, encoding='utf-8', errors='ignore').read()
    m = re.search(r'<item type="(DefineBits[^"]*)"[^>]*characterID="1"[^>]*>', s)
    if not m:
        return None
    tag = m.group(0)
    typ = re.search(r'type="([^"]+)"', tag).group(1)
    fmt = re.search(r'bitmapFormat="(\d+)"', tag)
    if typ == 'DefineBitsTag':
        d = re.search(r'jpegData="([0-9a-fA-F]+)"', tag)
        if d:
            try:
                im = Image.open(io.BytesIO(bytes.fromhex(d.group(1))))
                return dict(type=typ, w=im.width, h=im.height, fmt=None)
            except Exception:
                pass
        return dict(type=typ, w=0, h=0, fmt=None)
    w = re.search(r'(?:bitmapWidth|jpegWidth)="(\d+)"', tag)
    h = re.search(r'(?:bitmapHeight|jpegHeight)="(\d+)"', tag)
    return dict(type=typ, w=int(w.group(1)) if w else 0, h=int(h.group(1)) if h else 0,
                fmt=int(fmt.group(1)) if fmt else None)


res = {'patched': {}, 'upstream': {}}
print('=== PATCHED ===')
for f in sorted(os.listdir(MAP)):
    if not f.lower().endswith('.swf'):
        continue
    n = os.path.splitext(f)[0]
    i = info(os.path.join(MAP, f))
    res['patched'][n] = i
    print('  %-18s %s' % (n, i))

print('=== UPSTREAM ===')
for d in sorted(os.listdir(UP)):
    dd = os.path.join(UP, d)
    if not os.path.isdir(dd):
        continue
    swf = os.path.join(dd, d + '.swf')
    if not os.path.exists(swf):
        continue
    i = info(swf)
    res['upstream'][d] = i
    print('  %-18s %s' % (d, i))

json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('saved', OUT)
