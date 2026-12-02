#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把定稿招式表图片写回主 SWF 的 DefineBitsJPEG2Tag(characterID=17)。"""
import os, re, sys, shutil, subprocess, io
from PIL import Image

WORK = r'E:\xmanbian\games_local\_sr_work'
JAR = r'E:\xmanbian\games_local\tools\ffdec\ffdec-cli.jar'
SWF = r'E:\xmanbian\games_local\bvn_patched_game\FighterTester.swf'
IMG = os.path.join(WORK, 'movelist_final.png')
OUT = os.path.join(WORK, 'FighterTester_cnhd.swf')

work = os.path.join(WORK, 'cnhd_work')
os.makedirs(work, exist_ok=True)
xml = os.path.join(work, 'main.xml')
if not os.path.exists(xml):
    subprocess.run(['java', '-jar', JAR, '-swf2xml', SWF, xml], capture_output=True, text=True, timeout=900)
s = open(xml, encoding='utf-8').read()
m = re.search(r'<item type="DefineBitsJPEG2Tag"[^>]*characterID="17"[^>]*>', s, re.S)
if not m:
    print('TAG_NOT_FOUND'); sys.exit(1)
tag = m.group(0)
buf = io.BytesIO()
Image.open(IMG).convert('RGB').save(buf, 'JPEG', quality=95, subsampling=0)
hexd = buf.getvalue().hex()
nt = re.sub(r'imageData="[0-9a-fA-F]*"', lambda _: 'imageData="' + hexd + '"', tag, count=1)
s2 = s[:m.start()] + nt + s[m.end():]
nx = os.path.join(work, 'main.final.xml')
open(nx, 'w', encoding='utf-8').write(s2)
r = subprocess.run(['java', '-jar', JAR, '-xml2swf', nx, OUT], capture_output=True, text=True, timeout=900)
if not os.path.exists(OUT):
    print('XML2SWF FAIL', r.stdout[-300:]); sys.exit(1)
bakdir = os.path.join(WORK, 'hd_backup')
os.makedirs(bakdir, exist_ok=True)
bak = os.path.join(bakdir, 'FighterTester_before_final.swf')
if not os.path.exists(bak):
    shutil.copy2(SWF, bak)
shutil.copy2(OUT, SWF)
print('INSTALLED', os.path.getsize(SWF), 'bytes')
