# -*- coding: utf-8 -*-
"""从每个地图SWF的XML读背景层chid=1尺寸。快速版:只读tag属性。"""
import os, re, subprocess
JAR = r"E:\xmanbian\games_local\tools\ffdec\ffdec-cli.jar"
MAP = r"E:\xmanbian\games_local\bvn_patched_game\assets\map"
WORK = r"E:\xmanbian\games_local\_hd_bg_work"
os.makedirs(WORK, exist_ok=True)
for sid in sorted(f[:-4] for f in os.listdir(MAP) if f.endswith('.swf')):
    swf=os.path.join(MAP,sid+'.swf')
    xml=os.path.join(WORK,'sz_'+sid+'.xml')
    subprocess.run(["java","-jar",JAR,"-swf2xml",swf,xml],capture_output=True,text=True,timeout=90)
    if not os.path.exists(xml):
        print(sid,'NOXML'); continue
    s=open(xml,encoding='utf-8').read()
    m=re.search(r'<item type="(DefineBitsLossless2?|DefineBits)Tag"[^>]*characterID="1"[^>]*>',s)
    if not m:
        print(sid,'NO_BG_CHID1'); continue
    tag=m.group(0); typ=re.search(r'type="([^"]+)"',tag).group(1)
    w=re.search(r'bitmapWidth="(\d+)"',tag); h=re.search(r'bitmapHeight="(\d+)"',tag)
    if w and h:
        print("%-16s %-24s %sx%s" % (sid,typ,w.group(1),h.group(1)))
    else:
        # JPEG: 解 SOF
        jpg=re.search(r'jpegData="([0-9a-fA-F]+)"',tag)
        print("%-16s %-24s JPEG(%dhex)" % (sid,typ,len(jpg.group(1)) if jpg else 0))
