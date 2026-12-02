# -*- coding: utf-8 -*-
"""给 8 个原创角色新增独立 face 位图槽 + SymbolClass 类名, 并改 fighter.xml 指向.

根治"原创角色借用原版角色头像槽 -> 两套脚本互相覆盖"的回归 bug.

输入: face.swf 导出的 XML (face_current.xml)
输出: 新 XML -> ffdec xml2swf -> 新 face.swf
      fighter.xml 里 8 个原创角色的 face cls 改指向新类名
"""
import io, re, sys
from pathlib import Path
from PIL import Image

G = Path(r"E:\xmanbian\games_local")
WORK = G / "face_hd_work"
XML = WORK / "face_current.xml"
OUTXML = WORK / "face_oc.xml"
FIGHTER = G / "bvn_patched_game" / "assets" / "config" / "fighter.xml"
ASSETS = G / "bvn_oc_assets"

# id -> (中文目录, 原版承载 cls 前缀, 源图根)
CHARS = [
    ("canglei",  "苍雷剑士", "ichigo",  "named"),
    ("yanwu",    "焰武者",   "naruto",  "named"),
    ("yueling",  "月灵",     "byakuya", "named"),
    ("anaying",  "暗影忍",   "sasuke",  "named"),
    ("fengren",  "风刃",     "madara",  "named"),
    ("raijin",   "雷影使",   "kakashi", "raw"),
    ("bingning", "冰凝霜",   "rukia",   "raw"),
    ("lieyang",  "烈阳拳",   "lee",     "raw"),
]
SPECS = [("",   (50,48)), ("_b",(246,62)), ("_m",(102,64)), ("_w",(300,250))]
START_CHID = 267


def src_path(cid, cn, kind, suf):
    if kind == "named":
        return ASSETS / cn / "face" / (cid+suf+".png")
    return ASSETS / "RAW_OC_FACE" / cid / (cid+suf+".png")


def jpeg_hex(im, size):
    im = Image.open(im).convert("RGB") if isinstance(im,(str,Path)) else im.convert("RGB")
    if im.size != size:
        im = im.resize(size, Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=92, subsampling=0)
    return buf.getvalue().hex()


def main():
    s = XML.read_text(encoding="utf-8")

    # 1) 构建 32 个新 DefineBitsTag + SymbolClass 映射
    new_tags = []
    sc_chids = []
    sc_names = []
    chid = START_CHID
    for cid, cn, host, kind in CHARS:
        for suf, size in SPECS:
            p = src_path(cid, cn, kind, suf)
            if not p.exists():
                print("[FAIL] missing src", p); return 2
            hx = jpeg_hex(p, size)
            clsname = cid + suf
            tag = ('<item type="DefineBitsTag" characterID="%d" forceWriteAsLong="true" '
                   'jpegData="%s"/>' % (chid, hx))
            new_tags.append(tag)
            sc_chids.append(chid)
            sc_names.append(clsname)
            chid += 1
        print("[OK] %-10s %s -> chid %d-%d" % (cid, cn, chid-4, chid-1))

    # 2) 插入新位图 tag: 放在最后一个 DefineBits 之后
    all_def = list(re.finditer(r'<item type="DefineBits[^"]*"[^>]*characterID="\d+"[^>]*/>', s))
    if not all_def:
        print("[FAIL] no DefineBits tags"); return 2
    pos = all_def[-1].end()
    s = s[:pos] + "\n" + "\n".join(new_tags) + s[pos:]
    print("[XML] inserted %d DefineBitsTag at offset %d" % (len(new_tags), pos))

    # 3) SymbolClass: 在 <tags> 段末追加 chid, 在 <names> 段末追加类名
    m = re.search(r'(<item type="SymbolClassTag"[^>]*>)(.*?)(</item>)\s*<item type="ShowFrameTag"',
                  s, re.S)
    if not m:
        print("[FAIL] SymbolClass block not found"); return 2
    blk = m.group(2)
    # tags 段: <tags>X\n<item>266</item>...\n</tags>
    mt = re.search(r'(<tags>\s*)(.*?)(\s*</tags>)', blk, re.S)
    mn = re.search(r'(<names>\s*)(.*?)(\s*</names>)', blk, re.S)
    if not mt or not mn:
        print("[FAIL] tags/names not found in SymbolClass"); return 2
    new_t = "\n".join("<item>%d</item>" % c for c in sc_chids)
    new_n = "\n".join("<item>%s</item>" % n for n in sc_names)
    blk2 = blk[:mt.start(2)] + mt.group(2) + "\n" + new_t + blk[mt.end(2):]
    # names 位置在 blk2 里重新定位
    mn2 = re.search(r'(<names>\s*)(.*?)(\s*</names>)', blk2, re.S)
    blk2 = blk2[:mn2.start(2)] + mn2.group(2) + "\n" + new_n + blk2[mn2.end(2):]
    s = s[:m.start(2)] + blk2 + s[m.end(2):]
    print("[XML] SymbolClass += %d chids/names" % len(sc_chids))

    OUTXML.write_text(s, encoding="utf-8")
    print("[XML] wrote", OUTXML, OUTXML.stat().st_size, "bytes")

    # 4) 改 fighter.xml: 8 个原创角色的 face 四件套指向新类名
    f = FIGHTER.read_text(encoding="utf-8", errors="replace")
    changed = 0
    for cid, cn, host, kind in CHARS:
        # 精确匹配该角色节点内的 face 标签
        pat = re.compile(r'(<fighter id="%s"[^>]*>\s*<file[^>]*/>\s*)<face[^>]*/>' % re.escape(cid))
        rep = (r'\1<face cls="%s" big_cls="%s_b" bar_cls="%s_m" win_cls="%s_w"/>' %
               (cid, cid, cid, cid))
        f2, n = pat.subn(rep, f)
        if n == 1:
            f = f2; changed += 1
            print("[FIGHTER] %s -> face cls=%s" % (cid, cid))
        else:
            print("[FIGHTER FAIL] %s matched %d" % (cid, n))
    if changed != 8:
        print("[FAIL] only %d/8 fighter nodes changed, abort fighter write" % changed)
    else:
        FIGHTER.write_text(f, encoding="utf-8")
        print("[FIGHTER] wrote", FIGHTER)

    return 0 if changed == 8 else 2


if __name__ == "__main__":
    sys.exit(main())
