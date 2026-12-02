# -*- coding: utf-8 -*-
"""
给已注入 A3 战术层的 FighterAILogic.as 再加一层诊断日志。
日志落点：游戏目录 ai_debug.log（不可写则回退 AIR applicationStorageDirectory）。
记录：AI 实例数/等级、render/action 调用与被跳过次数、getAIResult 命中率、
      boost/距离/血量/破绽状态、实际输出的移动与攻击标志。
"""
from pathlib import Path

SRC = Path(r"E:\xmanbian\games_local\bvn_official\FighterTester_patched_scripts\scripts\net\play5d\game\obvn\fighter\ctrler\ai\FighterAILogic.as")
OUT = Path(r"E:\xmanbian\games_local\bvn_official\FighterTester_log_scripts\scripts\net\play5d\game\obvn\fighter\ctrler\ai\FighterAILogic.as")

text = SRC.read_text(encoding="utf-8")
orig_len = len(text.splitlines())

IMPORTS_OLD = "   import flash.geom.Point;\n"
IMPORTS_NEW = """   import flash.geom.Point;
   import flash.filesystem.File;
   import flash.filesystem.FileStream;
   import flash.filesystem.FileMode;
   import flash.utils.getTimer;
"""

LOG_BLOCK_ANCHOR = "      private var _dominant:Boolean = false;\n"
LOG_BLOCK_NEW = """      private var _dominant:Boolean = false;

      // === AI 诊断日志（本地自娱自乐用；只写文件，不改任何游戏逻辑） ===
      private static var _logTarget:File = null;
      private static var _logBuf:String = "";
      private static var _logLast:int = 0;
      private static var _logCtor:int = 0;
      private static var _logRender:int = 0;
      private static var _logRenderSkip:int = 0;
      private static var _logAction:int = 0;
      private static var _logActionSkip:int = 0;
      private static var _logResult:int = 0;
      private static var _logResultYes:int = 0;

      private static function _logWrite(s:String) : void
      {
         try
         {
            _logBuf = _logBuf + s + "\\n";
            if(_logBuf.length > 4000 || getTimer() - _logLast > 3000)
            {
               _logFlush();
            }
         }
         catch(e:Error)
         {
         }
      }

      private static function _logFlush() : void
      {
         try
         {
            if(!_logTarget)
            {
               var _f1:File = File.applicationDirectory.resolvePath("ai_debug.log");
               var _ok:Boolean = false;
               try
               {
                  var _fs0:FileStream = new FileStream();
                  _fs0.open(_f1,FileMode.APPEND);
                  _fs0.close();
                  _ok = true;
               }
               catch(e0:Error)
               {
                  _ok = false;
               }
               if(_ok)
               {
                  _logTarget = _f1;
               }
               else
               {
                  _logTarget = File.applicationStorageDirectory.resolvePath("ai_debug.log");
               }
               _logBuf = _logBuf + "[BOOT] patched-AI logger ready -> " + _logTarget.nativePath + "\\n";
            }
            if(_logBuf.length > 0)
            {
               var _fs:FileStream = new FileStream();
               _fs.open(_logTarget,FileMode.APPEND);
               _fs.writeUTFBytes(_logBuf);
               _fs.close();
               _logBuf = "";
            }
            _logLast = getTimer();
         }
         catch(e:Error)
         {
            _logBuf = "";
         }
      }
"""

CTOR_OLD = """      public function FighterAILogic(param1:int, param2:FighterMain)
      {
         super(param1,param2);
      }
"""
CTOR_NEW = """      public function FighterAILogic(param1:int, param2:FighterMain)
      {
         super(param1,param2);
         _logCtor++;
         _logWrite("[CTOR] #" + _logCtor + " AILevel=" + AILevel + " t=" + getTimer());
      }
"""

RENDER_OLD = """      override public function render() : void
      {
         super.render();
         if(!_fighter || !_target || !_targetFighter)
         {
            return;
         }
"""
RENDER_NEW = """      override public function render() : void
      {
         super.render();
         _logRender++;
         if(!_fighter || !_target || !_targetFighter)
         {
            _logRenderSkip++;
            return;
         }
"""

ACTION_OLD = """      override protected function updateActionAI() : void
      {
         if(!_fighter || !_target || !_targetFighter)
         {
            return;
         }
"""
ACTION_NEW = """      override protected function updateActionAI() : void
      {
         _logAction++;
         if(!_fighter || !_target || !_targetFighter)
         {
            _logActionSkip++;
            return;
         }
"""

RENDER_TAIL_OLD = """         updateSpecialSkill();
         updateGhostStep();
      }
      
      override protected function updateActionAI() : void
"""
RENDER_TAIL_NEW = """         updateSpecialSkill();
         updateGhostStep();
         if(getTimer() - _logLast > 3000)
         {
            _logWrite("[STAT] t=" + getTimer() + " render=" + _logRender + "/skip" + _logRenderSkip + " action=" + _logAction + "/skip" + _logActionSkip + " result=" + _logResultYes + "/" + _logResult + " lvl=" + AILevel + " boost=" + _boost.toFixed(2) + " distX=" + _tacticDistX.toFixed(0) + " myHP=" + _myHpRatio.toFixed(2) + " foeHP=" + _foeHpRatio.toFixed(2) + " vuln=" + _foeVulnerable + " foeAtk=" + _foeAttacking + " out[L=" + moveLeft + ",R=" + moveRight + ",J=" + jump + ",D=" + dash + ",A=" + attack + ",S1=" + skill1 + ",S2=" + skill2 + ",B=" + bisha + ",G=" + ghostStep + "]");
         }
      }
      
      override protected function updateActionAI() : void
"""

RESULT_OLD = """         _loc8_ = _loc8_ * _boost;
         if(_loc8_ > 9.999)
         {
            _loc8_ = 9.999;
         }
         return _loc7_ < _loc8_;
"""
RESULT_NEW = """         _loc8_ = _loc8_ * _boost;
         if(_loc8_ > 9.999)
         {
            _loc8_ = 9.999;
         }
         _logResult++;
         var _loc9_:Boolean = _loc7_ < _loc8_;
         if(_loc9_)
         {
            _logResultYes++;
         }
         return _loc9_;
"""

patches = [
    ("imports", IMPORTS_OLD, IMPORTS_NEW),
    ("log-block", LOG_BLOCK_ANCHOR, LOG_BLOCK_NEW),
    ("ctor", CTOR_OLD, CTOR_NEW),
    ("render", RENDER_OLD, RENDER_NEW),
    ("render-tail", RENDER_TAIL_OLD, RENDER_TAIL_NEW),
    ("action", ACTION_OLD, ACTION_NEW),
    ("result", RESULT_OLD, RESULT_NEW),
]

for name, old, new in patches:
    n = text.count(old)
    if n != 1:
        raise SystemExit("PATCH FAILED [%s]: expected 1 match, got %d" % (name, n))
    text = text.replace(old, new, 1)
    print("patched:", name)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(text, encoding="utf-8")
new_len = len(text.splitlines())
print("OK %d -> %d lines" % (orig_len, new_len))
print("OUT:", OUT)
