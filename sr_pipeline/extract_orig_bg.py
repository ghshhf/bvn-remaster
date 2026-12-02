#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从上游 GPL 原版地图 SWF 提取 chid=1 背景位图，保存为 PNG。"""
import os, re, io, subprocess
from PIL import Image

FFDEC = r'E:\xmanbian\games_local\tools\ffdec\ffdec-cli.jar'
UPSTREAM = r'E:\xmanbian\games_local\BleachVsNaruto-TagAssets\shared\assets\assets\packs\maps'
WORK = r'E:\xmanbian\games_local\_sr_work'
OUT = os.path.join(WORK, 'orig_bg')
os.makedirs(OUT, exist_ok=True)

# patched英文名 -> 上游拼音目录名
MAP = {
    'GenSe': 'xianshi',
    'Rukongai': 'liuhunjie',
    'Seireitei': 'jingyantin',
    'Sokyoku': 'shuangji',
    'GoteiJusantai': 'zoulang',
    'ZangetsuHaka': 'neixin',
    'UchinaruSekai': 'neixin',
    'KonohaMura': 'muyecun',
    'UchihaMura': 'yuzhibocun',
    'KirinoMura': 'wuyingcun',
    'HotSpring': 'wenquan',
    'ShumatsuNoTani': 'louding',
    'Forest': 'pubu',
    'Roof': 'louding',
    'DanGai': 'jianchang',
}

def extract(swf, outpng):
    xml = os.path.join(WORK, '_extract.xml')
    if os.path.exists(xml): os.remove(xml)
    subprocess.run(['java','-jar',FFDEC,'-swf2xml',swf,xml],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not os.path.exists(xml): return None
    s = open(xml, encoding='utf-8', errors='ignore').read()
    # 找 characterID=1 的位图 tag
    m = re.search(r'<item type="(DefineBits[^"]*)"[^>]*characterID="1"[^>]*>', s)
    if not m: return None
    typ, tag = m.group(1), m.group(0)
    if typ == 'DefineBitsTag':
        d = re.search(r'jpegData="([0-9a-fA-F]+)"', tag)
        if not d: return None
        raw = bytes.fromhex(d.group(1))
        im = Image.open(io.BytesIO(raw)).convert('RGB')
    elif 'Lossless2' in typ:
        d = re.search(r'zlibBitmapData="([0-9a-fA-F]+)"', tag)
        w = re.search(r'bitmapWidth="(\d+)"', tag)
        h = re.search(r'bitmapHeight="(\d+)"', tag)
        if not d: return None
        import zlib
        raw = zlib.decompress(bytes.fromhex(d.group(1)))
        iw, ih = int(w.group(1)), int(h.group(1))
        im = Image.frombytes('RGBA', (iw, ih), raw, 'raw', 'RGBA', 0, 1).convert('RGB')
    elif 'Lossless' in typ:
        d = re.search(r'zlibBitmapData="([0-9a-fA-F]+)"', tag)
        w = re.search(r'bitmapWidth="(\d+)"', tag)
        h = re.search(r'bitmapHeight="(\d+)"', tag)
        if not d: return None
        import zlib
        raw = zlib.decompress(bytes.fromhex(d.group(1)))
        iw, ih = int(w.group(1)), int(h.group(1))
        # Lossless 24bit BGR
        im = Image.frombytes('RGB', (iw, ih), raw, 'raw', 'BGR', 0, 1)
    else:
        return None
    im.save(outpng)
    return im.size

print('=== extracting original backgrounds ===')
done = 0
for en, up in MAP.items():
    swf = os.path.join(UPSTREAM, up, up + '.swf')
    if not os.path.exists(swf):
        print(f'  {en:<18} MISSING {up}.swf')
        continue
    out = os.path.join(OUT, en + '.png')
    sz = extract(swf, out)
    if sz:
        print(f'  {en:<18} <- {up:<18} {sz[0]}x{sz[1]}')
        done += 1
    else:
        print(f'  {en:<18} EXTRACT_FAIL')
print(f'done={done}/{len(MAP)}')
