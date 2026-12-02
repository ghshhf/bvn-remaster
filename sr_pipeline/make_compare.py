#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""原版 vs 超分 局部放大对比图（同一区域，同一显示尺寸）。"""
import os
from PIL import Image, ImageDraw, ImageFont

ORIG = r'E:\xmanbian\games_local\_sr_work\orig_bg2\KonohaMura.png'
SR = r'E:\xmanbian\games_local\_sr_work\sr_bg2\KonohaMura.png'
OUT = r'E:\xmanbian\_bvn_release\docs\hd_compare.png'
os.makedirs(os.path.dirname(OUT), exist_ok=True)

BOX = (100, 140, 300, 240)          # 原图坐标 200x100
DW, DH = 640, 320                   # 每侧显示尺寸

o = Image.open(ORIG).convert('RGB').crop(BOX)
s = Image.open(SR).convert('RGB').crop(tuple(v * 4 for v in BOX))

o_d = o.resize((DW, DH), Image.BICUBIC)     # 模拟游戏内位图拉伸
s_d = s.resize((DW, DH), Image.LANCZOS)     # 超分后下采样

PAD, TITLE = 16, 40
canvas = Image.new('RGB', (DW * 2 + PAD * 3, DH + TITLE + PAD * 2), (22, 22, 24))
canvas.paste(o_d, (PAD, TITLE + PAD))
canvas.paste(s_d, (PAD * 2 + DW, TITLE + PAD))

dr = ImageDraw.Draw(canvas)
try:
    ft = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 21)
except Exception:
    ft = ImageFont.load_default()
dr.text((PAD + 2, 11), '原版位图拉伸（局部 3.2x）', font=ft, fill=(190, 190, 195))
dr.text((PAD * 2 + DW + 2, 11), '超分后同尺寸（细节重建）', font=ft, fill=(110, 195, 255))
dr.rectangle([PAD, TITLE + PAD, PAD + DW, TITLE + PAD + DH], outline=(64, 64, 68))
dr.rectangle([PAD * 2 + DW, TITLE + PAD, PAD * 2 + DW * 2, TITLE + PAD + DH], outline=(50, 110, 160))

canvas.save(OUT)
print('saved', OUT, canvas.size)
