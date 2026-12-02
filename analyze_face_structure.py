# -*- coding: utf-8 -*-
"""分析 face.xml 结构：标签类型分布、SymbolClass、Sprite 内 PlaceObject 与位图尺寸。"""
import re
from collections import Counter

XML = r"E:\xmanbian\games_local\face_hd_work\face.xml"
s = open(XML, encoding="utf-8").read()

# 标签类型分布
types = Counter(re.findall(r'<item type="(\w+)"', s))
print("=== tag types ===")
for k, v in types.most_common():
    print(f"{k:32s} {v}")

# 位图尺寸（JPEG SOF）
def jpeg_dims(hexstr):
    b = bytes.fromhex(hexstr)
    i = 2
    while i < len(b) - 9:
        if b[i] != 0xFF:
            i += 1
            continue
        m = b[i+1]
        if m in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(b[i+7:i+9], "big"), int.from_bytes(b[i+5:i+7], "big")
        if m in (0xD8, 0xD9) or 0xD0 <= m <= 0xD7:
            i += 2
            continue
        ln = int.from_bytes(b[i+2:i+4], "big")
        i += 2 + ln
    return None

print("\n=== bitmaps (DefineBitsTag) ===")
for m in re.finditer(r'<item type="DefineBitsTag"[^>]*characterID="(\d+)"[^>]*jpegData="([0-9a-fA-F]+)"', s):
    cid, d = m.group(1), m.group(2)
    print(f"chid={cid:4s} dims={jpeg_dims(d)}")

# SymbolClass
print("\n=== SymbolClass ===")
for m in re.finditer(r'<item type="SymbolClassTag".*?</item>', s, re.S):
    print(m.group(0)[:3000])

# Sprite 里的 PlaceObject
print("\n=== PlaceObject count ===")
print(Counter(re.findall(r'<item type="(PlaceObject\w*)"', s)))
