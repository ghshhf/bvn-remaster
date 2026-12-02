#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""修正版原版背景提取：按 bitmapFormat 精确解码。
   format 3=8bit palette, 4=15bit RGB565, 5=32bit ARGB(RGBA)
"""
import os, re, io, zlib, subprocess
from PIL import Image

FFDEC = r'E:\xmanbian\games_local\tools\ffdec\ffdec-cli.jar'
UPSTREAM = r'E:\xmanbian\games_local\BleachVsNaruto-TagAssets\shared\assets\assets\packs\maps'
WORK = r'E:\xmanbian\games_local\_sr_work'
OUT = os.path.join(WORK, 'orig_bg2')
os.makedirs(OUT, exist_ok=True)

MAP = {
    'GenSe': 'xianshi', 'Rukongai': 'liuhunjie', 'Seireitei': 'jingyantin',
    'Sokyoku': 'shuangji', 'GoteiJusantai': 'zoulang', 'ZangetsuHaka': 'neixin',
    'UchinaruSekai': 'neixin', 'KonohaMura': 'muyecun', 'UchihaMura': 'yuzhibocun',
    'KirinoMura': 'wuyingcun', 'HotSpring': 'wenquan', 'ShumatsuNoTani': 'louding',
    'Forest': 'pubu', 'Roof': 'louding', 'DanGai': 'jianchang',
}

def extract(swf, outpng):
    xml = os.path.join(WORK, '_fix.xml')
    if os.path.exists(xml): os.remove(xml)
    subprocess.run(['java','-jar',FFDEC,'-swf2xml',swf,xml],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not os.path.exists(xml): return None
    s = open(xml, encoding='utf-8', errors='ignore').read()
    m = re.search(r'<item type="(DefineBits[^"]*)"[^>]*characterID="1"[^>]*>', s)
    if not m: return None
    typ, tag = m.group(1), m.group(0)
    if typ == 'DefineBitsTag':
        d = re.search(r'jpegData="([0-9a-fA-F]+)"', tag)
        if not d: return None
        im = Image.open(io.BytesIO(bytes.fromhex(d.group(1)))).convert('RGB')
    else:
        d = re.search(r'zlibBitmapData="([0-9a-fA-F]+)"', tag)
        w = re.search(r'bitmapWidth="(\d+)"', tag)
        h = re.search(r'bitmapHeight="(\d+)"', tag)
        fmt = re.search(r'bitmapFormat="(\d+)"', tag)
        if not (d and w and h): return None
        iw, ih = int(w.group(1)), int(h.group(1))
        f = int(fmt.group(1)) if fmt else (4 if 'Lossless2' not in typ else 5)
        raw = zlib.decompress(bytes.fromhex(d.group(1)))
        if f == 5:
            im = Image.frombytes('RGBA', (iw,ih), raw, 'raw', 'RGBA', 0, 1).convert('RGB')
        elif f == 4:
            # 15bit RGB565, 2 bytes/px
            im = Image.frombytes('RGB', (iw,ih), raw, 'raw', 'RGB;15', 0, 1)
        elif f == 3:
            # 8bit palette: ffdec 通常直接给 RGBA, 尝试
            im = Image.frombytes('RGBA', (iw,ih), raw, 'raw', 'RGBA', 0, 1).convert('RGB')
        else:
            im = Image.frombytes('RGB', (iw,ih), raw, 'raw', 'BGR', 0, 1)
        im = im.convert('RGB')
    im.save(outpng)
    return (im.width, im.height, f if 'Lossless' in typ else 'jpeg')

print('=== fixed extraction ===')
for en, up in MAP.items():
    swf = os.path.join(UPSTREAM, up, up+'.swf')
    if not os.path.exists(swf):
        print(f'  {en}: MISSING'); continue
    out = os.path.join(OUT, en+'.png')
    r = extract(swf, out)
    print(f'  {en:<18} {r}' if r else f'  {en:<18} FAIL')
