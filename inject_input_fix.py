# -*- coding: utf-8 -*-
"""
修复 P1 卡键：窗口失焦时 keyUp 丢失，_downKeys 永久卡在 1。
在 GameKeyInput 里加 Event.DEACTIVATE 监听，失焦立即清空按键表，
并记一条诊断日志（卡住的键码）到 input_debug.log。

设计：只改 GameKeyInput.as 一个类，不动战斗/AI 逻辑。
"""
from pathlib import Path

BASE = Path(r"E:\xmanbian\games_local\bvn_official")
SRC = BASE / r"FighterTester_allscripts\scripts\net\play5d\game\obvn\input\GameKeyInput.as"
OUT_ROOT = BASE / "FighterTester_final_scripts" / "scripts"
OUT = OUT_ROOT / r"net\play5d\game\obvn\input\GameKeyInput.as"

s = SRC.read_text(encoding="utf-8")

# 1) import Event + 文件日志所需类
IMPORT_OLD = """   import flash.display.Stage;
   import flash.events.KeyboardEvent;
   import net.play5d.game.obvn.interfaces.IGameInput;
"""
IMPORT_NEW = """   import flash.display.Stage;
   import flash.events.Event;
   import flash.events.KeyboardEvent;
   import flash.filesystem.File;
   import flash.filesystem.FileStream;
   import flash.filesystem.FileMode;
   import flash.utils.getTimer;
   import net.play5d.game.obvn.interfaces.IGameInput;
"""
if s.count(IMPORT_OLD) != 1:
    raise SystemExit("import anchor mismatch: %d" % s.count(IMPORT_OLD))
s = s.replace(IMPORT_OLD, IMPORT_NEW, 1)

# 2) initlize 里挂 DEACTIVATE 监听
INIT_OLD = """      public function initlize(param1:Stage) : void
      {
         KeyBoarder.initlize(param1);
         KeyBoarder.listen(keyBoardHandler);
      }
"""
INIT_NEW = """      public function initlize(param1:Stage) : void
      {
         KeyBoarder.initlize(param1);
         KeyBoarder.listen(keyBoardHandler);
         // 失焦清键：切出窗口时 keyUp 事件丢失会导致按键永久卡住
         param1.addEventListener(Event.DEACTIVATE, onDeactivate);
      }
"""
if s.count(INIT_OLD) != 1:
    raise SystemExit("init anchor mismatch: %d" % s.count(INIT_OLD))
s = s.replace(INIT_OLD, INIT_NEW, 1)

# 3) 追加失焦处理 + 诊断日志（插在 isDown 方法之后、类结束前）
TAIL_OLD = """      private function isDown(param1:uint) : Boolean
      {
         return _downKeys[param1] == 1;
      }
   }
}
"""
TAIL_NEW = """      private function isDown(param1:uint) : Boolean
      {
         return _downKeys[param1] == 1;
      }

      private function onDeactivate(param1:Event) : void
      {
         var _loc1_:String = "";
         for(var _loc2_:String in _downKeys)
         {
            if(_downKeys[_loc2_] == 1)
            {
               _loc1_ = _loc1_ + _loc2_ + ",";
            }
         }
         _downKeys = {};
         _justDownFake = {};
         if(_loc1_.length > 0)
         {
            _inputLog("DEACTIVATE cleared stuck keys: " + _loc1_);
         }
      }

      private var _justDownFake:Object = {};

      private static var _inputLogTarget:File = null;

      private static function _inputLog(param1:String) : void
      {
         try
         {
            if(!_inputLogTarget)
            {
               var _loc2_:File = File.applicationDirectory.resolvePath("input_debug.log");
               var _loc3_:Boolean = false;
               try
               {
                  var _loc4_:FileStream = new FileStream();
                  _loc4_.open(_loc2_,FileMode.APPEND);
                  _loc4_.close();
                  _loc3_ = true;
               }
               catch(e0:Error)
               {
                  _loc3_ = false;
               }
               _inputLogTarget = _loc3_ ? _loc2_ : File.applicationStorageDirectory.resolvePath("input_debug.log");
            }
            var _loc5_:FileStream = new FileStream();
            _loc5_.open(_inputLogTarget,FileMode.APPEND);
            _loc5_.writeUTFBytes("[INPUT] " + param1 + " t=" + getTimer() + "\\n");
            _loc5_.close();
         }
         catch(e:Error)
         {
         }
      }
   }
}
"""
if s.count(TAIL_OLD) != 1:
    raise SystemExit("tail anchor mismatch: %d" % s.count(TAIL_OLD))
s = s.replace(TAIL_OLD, TAIL_NEW, 1)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(s, encoding="utf-8")
print("GameKeyInput:", len(s.splitlines()), "lines ->", OUT)
for kw in ["Event.DEACTIVATE", "onDeactivate", "input_debug.log"]:
    print("  contains", kw, ":", kw in s)
