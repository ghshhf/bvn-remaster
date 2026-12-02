# -*- coding: utf-8 -*-
"""再新增 3 个原创角色（重着色 + 注册）。

承载角色选原版里动作有特色、SWF 体积适中的：
  雷影使 raijin  <- kakashi (雷切/影分身，快攻)
  冰凝霜 bingning<- rukia   (冰雪斩击，远程)
  烈阳拳 lieyang <- lee     (八门/体术，高速连打)

头像槽位：复用原版承载角色（不改 face.swf），战斗形象靠重着色区分。
如后续给 face.swf 追加独立头像槽位，改成新 cls 即可。
"""
import subprocess, sys, time, re, shutil
from pathlib import Path

FFDEC = r"E:\xmanbian\games_local\tools\ffdec\ffdec-cli.exe"
GAME = Path(r"E:\xmanbian\games_local\bvn_patched_game")
WORK = Path(r"E:\xmanbian\games_local\oc_recolor_work2")
WORK.mkdir(exist_ok=True)
RECOLOR = Path(r"E:\xmanbian\games_local\recolor_swf_xml.py")
INSPECT = Path(r"E:\xmanbian\games_local\inspect_swf.py")

# key, 名字, 承载原版, 色相偏移, 饱和度倍率, 头像槽位(原版承载), 台词
ROLES = [
    ("raijin",   "雷影使", "kakashi", 205, 1.30, "kakashi", "雷光所至，影亦遁形。"),
    ("bingning", "冰凝霜", "rukia",   165, 1.15, "rukia",   "霜落无声，寒意入骨。"),
    ("lieyang",  "烈阳拳", "lee",     -50, 1.35, "lee",     "拳出如日，势不可挡！"),
]


def run(cmd, timeout=300):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        print("[ERR] %s\n%s" % (" ".join(map(str, cmd)), (r.stdout + r.stderr)[-600:]), flush=True)
        return False
    return True


def recolor(key, name, base, shift, sat):
    src = GAME / "assets" / "fighter" / (base + ".swf")
    xml = WORK / (key + ".xml")
    out_xml = WORK / (key + "_colored.xml")
    out_swf = WORK / (key + ".swf")
    if out_swf.exists() and out_swf.stat().st_size > 100000:
        print("[SKIP] %s already recolored" % key, flush=True)
        return True
    t0 = time.time()
    print("[RECOLOR] %s <- %s shift=%s ..." % (key, base, shift), flush=True)
    if not run([FFDEC, "-swf2xml", str(src), str(xml)], timeout=180):
        return False
    if not run([sys.executable, str(RECOLOR), str(xml), str(out_xml), str(shift), str(sat)], timeout=180):
        return False
    if not run([FFDEC, "-xml2swf", str(out_xml), str(out_swf)], timeout=180):
        return False
    print("[OK] %s %.1fs %.1fKB" % (key, time.time()-t0, out_swf.stat().st_size/1024), flush=True)
    return True


def register():
    # fighter.xml
    p = GAME / "assets" / "config" / "fighter.xml"
    s = p.read_text(encoding="utf-8")
    for key, *_ in ROLES:
        s = re.sub(r'<fighter id="%s".*?</fighter>' % key, "", s)
    add = []
    for key, name, base, shift, sat, face, say in ROLES:
        add.append(
            '<fighter id="%s" name="%s" comic_type="1">'
            '<file url="assets/fighter/%s.swf" startFrame="1"/>'
            '<face cls="%s" big_cls="%s_b" bar_cls="%s_m" win_cls="%s_w"/>'
            '<says><say_item>%s</say_item></says>'
            '<bgm url="assets/bgm/naruto_boss.mp3" rate="80"/>'
            '</fighter>' % (key, name, key, face, face, face, face, say)
        )
    s = s.replace("</fighter_config>", "".join(add) + "</fighter_config>")
    p.write_text(s, encoding="utf-8")
    print("[OK] fighter.xml +%d" % len(add), flush=True)

    # select.xml
    p2 = GAME / "assets" / "config" / "select.xml"
    s2 = p2.read_text(encoding="utf-8")
    s2 = re.sub(r'<row data-oc2="1">.*?</row>', "", s2)
    items = "".join('<item>%s</item>' % r[0] for r in ROLES)
    s2 = s2.replace("</char_list>", '<row data-oc2="1">%s</row></char_list>' % items)
    p2.write_text(s2, encoding="utf-8")
    print("[OK] select.xml +1 row", flush=True)

    # copy SWFs
    for key, *_ in ROLES:
        shutil.copy2(WORK / (key + ".swf"), GAME / "assets" / "fighter" / (key + ".swf"))
    print("[OK] 3 SWFs deployed", flush=True)


def patch_stats():
    """把新角色属性也加进 FighterCtrler 差异化表。"""
    p = Path(r"E:\xmanbian\games_local\bvn_official\FighterTester_final_scripts\scripts\net\play5d\game\obvn\fighter\ctrler\FighterCtrler.as")
    s = p.read_text(encoding="utf-8")
    if '_sid == "raijin"' in s:
        print("[SKIP] stats already patched", flush=True)
        return
    anchor = '''               else if(_sid == "fengren")
               {
                  this.hp = 980; this.speed = 7.6; this.attackRate = 1.05;
               }
'''
    add = anchor + '''               else if(_sid == "raijin")
               {
                  this.hp = 1000; this.speed = 7.0; this.attackRate = 1.10;
               }
               else if(_sid == "bingning")
               {
                  this.hp = 940; this.speed = 6.8; this.attackRate = 1.02;
               }
               else if(_sid == "lieyang")
               {
                  this.hp = 1100; this.speed = 7.4; this.attackRate = 1.15;
               }
'''
    if anchor not in s:
        print("[WARN] stats anchor not found, skip", flush=True)
        return
    p.write_text(s.replace(anchor, add, 1), encoding="utf-8")
    print("[OK] 3 new stats added", flush=True)


if __name__ == "__main__":
    ok = 0
    for r in ROLES:
        if recolor(r[0], r[1], r[2], r[3], r[4]):
            ok += 1
    print("[RECOLOR] %d/%d done" % (ok, len(ROLES)), flush=True)
    if ok == len(ROLES):
        register()
        patch_stats()
    print("[ALL-DONE]", flush=True)
