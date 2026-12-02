# -*- coding: utf-8 -*-
"""
两个修复一起注入并编回主 SWF：
1) 练习模式（mode 40）的 P2 从键盘木桩改为 AI 控制 —— 解决"对面不动"
2) FighterAILogic 构造时从游戏目录 ai_level.txt 读取难度（0-6），覆盖内部 AILevel
   —— 提供普通/强化/变态三档；ai_level.txt 不存在时保持原版默认 6
日志层沿用上一版（inject_ai_log.py 产物），不重复注入。
"""
from pathlib import Path

BASE = Path(r"E:\xmanbian\games_local\bvn_official")
AI_SRC = BASE / r"FighterTester_log_scripts\scripts\net\play5d\game\obvn\fighter\ctrler\ai\FighterAILogic.as"
GC_SRC = BASE / r"FighterTester_allscripts\scripts\net\play5d\game\obvn\ctrler\game_ctrler\GameCtrler.as"
OUT_ROOT = BASE / "FighterTester_final_scripts" / "scripts"
AI_OUT = OUT_ROOT / r"net\play5d\game\obvn\fighter\ctrler\ai\FighterAILogic.as"
GC_OUT = OUT_ROOT / r"net\play5d\game\obvn\ctrler\game_ctrler\GameCtrler.as"

# ---------- 1. FighterAILogic: 读外部难度文件 ----------
ai = AI_SRC.read_text(encoding="utf-8")

AI_IMPORT_OLD = "   import flash.filesystem.File;\n"
AI_IMPORT_NEW = """   import flash.filesystem.File;
   import flash.filesystem.FileStream;
   import flash.filesystem.FileMode;
"""
if ai.count(AI_IMPORT_OLD) != 1:
    raise SystemExit("AI import anchor mismatch: %d" % ai.count(AI_IMPORT_OLD))
# 已经有 FileStream/FileMode import（日志层），不要重复加
if "import flash.filesystem.FileStream;" not in ai:
    ai = ai.replace(AI_IMPORT_OLD, AI_IMPORT_NEW, 1)

AI_CTOR_OLD = """      public function FighterAILogic(param1:int, param2:FighterMain)
      {
         super(param1,param2);
         _logCtor++;
"""
AI_CTOR_NEW = """      public function FighterAILogic(param1:int, param2:FighterMain)
      {
         super(param1,param2);
         // 外部难度覆盖：游戏目录 ai_level.txt（单行 0-6），不存在则沿用默认
         try
         {
            var _df:File = File.applicationDirectory.resolvePath("ai_level.txt");
            if(_df.exists)
            {
               var _dfs:FileStream = new FileStream();
               _dfs.open(_df,FileMode.READ);
               var _dv:int = int(_dfs.readUTFBytes(_dfs.bytesAvailable).replace(/\\s/g,""));
               _dfs.close();
               if(_dv >= 0 && _dv <= 6)
               {
                  AILevel = _dv;
               }
            }
         }
         catch(e:Error)
         {
         }
         _logCtor++;
"""
if ai.count(AI_CTOR_OLD) != 1:
    raise SystemExit("AI ctor anchor mismatch: %d" % ai.count(AI_CTOR_OLD))
ai = ai.replace(AI_CTOR_OLD, AI_CTOR_NEW, 1)

# 日志加上最终生效等级
AI_LOG_OLD = '" AILevel=" + AILevel + " t=" + getTimer());'
AI_LOG_NEW = '" AILevel=" + AILevel + " (final) t=" + getTimer());'
if ai.count(AI_LOG_OLD) != 1:
    raise SystemExit("AI log anchor mismatch: %d" % ai.count(AI_LOG_OLD))
ai = ai.replace(AI_LOG_OLD, AI_LOG_NEW, 1)

# ---------- 2. GameCtrler: 练习模式 P2 接 AI ----------
gc = GC_SRC.read_text(encoding="utf-8")
GC_OLD = """               if(GameMode.isVsCPU(false) || GameMode.isAcrade())
               {
                  _loc3_ = new FighterAICtrler();
"""
GC_NEW = """               if(GameMode.isVsCPU(false) || GameMode.isAcrade() || GameMode.currentMode == 40)
               {
                  _loc3_ = new FighterAICtrler();
"""
if gc.count(GC_OLD) != 1:
    raise SystemExit("GameCtrler anchor mismatch: %d" % gc.count(GC_OLD))
gc = gc.replace(GC_OLD, GC_NEW, 1)

AI_OUT.parent.mkdir(parents=True, exist_ok=True)
GC_OUT.parent.mkdir(parents=True, exist_ok=True)
AI_OUT.write_text(ai, encoding="utf-8")
GC_OUT.write_text(gc, encoding="utf-8")
print("AI :", len(ai.splitlines()), "lines ->", AI_OUT)
print("GC :", len(gc.splitlines()), "lines ->", GC_OUT)
