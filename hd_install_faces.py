# -*- coding: utf-8 -*-
"""高清头像一键装配：源图 -> 游戏四件套 -> face.swf 重建 -> 部署。

前置：hd_portrait_batch.py 已生成 raw_hd/<id>_head.png + _full.png
流程：
  1. hd_face_rebuild.py  生成四件套 + hd_gallery 高清立绘集
  2. ffdec -swf2xml  face.swf -> face.xml
  3. a2_face_replace.py face.xml face_map_all5.json -> face_hd.xml
  4. ffdec -xml2swf  face_hd.xml -> face_hd.swf
  5. inspect 校验 + 部署到 bvn_patched_game/assets/face.swf
"""
import subprocess, sys, time, shutil
from pathlib import Path

G = Path(r"E:\xmanbian\games_local")
GAME = G / "bvn_patched_game"
WORK = G / "face_hd_work"
WORK.mkdir(exist_ok=True)
FFDEC = G / "tools" / "ffdec" / "ffdec-cli.exe"


def run(cmd, timeout=300):
    print("[RUN] %s" % " ".join(map(str, cmd)), flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    out = (r.stdout + r.stderr).strip()
    if out:
        print(out[-500:], flush=True)
    if r.returncode != 0:
        print("[WARN] rc=%d" % r.returncode, flush=True)
    return r.returncode == 0


def main():
    # 1. 装配四件套 + 图集
    if not run([sys.executable, str(G / "hd_face_rebuild.py")], timeout=120):
        print("[FAIL] rebuild", flush=True)
        return 1

    # 2. 导出 face.xml
    face = GAME / "assets" / "face.swf"
    face_xml = WORK / "face.xml"
    if not face_xml.exists():
        if not run([str(FFDEC), "-swf2xml", str(face), str(face_xml)], timeout=180):
            print("[FAIL] swf2xml", flush=True)
            return 1

    # 3. 替换位图
    face_hd_xml = WORK / "face_hd.xml"
    if not run([sys.executable, str(G / "a2_face_replace.py"), str(face_xml),
                str(G / "face_map_all5.json"), str(face_hd_xml)], timeout=180):
        print("[FAIL] replace", flush=True)
        return 1

    # 4. 打包
    face_hd_swf = WORK / "face_hd.swf"
    if not run([str(FFDEC), "-xml2swf", str(face_hd_xml), str(face_hd_swf)], timeout=180):
        print("[FAIL] xml2swf", flush=True)
        return 1
    if not face_hd_swf.exists() or face_hd_swf.stat().st_size < 500000:
        print("[FAIL] output too small", flush=True)
        return 1

    # 5. 校验 + 部署
    run([sys.executable, str(G / "inspect_swf.py"), str(face), str(face_hd_swf)], timeout=60)
    shutil.copy2(face_hd_swf, face)
    print("[DONE] face.swf upgraded: %d -> %d bytes" %
          ((GAME / "assets" / "face.swf").stat().st_size, face_hd_swf.stat().st_size), flush=True)
    print("[GALLERY] %s" % (G / "bvn_oc_assets" / "hd_gallery"), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
