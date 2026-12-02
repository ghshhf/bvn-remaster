#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""招式表中文化 v3：精确覆盖英文浮雕字，保留原图已有的中文小字。"""
import os
from PIL import Image, ImageDraw, ImageFont

d = r'E:\xmanbian\games_local\_sr_work\ui_export\main_img'
f = [x for x in os.listdir(d) if x.lower().endswith('.jpg')][0]
SRC = os.path.join(d, f)
OUT = r'E:\xmanbian\games_local\_sr_work\movelist_cn.png'

img = Image.open(SRC).convert('RGB')
dr = ImageDraw.Draw(img)
BG = (56, 56, 56)          # 格子深灰背景
TITLE = (125, 126, 131)    # 标题栏灰

def cov(x, y, w, h, color=BG):
    dr.rectangle([x, y, x+w, y+h], fill=color)

# ---- 标题栏：覆盖 MOVE LIST（x=8..180, y=2..40），中文"曲招表"保留在 x≈185 ----
cov(4, 1, 180, 42, TITLE)
ft = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 26)
dr.text((12, 6), '招式表', font=ft, fill=(30, 110, 220))

# ---- 列标题英文浮雕字（保留右侧原中文小字）----
# 每格英文约 x=8..170, 高度 y≈50..88；中文小字在 x≈185+
# 三行 y 起点：48, 198, 348
for y0 in (48, 198, 348):
    for x0 in (8, 258, 518):
        cov(x0-2, y0-2, 168, 42, BG)

# 在覆盖区重写中文（大号），风格接近原浮雕
fc = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 30)
labels = [
    (48,  ['攻击', '技能 2', '技能 3']),
    (198, ['技能 1', '技能 4', '技能 5']),
    (348, ['必杀 1', '必杀 2', '必杀 3']),
]
for y0, row in labels:
    for x0, txt in zip((8, 258, 518), row):
        col = (235, 205, 255) if '必杀' in txt else (220, 220, 220)
        dr.text((x0, y0-2), txt, font=fc, fill=col)

# ---- 按钮下方英文 ATTACK/SKILL/SP SKILL（y≈166/316/466, 高约 20px）----
fb = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 14)
for base_y, txt in ((166, '攻击'), (316, '技能'), (466, '必杀')):
    for x0 in (146, 416, 686):
        cov(x0-4, base_y-4, 92, 24, BG)   # 覆盖整段英文（SP SKILL 最宽）
        dr.text((x0+2, base_y), txt, font=fb, fill=(245, 245, 245))

img.save(OUT)
print('saved', OUT)
