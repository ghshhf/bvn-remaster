#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扫描游戏配置与 SWF XML 中的英文可显示文本，为全面中文化定位。"""
import os, re, glob

CFG = r'E:\xmanbian\games_local\bvn_patched_game\assets\config'
ASSETS = r'E:\xmanbian\games_local\bvn_patched_game\assets'

print('=== config files ===')
for f in sorted(os.listdir(CFG)):
    print(' ', f, os.path.getsize(os.path.join(CFG, f)), 'B')

print('\n=== XML/text attrs with ASCII words in fighter.xml ===')
p = os.path.join(CFG, 'fighter.xml')
if os.path.exists(p):
    s = open(p, encoding='utf-8', errors='ignore').read()
    seen = set()
    for m in re.finditer(r'(\w+)\s*=\s*"([^"]*)"', s):
        key, val = m.group(1), m.group(2)
        if re.search(r'[A-Za-z]{3,}', val) and key in ('name','label','title','desc','showName','chName','text'):
            if val not in seen:
                seen.add(val)
                print(f'  {key} = {val}')

print('\n=== all distinct config XML attr names ===')
keys = set()
for f in glob.glob(os.path.join(CFG, '*.xml')):
    s = open(f, encoding='utf-8', errors='ignore').read()
    for m in re.finditer(r'(\w+)\s*=\s*"', s):
        keys.add(m.group(1))
print(' ', sorted(keys))

print('\n=== UI SWF → export XML and find text tags ===')
import subprocess
FFDEC = r'E:\xmanbian\games_local\tools\ffdec\ffdec-cli.jar'
WORK = r'E:\xmanbian\games_local\_sr_work'
ui_dir = os.path.join(ASSETS, 'ui')
for swf in glob.glob(os.path.join(ui_dir, '*.swf'))[:40]:
    xml = os.path.join(WORK, '_ui_probe.xml')
    if os.path.exists(xml): os.remove(xml)
    subprocess.run(['java','-jar',FFDEC,'-swf2xml',swf,xml],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not os.path.exists(xml): continue
    s = open(xml, encoding='utf-8', errors='ignore').read()
    texts = re.findall(r'<item type="DefineTextTag"[^>]*characterID="(\d+)"', s)
    if texts:
        print(f'  {os.path.basename(swf)}: {len(texts)} text tags (ids {",".join(texts[:8])})')
