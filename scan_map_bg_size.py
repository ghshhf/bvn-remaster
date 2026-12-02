# -*- coding: utf-8 -*-
"""扫描每个地图SWF的背景层(chid=1)真实位图尺寸, 用于按真实比例生成AI图。"""
import os, re, subprocess
JAR = r"E:\xmanbian\games_local\tools\ffdec\ffdec-cli.jar"
MAP = r"E:\xmanbian\games_local\bvn_patched_game\assets\map"

def ga(tag,name):
    m=re.search(r'\b'+name+r'="([^"]*)"',tag)
    return m.group(1) if m else None

for sid in sorted(f[:-4] for f in os.listdir(MAP) if f.endswith('.swf')):
    swf=os.path.join(MAP,sid+'.swf')
    out=subprocess.run(["java","-jar",JAR,"-dumpSWF",swf],capture_output=True,text=True,timeout=90).stdout
    found=None
    for ln in out.splitlines():
        m=re.search(r'DefineBits(\d*)\s*\(chid:\s*1\)',ln)
        if m:
            typ=m.group(1)  # '' for JPEG, 'Lossless' for tag20
            if typ=='':
                # JPEG: 从 Hex 头解 SOF
                hb=re.search(r'\)\s+([0-9a-f ]{30,})',ln)
                if hb:
                    b=bytes.fromhex(hb.group(1).replace(' ','')[:80])
                    i=2
                    while i<len(b)-9:
                        if b[i]==0xFF and b[i+1] in (0xC0,0xC1,0xC2):
                            h=int.from_bytes(b[i+5:i+7],'big'); w=int.from_bytes(b[i+7:i+9],'big')
                            found=(w,h,'JPEG'); break
                        i+= 2+int.from_bytes(b[i+2:i+4],'big') if b[i]==0xFF else 1
            else:
                hb=re.search(r'\)\s+([0-9a-f ]{16,})',ln)
                if hb:
                    b=bytes.fromhex(hb.group(1).replace(' ','')[:16])
                    w=int.from_bytes(b[3:5],'little'); h=int.from_bytes(b[5:7],'little')
                    found=(w,h,'Lossless')
            break
    print("%-16s %s" % (sid, found))
