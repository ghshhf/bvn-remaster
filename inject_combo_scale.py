# -*- coding: utf-8 -*-
"""
连击数字递增反馈：连击数越高，HitsUI 数字越大。
纯显示层，不动战斗逻辑。原版 ≥2 连击才显示，这里只放大已有的数字。
"""
from pathlib import Path
import shutil

ALLSCRIPTS = Path(r"E:\xmanbian\games_local\bvn_official\FighterTester_allscripts\scripts\net\play5d\game\obvn")
FINAL = Path(r"E:\xmanbian\games_local\bvn_official\FighterTester_final_scripts\scripts\net\play5d\game\obvn")

SRC = ALLSCRIPTS / "ui" / "fight" / "HitsUI.as"
DST = FINAL / "ui" / "fight" / "HitsUI.as"

MARK = "// === 连击递增反馈 ==="

ANCHOR = """      public function show(param1:int) : void
      {
         _txtmc.number = param1;
         var _loc2_:Number = -_txtmc.width + 45;
"""

INJECT = """      public function show(param1:int) : void
      {
         _txtmc.number = param1;
""" + MARK + """
         if(param1 >= 12)
         {
            _txtmc.scaleX = 1.4; _txtmc.scaleY = 1.4;
         }
         else if(param1 >= 8)
         {
            _txtmc.scaleX = 1.25; _txtmc.scaleY = 1.25;
         }
         else if(param1 >= 4)
         {
            _txtmc.scaleX = 1.12; _txtmc.scaleY = 1.12;
         }
         else
         {
            _txtmc.scaleX = 1; _txtmc.scaleY = 1;
         }
         var _loc2_:Number = -_txtmc.width + 45;
"""


def main():
    DST.parent.mkdir(parents=True, exist_ok=True)
    if DST.exists():
        text = DST.read_text(encoding="utf-8")
        if MARK in text:
            print("[SKIP] HitsUI.as already patched")
            return
    else:
        text = SRC.read_text(encoding="utf-8")
        shutil.copy2(SRC, DST.with_suffix(DST.suffix + ".bak_combo"))

    if ANCHOR not in text:
        raise SystemExit("[FAIL] HitsUI.show anchor not found")
    new = text.replace(ANCHOR, INJECT, 1)
    if new == text:
        raise SystemExit("[FAIL] replace produced no change")
    DST.write_text(new, encoding="utf-8")
    print("[OK] injected combo scale into %s (+%d bytes)" % (DST, len(new) - len(text)))
    print("     scale: 4combo=1.12 8combo=1.25 12combo=1.4")


if __name__ == "__main__":
    main()
