# -*- coding: utf-8 -*-
"""
观战模式炫技 AI 增强（只改 FighterAILogic.as）：
1) 观战模式（GameMode.isWatch）强制 AILevel=6，与 ai_level.txt 解耦
2) 修正原版概率表倒挂：满级技能/必杀概率反而最低
   - 原 getSkillAI defult=[0.1,0.5,1,3,2,0.2]，等级6取 0.2（几乎不放）
   - 观战时替换为高概率表，两个 AI 高频释放技能/必杀/连段
3) 观战额外 boost 加成，整体更凶
玩家对战（VS CPU/练习）完全不受影响。
"""
from pathlib import Path

BASE = Path(r"E:\xmanbian\games_local\bvn_official")
SRC = BASE / r"FighterTester_final_scripts\scripts\net\play5d\game\obvn\fighter\ctrler\ai\FighterAILogic.as"
OUT = SRC  # 就地增强

s = SRC.read_text(encoding="utf-8")

def rep(old, new, tag):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit("anchor [%s] mismatch: %d" % (tag, n))
    s = s.replace(old, new, 1)
    print("  ok:", tag)

# 1) import GameMode
rep(
    "   import net.play5d.game.obvn.data.GameConfig;\n",
    "   import net.play5d.game.obvn.data.GameConfig;\n   import net.play5d.game.obvn.data.GameMode;\n",
    "import GameMode")

# 2) 字段 _showoff
rep(
    "      private var _boost:Number = 1;\n",
    "      private var _boost:Number = 1;\n      private var _showoff:Boolean = false;\n",
    "field _showoff")

# 3) 构造函数末尾（难度读取之后）设置观战标志并强制满级
rep(
    """         catch(e:Error)
         {
         }
         _logCtor++;
         _logWrite("[CTOR] #" + _logCtor + " AILevel=" + AILevel + " (final) t=" + getTimer());
""",
    """         catch(e:Error)
         {
         }
         // 观战炫技：强制满级，覆盖 ai_level.txt（与玩家对战难度解耦）
         _showoff = GameMode.isWatch();
         if(_showoff)
         {
            AILevel = 6;
         }
         _logCtor++;
         _logWrite("[CTOR] #" + _logCtor + " AILevel=" + AILevel + " (final) showoff=" + _showoff + " t=" + getTimer());
""",
    "ctor showoff")

# 4) updateTactics 加观战 boost
rep(
    """         if(_foeVulnerable)
         {
            _boost = _boost * 1.9;
         }
""",
    """         if(_showoff)
         {
            _boost = _boost * 1.3;
         }
         if(_foeVulnerable)
         {
            _boost = _boost * 1.9;
         }
""",
    "tactics boost")

# 5) getSkillAI 观战高概率表
rep(
    """         var _loc5_:Boolean = false;
         var _loc6_:Object = {};
         if(isBreakAct(param2))
         {
            _loc6_.defult = _isConting ? [0.1,0.2,0.5,3,6,10] : [0,0.2,0.5,2,1,0];
""",
    """         var _loc5_:Boolean = false;
         var _loc6_:Object = {};
         if(_showoff)
         {
            _loc6_.defult = [6,8,10,10,10,10];
            _loc6_[20] = [5,7,9,10,10,10];
            _loc6_[10] = [4,6,8,10,10,10];
            _loc6_[16] = [3,5,7,9,10,10];
            _loc6_[21] = [5,7,9,10,10,10];
         }
         else if(isBreakAct(param2))
         {
            _loc6_.defult = _isConting ? [0.1,0.2,0.5,3,6,10] : [0,0.2,0.5,2,1,0];
""",
    "skillAI showoff")

# 6) getBishaAI 观战高概率表
rep(
    """         var _loc6_:Boolean = false;
         if(_fighter.qi >= param4)
         {
            if(isBreakAct(param2))
            {
""",
    """         var _loc6_:Boolean = false;
         if(_fighter.qi >= param4)
         {
            if(_showoff)
            {
               _loc8_.defult = [5,7,9,10,10,10];
               _loc8_[20] = [5,7,9,10,10,10];
               _loc8_[21] = [4,6,8,10,10,10];
               _loc8_[14] = [4,6,8,10,10,10];
               _loc8_[10] = [3,5,7,9,10,10];
            }
            else if(isBreakAct(param2))
            {
""",
    "bishaAI showoff")

# 7) STAT 日志补 showoff
rep(
    '" result=" + _logResultYes + "/" + _logResult + " lvl=" + AILevel + " boost="',
    '" result=" + _logResultYes + "/" + _logResult + " lvl=" + AILevel + " show=" + _showoff + " boost="',
    "stat showoff")

OUT.write_text(s, encoding="utf-8")
print("written:", OUT, len(s.splitlines()), "lines")
for kw in ["GameMode.isWatch()", "_showoff = ", "defult = [6,8,10,10,10,10]", "defult = [5,7,9,10,10,10]"]:
    print("  contains", kw, ":", kw in s)
