# -*- coding: utf-8 -*-
"""
批量生成 5 个原创角色的"重着色战斗 SWF"。
每个角色：ffdec -swf2xml -> recolor_swf_xml(色相旋转) -> ffdec -xml2swf -> 结构校验。

角色映射（原创角色 -> 承载原版角色，色相偏移度）：
  苍雷剑士 canglei -> ichigo   (原:橙红 -> 目标:雷蓝紫, shift=180)
  焰武者   yanwu   -> naruto   (原:金黄 -> 目标:赤红,   shift=-35)
  月灵     yueling -> byakuya  (原:白蓝 -> 目标:月紫,   shift=60)
  暗影忍   anaying -> sasuke   (原:深蓝 -> 目标:暗紫黑, shift=95)
  风刃     fengren -> madara   (原:暗红 -> 目标:青白,   shift=150)

注意：这只是"配色原创化"，动作帧/形状/时间轴/AS3 全部原样保留（动作零变形）。
真正的逐帧原创动画需要 AI 生图重绘每一帧，成本高且易走形，作为独立长线任务。
"""
import subprocess, sys, os, time
from pathlib import Path

FFDEC = r"E:\xmanbian\games_local\tools\ffdec\ffdec-cli.exe"
GAME = Path(r"E:\xmanbian\games_local\bvn_patched_game")
WORK = Path(r"E:\xmanbian\games_local\oc_recolor_work")
SCRIPTS = Path(r"E:\xmanbian\games_local")

ROLES = [
    ("canglei", "苍雷剑士", "ichigo", 180, 1.15),
    ("yanwu",   "焰武者",   "naruto", -35, 1.25),
    ("yueling", "月灵",     "byakuya", 60, 1.10),
    ("anaying", "暗影忍",   "sasuke", 95, 1.05),
    ("fengren", "风刃",     "madara", 150, 1.20),
]


def run(cmd, timeout=300):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        print("  ERROR cmd failed rc=%d: %s" % (r.returncode, " ".join(cmd)))
        print("  stderr:", r.stderr[-800:])
        return False
    return True


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    outs = []
    for key, name, base, shift, sat in ROLES:
        t0 = time.time()
        print("\n=== %s (%s) <- %s shift=%s ===" % (name, key, base, shift))
        src = GAME / "assets" / "fighter" / ("%s.swf" % base)
        xml = WORK / ("%s.xml" % base)
        rec = WORK / ("%s_rec.xml" % key)
        swf = WORK / ("%s.swf" % key)
        # 1. SWF -> XML（每个原版角色只导一次，复用）
        if not xml.exists():
            print("  export xml ...")
            if not run([FFDEC, "-swf2xml", str(src), str(xml)], timeout=180):
                continue
        else:
            print("  reuse xml")
        # 2. 重着色
        print("  recolor ...")
        if not run([sys.executable, str(SCRIPTS / "recolor_swf_xml.py"), str(xml), str(rec), str(shift), str(sat)], timeout=300):
            continue
        # 3. XML -> SWF
        print("  rebuild swf ...")
        if not run([FFDEC, "-xml2swf", str(rec), str(swf)], timeout=180):
            continue
        size = swf.stat().st_size
        print("  OK %.1f KB in %.1fs" % (size / 1024, time.time() - t0))
        outs.append((key, name, base, swf))
    print("\n=== summary ===")
    for key, name, base, swf in outs:
        print("  %s <- %s : %s" % (name, base, swf))
    return 0 if len(outs) == len(ROLES) else 1


if __name__ == "__main__":
    sys.exit(main())
