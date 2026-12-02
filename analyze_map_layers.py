# -*- coding: utf-8 -*-
"""分析每个地图SWF的图层结构: 哪个chid是可见的远景天空层。
用 ffdec -dumpSWF 解析 tag 顺序 + PlaceObject 的 nm 名字 + 位图尺寸。
"""
import os, subprocess, re

GAME = r"E:\xmanbian\games_local\bvn_patched_game"
MAP = os.path.join(GAME, "assets", "map")
JAR = r"E:\xmanbian\games_local\tools\ffdec\ffdec-cli.jar"

# 解析 DefineBits 尺寸的头字节
def bits_size(hexhead):
    try:
        b = bytes.fromhex(hexhead)
        # JPEG: SOF0 marker
        if b[:2] == b'\xff\xd8':
            i = 2
            while i < len(b)-9:
                if b[i] == 0xFF and b[i+1] in (0xC0,0xC1,0xC2):
                    h = int.from_bytes(b[i+5:i+7],'big'); w = int.from_bytes(b[i+7:i+9],'big')
                    return (w,h)
                if b[i] != 0xFF: i += 1; continue
                i += 2 + int.from_bytes(b[i+2:i+4],'big')
        # Lossless: chid(2) fmt(1) w(2) h(2)
        if len(b) >= 7:
            fmt = b[2]; w = int.from_bytes(b[3:5],'little'); h = int.from_bytes(b[5:7],'little')
            return (w,h)
    except Exception:
        pass
    return None

for sid in sorted(f[:-4] for f in os.listdir(MAP) if f.endswith('.swf')):
    swf = os.path.join(MAP, sid+'.swf')
    out = subprocess.run(["java","-jar",JAR,"-dumpSWF",swf],capture_output=True,text=True,timeout=90).stdout
    lines = out.splitlines()
    imgs = {}  # chid -> (type, size, headbytes)
    named = [] # (depth, name, chid)
    for ln in lines:
        m = re.search(r'DefineBits(\d*)\s*\(chid:\s*(\d+)\)', ln)
        if m:
            chid = int(m.group(2))
            hb = re.search(r'\)\s+([0-9a-f ]{20,})', ln)
            head = hb.group(1).replace(' ','')[:40] if hb else ''
            typ = 'JPEG' if 'DefineBits (' in ln or m.group(1)=='' else 'Lossless'+m.group(1)
            imgs[chid] = (typ, bits_size(head), head[:16])
        m2 = re.search(r'PlaceObject2 \(chid:\s*(\d+), dpt:\s*(\d+), nm:\s*"([^"]+)"', ln)
        if m2:
            named.append((int(m2.group(2)), m2.group(3), int(m2.group(1))))
    bg = [n for n in named if n[1] in ('bg','map','front')]
    print("===", sid, "===")
    for chid,(typ,sz,hb) in sorted(imgs.items()):
        print("   img chid=%d %s size=%s" % (chid, typ, sz))
    for dpt,name,chid in sorted(bg):
        print("   layer '%s' dpt=%d chid=%d" % (name,dpt,chid))
