# -*- coding: utf-8 -*-
"""从地图 SWF 的 XML 直接解压位图数据为 PNG, 看清每层画了什么。
用法: py extract_map_bitmap.py GenSe
"""
import os, sys, re, zlib, subprocess
from PIL import Image

JAR = r"E:\xmanbian\games_local\tools\ffdec\ffdec-cli.jar"
MAP = r"E:\xmanbian\games_local\bvn_patched_game\assets\map"
WORK = r"E:\xmanbian\games_local\_hd_bg_work"
BACKUP = r"E:\xmanbian\games_local\_hd_bg_backup"

def get_attr(tag, name):
    m = re.search(r'\b'+name+r'="([^"]*)"', tag)
    return m.group(1) if m else None

def main():
    sid = sys.argv[1]
    # 优先用原始备份的 XML, 避免已替换的干扰
    swf = os.path.join(MAP, sid+'.swf')
    xml = os.path.join(WORK, sid+'_view.xml')
    subprocess.run(["java","-jar",JAR,"-swf2xml",swf,xml],capture_output=True,text=True,timeout=180)
    s = open(xml,encoding='utf-8').read()
    for m in re.finditer(r'<item type="(DefineBitsLossless2?|DefineBits)Tag"[^>]*>', s):
        tag = m.group(0); typ = get_attr(tag,'type')
        chid = get_attr(tag,'characterID')
        if typ == 'DefineBitsTag':
            import io
            jpg = bytes.fromhex(get_attr(tag,'jpegData'))
            im = Image.open(io.BytesIO(jpg))
            out = os.path.join(WORK, sid+'_chid'+chid+'.jpg')
            im.convert('RGB').save(out)
            print('chid',chid,'JPEG',im.size,'->',out)
        else:
            fmt = int(get_attr(tag,'bitmapFormat') or '5')
            w = int(get_attr(tag,'bitmapWidth')); h = int(get_attr(tag,'bitmapHeight'))
            raw = zlib.decompress(bytes.fromhex(re.search(r'zlibBitmapData="([0-9a-fA-F]+)"',tag).group(1)))
            if fmt == 5 and typ == 'DefineBitsLossless2Tag':
                # ARGB
                im = Image.new('RGBA',(w,h))
                px = im.load()
                for y in range(h):
                    for x in range(w):
                        i=(y*w+x)*4; a,r,g,b=raw[i],raw[i+1],raw[i+2],raw[i+3]
                        px[x,y]=(r,g,b,a)
                out = os.path.join(WORK, sid+'_chid'+chid+'.png')
                im.save(out)
                print('chid',chid,'Lossless2 ARGB',(w,h),'->',out)
            else:
                # LosslessTag(非2) fmt5 = RGB(BGR)
                if fmt==5:
                    im = Image.new('RGB',(w,h)); px=im.load()
                    for y in range(h):
                        for x in range(w):
                            i=(y*w+x)*3; b,g,r=raw[i],raw[i+1],raw[i+2]
                            px[x,y]=(r,g,b)
                    out = os.path.join(WORK, sid+'_chid'+chid+'.png')
                    im.save(out)
                    print('chid',chid,'Lossless RGB',(w,h),'->',out)

if __name__=='__main__':
    main()
