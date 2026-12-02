# -*- coding: utf-8 -*-
"""导出指定 characterID 的位图为 PNG，用肉眼确认是角色帧还是特效帧。"""
import re, zlib, sys
from pathlib import Path
from PIL import Image

xml = sys.argv[1]; want = set(int(x) for x in sys.argv[2].split(','))
s = open(xml, encoding='utf-8', errors='ignore').read()
TAG_RE = re.compile(r'<item type="DefineBitsLossless2Tag"[^>]*characterID="(\d+)"[^>]*>')
out = Path(r'E:\xmanbian\games_local\cid_dump'); out.mkdir(exist_ok=True)
for m in TAG_RE.finditer(s):
    tag=m.group(0); cid=int(m.group(1))
    if cid not in want: continue
    fmt=int(re.search(r'bitmapFormat="(\d+)"',tag).group(1))
    w=int(re.search(r'bitmapWidth="(\d+)"',tag).group(1))
    h=int(re.search(r'bitmapHeight="(\d+)"',tag).group(1))
    hm=re.search(r'zlibBitmapData="([0-9a-fA-F]+)"',tag)
    raw=zlib.decompress(bytes.fromhex(hm.group(1)))
    if fmt==5 and len(raw)>=w*h*4:
        img=Image.frombytes('RGBA',(w,h),raw,'raw','RGBA')
        img.save(out/('cid_%d.png'%cid))
        print('saved cid_%d %dx%d'%(cid,w,h))
    elif fmt==3:
        print('cid_%d fmt3 %dx%d (indexed, skip)'%(cid,w,h))
