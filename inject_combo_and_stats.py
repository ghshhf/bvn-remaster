# -*- coding: utf-8 -*-
"""火影式机制补丁：连击伤害递减 + 5 原创角色属性差异化。

改动 1（FighterMain.beHit）：按受击方当前连击数递减后续伤害。
  第1下 100%，第2下 92%，第3下 84% ... 下限 40%（火影/格斗游戏通用
  combo scaling），防止一套连招直接秒杀，鼓励重新起手而非无限连。
  时序安全：扣血发生在 hit() 之前，此时读到的 hits 是"本次之前的连击数"。

改动 2（FighterCtrler.initFighter）：按 param1.data.id 覆写原创角色属性。
  原版 fighter.xml 没有任何属性字段，5 个原创角色沿用承载角色数值，
  所以打起来没区别。这里给每个原创角色不同定位：
    canglei  苍雷剑士 - 均衡偏攻（血 1050 / 速 6.6 / 攻 1.08）
    yanwu    焰武者   - 重装爆发（血 1180 / 速 5.4 / 攻 1.18 / 重 1.1）
    yueling  月灵     - 敏捷远程（血 920  / 速 7.2 / 攻 0.95）
    anaying  暗影忍   - 极速低血（血 880  / 速 8.0 / 攻 1.00）
    fengren  风刃     - 速度型   （血 980  / 速 7.6 / 攻 1.05）

输入：FighterTester_final_scripts（当前生效的注入脚本集）
输出：同目录原地更新（保留备份 .bak_combo）
"""
from pathlib import Path

ROOT = Path(r"E:\xmanbian\games_local\bvn_official\FighterTester_final_scripts\scripts\net\play5d\game\obvn")
ALLSCRIPTS = Path(r"E:\xmanbian\games_local\bvn_official\FighterTester_allscripts\scripts\net\play5d\game\obvn")
FM = ROOT / "fighter" / "FighterMain.as"
FC = ROOT / "fighter" / "ctrler" / "FighterCtrler.as"

# ---------- 改动 1：连击递减 ----------
BEHIT_OLD = """      override public function beHit(param1:HitVO, param2:Rectangle = null) : void
      {
         if(!isAllowBeHit)
         {
            return;
         }
         super.beHit(param1,param2);
"""
BEHIT_NEW = """      override public function beHit(param1:HitVO, param2:Rectangle = null) : void
      {
         if(!isAllowBeHit)
         {
            return;
         }
         // === 火影式连击递减 (combo scaling) ===
         // 连续命中同一目标时，后续伤害按 8% 递减，下限 40%。
         // 不让一套连招秒杀，逼玩家重新起手/换招，观战 AI 同理。
         try
         {
            var _csObj:Object = GameLogic.getHitsObjByTargetId(this.id);
            var _csN:int = _csObj ? int(_csObj.hits) : 0;
            if(_csN > 1)
            {
               param1.powerRate = param1.powerRate * Math.max(0.4, 1 - 0.08 * (_csN - 1));
            }
         }
         catch(e:Error)
         {
         }
         super.beHit(param1,param2);
"""


def patch_fighter_main():
    text = FM.read_text(encoding="utf-8")
    if "火影式连击递减" in text:
        print("[SKIP] FighterMain.as already patched")
        return
    if BEHIT_OLD not in text:
        raise SystemExit("[FAIL] beHit anchor not found in %s" % FM)
    text = text.replace(BEHIT_OLD, BEHIT_NEW, 1)
    FM.with_suffix(FM.suffix + ".bak_combo").write_text(
        FM.read_text(encoding="utf-8"), encoding="utf-8")
    FM.write_text(text, encoding="utf-8")
    print("[OK] FighterMain.as combo scaling injected")


# ---------- 改动 2：角色差异化 ----------
INIT_ANCHOR = """            param1.mc.initFighter(_loc2_);
            return;
"""
STATS_BLOCK = """            param1.mc.initFighter(_loc2_);
            // === 原创角色差异化属性 ===
            // 原版 fighter.xml 无属性字段，5 个 OC 数值与承载角色相同。
            // 按 id 覆写，让每个角色定位不同（血/速/攻/重）。
            try
            {
               var _sid:String = param1.data.id;
               if(_sid == "canglei")
               {
                  this.hp = 1050; this.speed = 6.6; this.attackRate = 1.08;
               }
               else if(_sid == "yanwu")
               {
                  this.hp = 1180; this.speed = 5.4; this.attackRate = 1.18; this.heavy = 1.1;
               }
               else if(_sid == "yueling")
               {
                  this.hp = 920; this.speed = 7.2; this.attackRate = 0.95;
               }
               else if(_sid == "anaying")
               {
                  this.hp = 880; this.speed = 8.0; this.attackRate = 1.0;
               }
               else if(_sid == "fengren")
               {
                  this.hp = 980; this.speed = 7.6; this.attackRate = 1.05;
               }
            }
            catch(e:Error)
            {
            }
            return;
"""


def patch_fighter_ctrler():
    if not FC.exists():
        # final_scripts 是覆盖集，只包含改过的类；FighterCtrler 原本走 allscripts
        src = ALLSCRIPTS / "fighter" / "ctrler" / "FighterCtrler.as"
        FC.parent.mkdir(parents=True, exist_ok=True)
        FC.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        print("[COPY] FighterCtrler.as from allscripts -> final_scripts")
    text = FC.read_text(encoding="utf-8")
    if "原创角色差异化属性" in text:
        print("[SKIP] FighterCtrler.as already patched")
        return
    if INIT_ANCHOR not in text:
        raise SystemExit("[FAIL] initFighter anchor not found in %s" % FC)
    FC.with_suffix(FC.suffix + ".bak_combo").write_text(text, encoding="utf-8")
    text = text.replace(INIT_ANCHOR, STATS_BLOCK, 1)
    FC.write_text(text, encoding="utf-8")
    print("[OK] FighterCtrler.as character stats injected")


if __name__ == "__main__":
    patch_fighter_main()
    patch_fighter_ctrler()
    print("[DONE]")
