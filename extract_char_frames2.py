# -*- coding: utf-8 -*-
"""更聪明地提取角色实际建模帧：优先取"有头有身体"的中型帧，排除纯特效。
判断标准：颜色分布应该是"肤色+服装色+深色描边"混合，而不是单色能量团。"""
import re, zlib, io, colorsys
from pathlib import Path
from PIL import Image, ImageDraw
import subprocess

CLI = r'E:\xmanbian\games_local\tools\ffdec\ffdec-cli.exe'
GAME = Path(r'E:\xmanbian\games_local\bvn_patched_game\assets\fighter')
WORK = Path(r'E:\xmanbian\games_local\candidate_work2'); WORK.mkdir(exist_ok=True)
TAG_RE = re.compile(r'<item type="DefineBitsLossless2Tag"[^>]*characterID="(\d+)"[^>]*>')

def attr(tag, name):
    m = re.search(r'\b' + name + r'="([^"]*)"', tag)
    return m.group(1) if m else None

def decode(tag):
    fmt = int(attr(tag,'bitmapFormat') or '5')
    hm = re.search(r'zlibBitmapData="([0-9a-fA-F]+)"', tag)
    if not hm: return None
    try: raw = zlib.decompress(bytes.fromhex(hm.group(1)))
    except Exception: return None
    w = int(attr(tag,'bitmapWidth') or 0); h = int(attr(tag,'bitmapHeight') or 0)
    if fmt != 5 or w*h*4 > len(raw): return None
    return Image.frombytes('RGBA',(w,h),raw,'raw','RGBA')

def is_character(img):
    """角色帧 = 有肤色 + 有深色描边 + 有中等饱和服装色，不是纯能量团"""
    w,h = img.size
    if not (60<=w<=400 and 80<=h<=400): return False
    px = list(img.getdata())
    op = [p for p in px if p[3]>128]
    if len(op) < 3000: return False
    skin=0; dark=0; sat=0
    for r,g,b,a in op[::7]:  # 采样
        mx=max(r,g,b); mn=min(r,g,b)
        if mx<70: dark+=1
        # 肤色：暖色 R>G>B 且中高亮
        if r>150 and g>90 and b<160 and r>g>b: skin+=1
        if mx-mn>50 and 60<mx<240: sat+=1
    n=len(op)//7
    return skin>n*0.03 and dark>n*0.05 and sat>n*0.10

def pick(xml_path):
    s = open(xml_path, encoding='utf-8', errors='ignore').read()
    cands=[]
    for m in TAG_RE.finditer(s):
        img = decode(m.group(0))
        if img and is_character(img):
            cands.append(img)
    if not cands: return None
    # 取面积最大的角色帧（通常是全身站立）
    cands.sort(key=lambda x:-(x.width*x.height))
    return cands[0]

names = ['ichigo','byakuya','toushirou','kakashi','sasuke','madara','itachi',
         'rukia','orihime','karin','neji','gaara','lee','naruto','sakura','gin','ulquiorra','aizen']
cols=6; cw,ch=140,180
sheet=Image.new('RGB',(cols*cw,((len(names)+cols-1)//cols)*ch),(250,250,250))
d=ImageDraw.Draw(sheet)
found=[]
for i,name in enumerate(names):
    swf=GAME/(name+'.swf'); xml=WORK/(name+'.xml')
    if not swf.exists(): continue
    if not xml.exists(): subprocess.run([CLI,'-swf2xml',str(swf),str(xml)],capture_output=True)
    img=pick(str(xml)) if xml.exists() else None
    x=(i%cols)*cw; y=(i//cols)*ch
    d.text((x+4,y+3),name,fill=(20,20,20))
    if img:
        found.append(name)
        img.thumbnail((cw-12,ch-26))
        sheet.paste(img,(x+(cw-img.width)//2,y+20),img)
    else:
        d.text((x+20,y+40),'no frame',fill=(160,160,160))
sheet.save(r'E:\xmanbian\games_local\候选承载角色对照图2.png')
print('saved, found:',found)
