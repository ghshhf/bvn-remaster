# -*- coding: utf-8 -*-
"""
战斗手感强化：分级命中停顿 + 必杀/重击震屏
原版已有 freeze()/shake()，但触发保守；本脚本在 doHitEffect() 里按 HitVO 类型调强。
不动任何显示资源，纯 AS3 注入。
"""
from pathlib import Path
import shutil

ALLSCRIPTS = Path(r"E:\xmanbian\games_local\bvn_official\FighterTester_allscripts\scripts\net\play5d\game\obvn")
FINAL = Path(r"E:\xmanbian\games_local\bvn_official\FighterTester_final_scripts\scripts\net\play5d\game\obvn")

SRC = ALLSCRIPTS / "ctrler" / "EffectCtrler.as"
DST = FINAL / "ctrler" / "EffectCtrler.as"

MARK = "// === 手感强化：分级命中停顿"

ANCHOR = """         var _loc6_:EffectVO = _manager.getEffectVOByHitVO(param1);
         if(!_loc6_)
         {
            return;
         }
         var _loc5_:Number = param2.x + param2.width / 2;
"""

INJECT = """         var _loc6_:EffectVO = _manager.getEffectVOByHitVO(param1);
         if(!_loc6_)
         {
            return;
         }
""" + MARK + """ ===
         try
         {
            var _hdFreeze:int = 90;
            var _hdShakeX:Number = 0;
            var _hdShakeY:Number = 0;
            var _hdShakeTime:int = 0;
            if(param1.isCatch())
            {
               _hdFreeze = 420;
               _hdShakeY = 4;
               _hdShakeTime = 240;
            }
            else if(param1.isBisha())
            {
               _hdFreeze = 560;
               _hdShakeX = 7;
               _hdShakeY = 5;
               _hdShakeTime = 360;
            }
            else if(param1.hitType > 1 || param1.powerRate > 1.2)
            {
               _hdFreeze = 320;
               _hdShakeY = 3;
               _hdShakeTime = 180;
            }
            if(_hdFreeze > _loc6_.freeze)
            {
               _loc6_.freeze = _hdFreeze;
            }
            if(_hdShakeTime > 0)
            {
               if(!_loc6_.shake)
               {
                  _loc6_.shake = {};
               }
               if(Number(_loc6_.shake.time != undefined ? _loc6_.shake.time : 0) < _hdShakeTime)
               {
                  _loc6_.shake.x = _hdShakeX;
                  _loc6_.shake.y = _hdShakeY;
                  _loc6_.shake.time = _hdShakeTime;
               }
            }
         }
         catch(e:Error)
         {
         }
         var _loc5_:Number = param2.x + param2.width / 2;
"""


def main():
    DST.parent.mkdir(parents=True, exist_ok=True)
    if DST.exists():
        text = DST.read_text(encoding="utf-8")
        if MARK in text:
            print("[SKIP] EffectCtrler.as already patched")
            return
    else:
        text = SRC.read_text(encoding="utf-8")
        shutil.copy2(SRC, DST.with_suffix(DST.suffix + ".bak_hitfeel"))

    if ANCHOR not in text:
        raise SystemExit("[FAIL] doHitEffect anchor not found")

    new = text.replace(ANCHOR, INJECT, 1)
    if new == text:
        raise SystemExit("[FAIL] replace produced no change")
    DST.write_text(new, encoding="utf-8")
    print("[OK] injected hitfeel into %s (+%d bytes)" % (DST, len(new) - len(text)))
    print("     freeze: normal=90ms heavy=320ms catch=420ms bisha=560ms")
    print("     shake : heavy y=3/180ms catch y=4/240ms bisha x=7 y=5/360ms")


if __name__ == "__main__":
    main()
