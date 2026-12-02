#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扫描游戏所有 SWF 导出位图，找出可能含英文文字的大尺寸界面图。"""
import os, subprocess
from PIL import Image

FFDEC = r'E:\xmanbian\games_local\tools\ffdec\ffdec-cli.jar'
GAME = r'E:\xmanbian\games_local\bvn_patched_game'
WORK = r'E:\xmanbian\games_local\_sr_work\all_swf_img'
os.makedirs(WORK, exist_ok=True)

# 找所有 SWF（限制：主SWF + assets/ui + assets 根的中小文件）
swfs = [os.path.join(GAME, 'FighterTester.swf')]
for sub in ('assets', 'assets/ui', 'assets/config'):
    d = os.path.join(GAME, sub)
    if os.path.isdir(d):
        for f in os.listdir(d):
            if f.lower().endswith('.swf') and os.path.getsize(os.path.join(d,f)) < 5*1024*1024:
                swfs.append(os.path.join(d, f))

results = []
for i, swf in enumerate(swfs):
    out = os.path.join(WORK, f's{i}')
    os.makedirs(out, exist_ok=True)
    subprocess.run(['java','-jar',FFDEC,'-export','image',out,swf],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    imgs = []
    for f in os.listdir(out):
        if f.lower().endswith(('.png','.jpg','.jpeg')):
            p = os.path.join(out, f)
            try:
                im = Image.open(p)
                if im.width >= 300 and im.height >= 100:
                    imgs.append((f, im.width, im.height))
            except: pass
    if imgs:
        results.append((os.path.basename(swf), imgs))

print('=== SWF with large images (candidate UI text) ===')
for name, imgs in results:
    print(f'  {name}')
    for f, w, h in imgs[:10]:
        print(f'    {f} {w}x{h}')
