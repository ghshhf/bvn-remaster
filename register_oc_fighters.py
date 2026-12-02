# -*- coding: utf-8 -*-
"""
把 5 个重着色原创角色注册进游戏配置，使它们在选人界面/角色 id 输入里独立可选。

- fighter.xml: 新增 5 个 <fighter>，file 指向独立 SWF，face 复用已替换为原创头像的槽位类名
- select.xml : 新增一行 <row> 放 5 个原创角色
- 复制重着色 SWF 到 assets/fighter/<key>.swf

可重复执行（先移除同名旧条目再插入）。
"""
import shutil, re
from pathlib import Path

GAME = Path(r"E:\xmanbian\games_local\bvn_patched_game")
WORK = Path(r"E:\xmanbian\games_local\oc_recolor_work")

# key, 名字, 承载原版(用于face槽位类名), comic_type, bgm
ROLES = [
    ("canglei", "苍雷剑士", "ichigo", "0", "bleach_boss.mp3"),
    ("yanwu",   "焰武者",   "naruto", "1", "naruto_boss.mp3"),
    ("yueling", "月灵",     "byakuya","0", "bleach.mp3"),
    ("anaying", "暗影忍",   "sasuke", "1", "naruto_boss.mp3"),
    ("fengren", "风刃",     "madara", "1", "naruto_boss.mp3"),
]
SAY = {
    "canglei": "雷鸣划破长夜，此剑只为守护而挥。",
    "yanwu":   "烈焰焚尽一切阻碍，这是我的道。",
    "yueling": "月色如水，静观世间沉浮。",
    "anaying": "影随形动，暗处才是我的归处。",
    "fengren": "风起无形，刃过无声。",
}


def register_fighter_xml():
    p = GAME / "assets" / "config" / "fighter.xml"
    s = p.read_text(encoding="utf-8")
    # 先移除旧的原创条目（幂等）
    for key, *_ in ROLES:
        s = re.sub(r'<fighter id="%s".*?</fighter>' % key, "", s)
    add = []
    for key, name, base, comic, bgm in ROLES:
        face = base
        add.append(
            '<fighter id="%s" name="%s" comic_type="%s">'
            '<file url="assets/fighter/%s.swf" startFrame="1"/>'
            '<face cls="%s" big_cls="%s_b" bar_cls="%s_m" win_cls="%s_w"/>'
            '<says><say_item>%s</say_item></says>'
            '<bgm url="assets/bgm/%s" rate="80"/>'
            '</fighter>' % (key, name, comic, key, face, face, face, face, SAY[key], bgm)
        )
    s = s.replace("</fighter_config>", "".join(add) + "</fighter_config>")
    p.write_text(s, encoding="utf-8")
    print("fighter.xml: +%d fighters" % len(add))


def register_select_xml():
    p = GAME / "assets" / "config" / "select.xml"
    s = p.read_text(encoding="utf-8")
    # 移除旧的原创 row（含 data-oc 标记）
    s = re.sub(r'<row data-oc="1">.*?</row>', "", s)
    items = "".join('<item>%s</item>' % key for key, *_ in ROLES)
    row = '<row data-oc="1">%s</row>' % items
    if "</char_list>" not in s:
        raise SystemExit("select.xml no </char_list>")
    s = s.replace("</char_list>", row + "</char_list>")
    p.write_text(s, encoding="utf-8")
    print("select.xml: +1 row (5 OC)")


def copy_swfs():
    for key, *_ in ROLES:
        src = WORK / ("%s.swf" % key)
        if not src.exists():
            raise SystemExit("missing SWF: %s" % src)
        dst = GAME / "assets" / "fighter" / ("%s.swf" % key)
        shutil.copy2(src, dst)
        print("  %s.swf %.1fKB" % (key, dst.stat().st_size / 1024))


if __name__ == "__main__":
    copy_swfs()
    register_fighter_xml()
    register_select_xml()
    print("done")
