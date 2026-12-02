#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对中文化招式表做 4 倍超分后回采到原尺寸 800x600（提升锐度、去 JPEG 噪点），
再写回主 SWF 的 DefineBitsJPEG2Tag(characterID=17)。尺寸不变，零布局风险。"""
import os, re, sys, shutil, subprocess, io
from PIL import Image

sys.path.insert(0, r'E:\xmanbian\games_local\_sr_work')
from run_sr import load_model, upscale

SR_WORK = r'E:\xmanbian\games_local\_sr_work'
JAR = r'E:\xmanbian\games_local\tools\ffdec\ffdec-cli.jar'
SWF = r'E:\xmanbian\games_local\bvn_patched_game\FighterTester.swf'
SRC = os.path.join(SR_WORK, 'movelist_cn.png')          # 中文招式表（800x600）
OUT_IMG = os.path.join(SR_WORK, 'movelist_cn_hd.png')
OUT_SWF = os.path.join(SR_WORK, 'FighterTester_cnhd.swf')


def main():
    if not os.path.exists(OUT_IMG):
        net = load_model()
        im = Image.open(SRC)
        big = upscale(net, im)
        print('upscaled ->', big.size, flush=True)
        big.resize((800, 600), Image.LANCZOS).save(OUT_IMG)
        print('saved', OUT_IMG, os.path.getsize(OUT_IMG), flush=True)
    if '--install' in sys.argv:
        work = os.path.join(SR_WORK, 'cnhd_work')
        os.makedirs(work, exist_ok=True)
        xml = os.path.join(work, 'main.xml')
        if not os.path.exists(xml):
            subprocess.run(['java', '-jar', JAR, '-swf2xml', SWF, xml],
                           capture_output=True, text=True, timeout=900)
        s = open(xml, encoding='utf-8').read()
        m = re.search(r'<item type="DefineBitsJPEG2Tag"[^>]*characterID="17"[^>]*>', s, re.S)
        if not m:
            print('TAG_NOT_FOUND', flush=True); return
        tag = m.group(0)
        buf = io.BytesIO()
        Image.open(OUT_IMG).convert('RGB').save(buf, 'JPEG', quality=95, subsampling=0)
        hexd = buf.getvalue().hex()
        nt = re.sub(r'imageData="[0-9a-fA-F]*"', lambda _: 'imageData="' + hexd + '"', tag, count=1)
        s2 = s[:m.start()] + nt + s[m.end():]
        nx = os.path.join(work, 'main.new.xml')
        open(nx, 'w', encoding='utf-8').write(s2)
        r = subprocess.run(['java', '-jar', JAR, '-xml2swf', nx, OUT_SWF],
                           capture_output=True, text=True, timeout=900)
        ok = os.path.exists(OUT_SWF)
        print('XML2SWF', 'OK' if ok else 'FAIL', '' if ok else r.stdout[-300:], flush=True)
        if ok:
            bak = os.path.join(SR_WORK, 'hd_backup')
            os.makedirs(bak, exist_ok=True)
            if not os.path.exists(os.path.join(bak, 'FighterTester_before_sr.swf')):
                shutil.copy2(SWF, os.path.join(bak, 'FighterTester_before_sr.swf'))
            shutil.copy2(OUT_SWF, SWF)
            print('INSTALLED', os.path.getsize(SWF), flush=True)


if __name__ == '__main__':
    main()
