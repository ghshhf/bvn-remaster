# -*- coding: utf-8 -*-
"""统计每个原创角色 SWF 位图里"近白/高亮"像素占比，定位白化。"""
import re, zlib, sys
from pathlib import Path

TAG_RE = re.compile(r'<item type="DefineBitsLossless2Tag"[^>]*characterID="(\d+)"[^>]*>')

def attr(tag, name):
    m = re.search(r'\b' + name + r'="([^"]*)"', tag)
    return m.group(1) if m else None

def audit(xml_path, label):
    s = open(xml_path, encoding='utf-8', errors='ignore').read()
    tags = list(TAG_RE.finditer(s))
    near_white = 0; opaque = 0; total = 0; pure_white = 0
    worst = []
    for m in tags:
        tag = m.group(0)
        fmt = int(attr(tag, 'bitmapFormat') or '5')
        hm = re.search(r'zlibBitmapData="([0-9a-fA-F]+)"', tag)
        if not hm: continue
        try: raw = zlib.decompress(bytes.fromhex(hm.group(1)))
        except Exception: continue
        w = int(attr(tag, 'bitmapWidth') or 0); h = int(attr(tag, 'bitmapHeight') or 0)
        cid = attr(tag, 'characterID')
        if fmt == 5:
            wh = 0; op = 0; n = len(raw)//4
            for i in range(n):
                a, r, g, b = raw[i*4:i*4+4]
                if a < 40: continue
                op += 1
                if min(r,g,b) > 200: wh += 1
                if min(r,g,b) > 245: pure_white += 1
            near_white += wh; opaque += op; total += n
            ratio = wh/max(1,op)
            if op > 500 and ratio > 0.5:
                worst.append((ratio, cid, w, h))
        elif fmt == 3:
            cts = int(attr(tag, 'bitmapColorTableSize') or 0)
            table = raw[: (cts+1)*4]
            for i in range(cts+1):
                a, r, g, b = table[i*4:i*4+4]
                if a < 40: continue
                if min(r,g,b) > 200: near_white += 1
            opaque += cts+1
    worst.sort(reverse=True)
    print('[%s] opaque=%d nearWhite(>200)=%d (%.1f%%) pureWhite=%d  worstFrames=%d' %
          (label, opaque, near_white, 100.0*near_white/max(1,opaque), pure_white, len(worst)))
    for ratio, cid, w, h in worst[:6]:
        print('   cid=%s %dx%d  nearWhite=%.0f%%' % (cid, w, h, ratio*100))

if __name__ == '__main__':
    CLI = r'E:\xmanbian\games_local\tools\ffdec\ffdec-cli.exe'
    import subprocess
    base = Path(r'E:\xmanbian\games_local\bvn_patched_game\assets\fighter')
    out = Path(r'E:\xmanbian\games_local\whiten_audit'); out.mkdir(exist_ok=True)
    for name in sys.argv[1:] or ['canglei','yanwu','yueling','anaying','fengren','raijin','bingning','lieyang']:
        swf = base / (name + '.swf')
        xml = out / (name + '.xml')
        if not xml.exists():
            subprocess.run([CLI, '-swf2xml', str(swf), str(xml)], capture_output=True)
        audit(str(xml), name)
