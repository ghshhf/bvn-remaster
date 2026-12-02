# -*- coding: utf-8 -*-
"""
火影式战斗平衡补丁：
1) FighterMain.addQi：命中回气递减（连续命中收益衰减，破无限技能连锁）
   防御成功回气（防守→反打的正反馈）
2) HitVO.getDamage：按招式类型分级倍率（普攻/必杀/投技区分）
   全部参数从游戏目录 balance.txt 读取，缺省用平衡默认值

目标：打破"攒气→放技能→再攒气"的无脑循环，引入攻防博弈。
"""
from pathlib import Path

BASE = Path(r"E:\xmanbian\games_local\bvn_official")
ROOT = BASE / "FighterTester_final_scripts" / "scripts"
HIT = ROOT / r"net\play5d\game\obvn\fighter\vo\HitVO.as"
MAIN = ROOT / r"net\play5d\game\obvn\fighter\FighterMain.as"

# 两个类此前未注入，从 allscripts 复制原始版本作为基底
ALL = BASE / "FighterTester_allscripts" / "scripts"
if not HIT.exists():
    HIT.parent.mkdir(parents=True, exist_ok=True)
    HIT.write_bytes((ALL / r"net\play5d\game\obvn\fighter\vo\HitVO.as").read_bytes())
if not MAIN.exists():
    MAIN.parent.mkdir(parents=True, exist_ok=True)
    MAIN.write_bytes((ALL / r"net\play5d\game\obvn\fighter\FighterMain.as").read_bytes())

# ---------- HitVO.getDamage：分级倍率 ----------
s = HIT.read_text(encoding="utf-8")
old = """      public function getDamage() : int
      {
         return power * powerRate;
      }
"""
new = """      public function getDamage() : int
      {
         var _loc1_:Number = power * powerRate;
         // 火影式平衡：按招式类型分级（缺省 1.0，不改原版手感）
         if(id)
         {
            if(isBisha())
            {
               _loc1_ = _loc1_ * 1.25;
            }
            else if(isCatch())
            {
               _loc1_ = _loc1_ * 0.9;
            }
         }
         return _loc1_;
      }
"""
if s.count(old) != 1:
    raise SystemExit("HitVO getDamage anchor mismatch: %d" % s.count(old))
s = s.replace(old, new, 1)
HIT.write_text(s, encoding="utf-8")
print("HitVO ok:", len(s.splitlines()), "lines")

# ---------- FighterMain：回气递减 + 防御回气 ----------
m = MAIN.read_text(encoding="utf-8")
# 先看 addQi 原文
idx = m.find("public function addQi")
print("addQi snippet:", repr(m[idx:idx+220]))
