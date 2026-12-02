# -*- coding: utf-8 -*-
"""
出招多样化（只改 FighterAILogic.as）：
根因：基类 updateContOrder 按 order 降序只保留最高一个动作，
普攻 order=300 永远压过技能(10)/必杀(100) → 出招固定。

方案：覆写 protected addContOrder，观战模式下重排优先级：
  - 每个决策帧用轮盘随机抽一个"主打招式"类别（必杀/技能/投技/普攻）
  - 主打类别 order 提到 999，其余按原值 → 主打招式不会被挤掉
  - 轮盘权重随血量/气/距离动态调整：气多必杀权重高、破绽时投技权重高
这样两个 AI 的招式组合每局都不同，且会随战况变化。

玩家对战模式（_showoff=false）完全走基类原逻辑，不受影响。
"""
from pathlib import Path

BASE = Path(r"E:\xmanbian\games_local\bvn_official")
SRC = BASE / r"FighterTester_final_scripts\scripts\net\play5d\game\obvn\fighter\ctrler\ai\FighterAILogic.as"
OUT = SRC
s = SRC.read_text(encoding="utf-8")

def rep(old, new, tag):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit("anchor [%s] mismatch: %d" % (tag, n))
    s = s.replace(old, new, 1)
    print("  ok:", tag)

# 1) 字段：轮盘状态
rep(
    "      private var _showoff:Boolean = false;\n",
    """      private var _showoff:Boolean = false;
      private var _focusMove:String = "";
      private var _varietyTick:int = 0;
      private var _varietySeed:int = 0;
""",
    "fields")

# 2) 构造函数初始化随机种子
rep(
    """         _showoff = GameMode.isWatch();
         if(_showoff)
         {
            AILevel = 6;
         }
""",
    """         _showoff = GameMode.isWatch();
         if(_showoff)
         {
            AILevel = 6;
            _varietySeed = (getTimer() * 7 + _logCtor * 131) % 9973;
         }
""",
    "seed init")

# 3) updateTactics 末尾刷新轮盘（每次战术更新时按战况抽主打招式）
rep(
    """         if(_dominant && _tacticDistX < 150)
         {
            _boost = _boost * 1.2;
         }
      }
""",
    """         if(_dominant && _tacticDistX < 150)
         {
            _boost = _boost * 1.2;
         }
         if(_showoff)
         {
            _refreshFocusMove();
         }
      }

      private function _refreshFocusMove() : void
      {
         _varietyTick++;
         if(_varietyTick % 12 != 0 && _focusMove != "")
         {
            return;
         }
         _varietySeed = (_varietySeed * 1103515245 + 12345) % 2147483647;
         if(_varietySeed < 0)
         {
            _varietySeed = -_varietySeed;
         }
         var _loc1_:int = _varietySeed % 100;
         var _loc2_:int = _fighter.qi;
         var _loc3_:Boolean = _foeVulnerable;
         if(_loc2_ >= 200 && _loc1_ < 30)
         {
            _focusMove = "bisha";
         }
         else if(_loc3_ && _tacticDistX < 90 && _loc1_ < 55)
         {
            _focusMove = "catch";
         }
         else if(_loc2_ >= 100 && _loc1_ < 70)
         {
            _focusMove = "skill";
         }
         else
         {
            _focusMove = "attack";
         }
      }
""",
    "refresh focus")

# 4) 覆写 addContOrder：观战模式下给主打招式提权
rep(
    """      override protected function updateActionAI() : void
      {
""",
    """      override protected function addContOrder(param1:String, param2:int) : void
      {
         if(_showoff)
         {
            if(_focusMove == "bisha" && (param1 == "bisha" || param1 == "bishaUP" || param1 == "bishaSUPER" || param1 == "bishaAIR"))
            {
               param2 = 999;
            }
            else if(_focusMove == "skill" && (param1.indexOf("skill") == 0 || param1.indexOf("zhao") == 0 || param1 == "specialSkill"))
            {
               param2 = 998;
            }
            else if(_focusMove == "catch" && (param1 == "catch1" || param1 == "catch2"))
            {
               param2 = 997;
            }
            else if(param1 == "moveLeft" || param1 == "moveRight" || param1 == "jump")
            {
               param2 = 0;
            }
         }
         super.addContOrder(param1,param2);
      }

      override protected function updateActionAI() : void
      {
""",
    "override addContOrder")

# 5) 日志补主打招式
rep(
    '" lvl=" + AILevel + " show=" + _showoff + " boost="',
    '" lvl=" + AILevel + " show=" + _showoff + " focus=" + _focusMove + " boost="',
    "log focus")

OUT.write_text(s, encoding="utf-8")
print("written:", OUT, len(s.splitlines()), "lines")
for kw in ["_refreshFocusMove", "override protected function addContOrder", 'param2 = 999', 'focus=']:
    print("  contains", kw, ":", kw in s)
