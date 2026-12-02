#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""探查 patched 地图 SWF 与上游原版地图 SWF 的背景位图(chid=1)信息，建立映射。"""
import os, re, sys, subprocess
from PIL import Image
import io

FFDEC = r'E:\xmanbian\games_local\tools\ffdec\ffdec-cli.jar'
PATCHED = r'E:\xmanbian\games_local\bvn_patched_game\assets\map'
UPSTREAM = r'E:\xmanbian\games_local\BleachVsNaruto-TagAssets\shared\assets\assets\packs\maps'
WORK = r'E:\xmanbian\games_local\_sr_work'

def bg_info(swf):
    """返回 (type, w, h, jpeg_bytes or None)"""
    xml = os.path.join(WORK, '_probe.xml')
    if os.path.exists(xml): os.remove(xml)
    subprocess.run(['java','-jar',FFDEC,'-swf2xml',swf,xml],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not os.path.exists(xml): return None
    s = open(xml, encoding='utf-8', errors='ignore').read()
    m = re.search(r'<item type="(DefineBits[^"]*)"[^>]*characterID="1"[^>]*>', s)
    if not m: return None
    typ = m.group(1)
    tag = m.group(0)
    if typ == 'DefineBitsTag':
        d = re.search(r'jpegData="([0-9a-fA-F]+)"', tag)
        if not d: return (typ,0,0,None)
        raw = bytes.fromhex(d.group(1))
        try:
            im = Image.open(io.BytesIO(raw))
            return (typ, im.width, im.height, raw)
        except: return (typ,0,0,raw)
    elif 'Lossless' in typ:
        w = re.search(r'bitmapWidth="(\d+)"', tag)
        h = re.search(r'bitmapHeight="(\d+)"', tag)
        return (typ, int(w.group(1)) if w else 0, int(h.group(1)) if h else 0, None)
    return (typ,0,0,None)

print('=== PATCHED backgrounds ===')
patched = {}
for f in sorted(os.listdir(PATCHED)):
    if not f.lower().endswith('.swf'): continue
    name = os.path.splitext(f)[0]
    info = bg_info(os.path.join(PATCHED, f))
    patched[name] = info
    print(f'  {name:<20} {info[0] if info else "NONE":<22} {info[1]}x{info[2]}' if info else f'  {name:<20} NONE')

print('\n=== UPSTREAM backgrounds ===')
upstream = {}
for d in sorted(os.listdir(UPSTREAM)):
    dd = os.path.join(UPSTREAM, d)
    if not os.path.isdir(dd): continue
    swf = os.path.join(dd, d + '.swf')
    if not os.path.exists(swf): continue
    info = bg_info(swf)
    upstream[d] = info
    print(f'  {d:<20} {info[0] if info else "NONE":<22} {info[1]}x{info[2]}' if info else f'  {d:<20} NONE')
