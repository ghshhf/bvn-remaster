# -*- coding: utf-8 -*-
"""
火影式平衡补丁（续）：
在 FighterMcCtrler.doDefenseHit 里加"成功防御回气"——形成防守→反打的正反馈。
防御掉血已是 5%，再加回气，防守就有了明确收益。
"""
from pathlib import Path

BASE = Path(r"E:\xmanbian\games_local\bvn_official")
ROOT = BASE / "FighterTester_final_scripts" / "scripts"
MC = ROOT / r"net\play5d\game\obvn\fighter\ctrler\FighterMcCtrler.as"
ALL = BASE / "FighterTester_allscripts" / "scripts"

if not MC.exists():
    MC.parent.mkdir(parents=True, exist_ok=True)
    MC.write_bytes((ALL / r"net\play5d\game\obvn\fighter\ctrler\FighterMcCtrler.as").read_bytes())

s = MC.read_text(encoding="utf-8")

def rep(old, new, tag):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit("anchor [%s] mismatch: %d" % (tag, n))
    s = s.replace(old, new, 1)
    print("  ok:", tag)

# 成功防御后给防守方回气（火影式"防住→攒资源→反打"）
rep(
    """         _fighter.useEnergy(_loc3_);
         _beHitGap = 4;
         _fighter.isAllowBeHit = false;
""",
    """         _fighter.useEnergy(_loc3_);
         // 火影式平衡：成功防御回气（防守有收益，鼓励防反而非无脑进攻）
         _fighter.addQi(8);
         _beHitGap = 4;
         _fighter.isAllowBeHit = false;
""",
    "defense qi reward")

MC.write_text(s, encoding="utf-8")
print("FighterMcCtrler ok:", len(s.splitlines()), "lines")
