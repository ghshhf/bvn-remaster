#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把中文化招式表写回主 SWF 的 DefineBitsTag。"""
import os, re, io, subprocess, shutil
from PIL import Image

FFDEC = r'E:\xmanbian\games_local\tools\ffdec\ffdec-cli.jar'
SWF = r'E:\xmanbian\games_local\bvn_patched_game\FighterTester.swf'
WORK = r'E:\xmanbian\games_local\_sr_work'
XML = os.path.join(WORK, 'main.xml')
OUT_SWF = os.path.join(WORK, 'FighterTester_cn.swf')
CN_IMG = os.path.join(WORK, 'movelist_cn.png')

# 1. 导出主 SWF XML
print('exporting xml...')
subprocess.run(['java','-jar',FFDEC,'-swf2xml',SWF,XML],
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

s = open(XML, encoding='utf-8').read()
# 主 SWF 的 movelist 是 DefineBitsJPEG2Tag characterID=17
m = re.search(r'<item type="DefineBitsJPEG2Tag"[^>]*characterID="17"[^>]*>', s)
if not m:
    m = re.search(r'<item type="DefineBitsJPEG2Tag"[^>]*>', s)
if not m:
    print('NO_CANDIDATE'); raise SystemExit(1)
target = ('17', m.start(), m.end())
print('target chid=', target[0])

# 2. 生成 JPEG（quality 90, 4:4:4）
im = Image.open(CN_IMG).convert('RGB')
buf = io.BytesIO()
im.save(buf, 'JPEG', quality=92, subsampling=0)
hexdata = buf.getvalue().hex()

# 3. 替换对应 tag 的 jpegData
old_tag = s[target[1]:target[2]]
new_tag = re.sub(r'imageData="[0-9a-fA-F]*"', 'imageData="'+hexdata+'"', old_tag, count=1)
s2 = s[:target[1]] + new_tag + s[target[2]:]

xml2 = os.path.join(WORK, 'main_cn.xml')
open(xml2, 'w', encoding='utf-8').write(s2)

# 4. 编译回 SWF
print('compiling swf...')
subprocess.run(['java','-jar',FFDEC,'-xml2swf',xml2,OUT_SWF],
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
if os.path.exists(OUT_SWF):
    print('SWF_OK', os.path.getsize(OUT_SWF), 'bytes')
else:
    print('SWF_FAIL')
