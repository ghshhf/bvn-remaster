# -*- coding: utf-8 -*-
"""从候选承载角色SWF里提取一张有代表性的大位图，拼成对照图，便于人工选贴合角色。"""
import re, zlib, io
from pathlib import Path
from PIL import Image, ImageDraw
import subprocess

CLI = r'E:\xmanbian\games_local\tools\ffdec\ffdec-cli.exe'
GAME = Path(r'E:\xmanbian\games_local\bvn_patched_game\assets\fighter')
WORK = Path(r'E:\xmanbian\games_local\candidate_work'); WORK.mkdir(exist_ok=True)
TAG_RE = re.compile(r'<item type="DefineBitsLossless2Tag"[^>]*characterID="(\d+)"[^>]*>')

def attr(tag, name):
    m = re.search(r'\b' + name + r'="([^"]*)"', tag)
    return m.group(1) if m else None

def decode(tag):
    fmt = int(attr(tag,'bitmapFormat') or '5')
    hm = re.search(r'zlibBitmapData="([0-9a-fA-F]+)"', tag)
    if not hm: return None
    raw = zlib.decompress(bytes.fromhex(hm.group(1)))
    w = int(attr(tag,'bitmapWidth') or 0); h = int(attr(tag,'bitmapHeight') or 0)
    if fmt == 5:
        img = Image.frombytes('RGBA',(w,h),raw,'raw','RGBA') if len(raw)>=w*h*4 else None
    else:
        return None
    return img

def pick_representative(xml_path):
    s = open(xml_path, encoding='utf-8', errors='ignore').read()
    cands = []
    for m in TAG_RE.finditer(s):
        img = decode(m.group(0))
        if not img: continue
        w,h = img.size
        # 取中大型位图（角色身体帧），排除满屏特效和超小图标
        if 80 <= w <= 400 and 100 <= h <= 400:
            # 统计非透明、非近白像素比例（有角色内容的帧）
            px = list(img.getdata())
            opaque = sum(1 for p in px if p[3]>128)
            colored = sum(1 for p in px if p[3]>128 and min(p[:3])<200)
            if opaque>2000 and colored>800:
                cands.append((colored, w*h, img))
    if not cands: return None
    cands.sort(key=lambda x:(-x[0]))
    return cands[0][2]

names = ['ichigo','byakuya','toushirou','kakashi','sasuke','madara','itachi',
         'rukia','orihime','karin','neji','gaara','lee','naruto','sakura','gin','ulquiorra','aizen']
cols = 6; cw, ch = 130, 160
sheet = Image.new('RGB',(cols*cw, ((len(names)+cols-1)//cols)*ch),(245,245,245))
d = ImageDraw.Draw(sheet)
for i,name in enumerate(names):
    swf = GAME/(name+'.swf'); xml = WORK/(name+'.xml')
    if not swf.exists(): continue
    if not xml.exists():
        subprocess.run([CLI,'-swf2xml',str(swf),str(xml)],capture_output=True)
    img = pick_representative(str(xml)) if xml.exists() else None
    x=(i%cols)*cw; y=(i//cols)*ch
    d.text((x+4,y+3),name,fill=(20,20,20))
    if img:
        img.thumbnail((cw-10,ch-24))
        sheet.paste(img,(x+(cw-img.width)//2,y+20),img if img.mode=='RGBA' else None)
sheet.save(r'E:\xmanbian\games_local\候选承载角色对照图.png')
print('saved: 候选承载角色对照图.png', sheet.size)
