# -*- coding: utf-8 -*-
"""从 face.xml 找出原版角色头像类名 -> characterID 映射。

SymbolClass 里每个 <Tag> 有 characterID + name（如 ichigo_w）。
据此可定位任意角色的四件套 chid，供高清替换用。
"""
import re, sys

XML = r"E:\xmanbian\games_local\face_hd_work\face.xml"
s = open(XML, encoding="utf-8").read()

m = re.search(r'<item type="SymbolClassTag".*?</item>', s, re.S)
if not m:
    print("no SymbolClassTag")
    sys.exit(1)
blk = m.group(0)

import xml.etree.ElementTree as ET
root = ET.parse(XML).getroot()
pairs = []
for tag in root.iter():
    if tag.get("type") == "SymbolClassTag":
        tags = [x.text for x in tag.find("tags")]
        names = [x.text for x in tag.find("names")]
        pairs = list(zip(tags, names))
        break

want = sys.argv[1:] or ["ichigo", "naruto", "sasuke", "byakuya", "madara", "kakashi",
                        "canglei", "yanwu", "yueling", "anaying", "fengren",
                        "raijin", "bingning", "lieyang"]
print("total symbols:", len(pairs))
for cid, name in sorted(pairs, key=lambda x: int(x[0])):
    if any(w.lower() in name.lower() for w in want):
        print("%5s  %s" % (cid, name))
