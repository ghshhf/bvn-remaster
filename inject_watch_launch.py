# -*- coding: utf-8 -*-
"""
观战一键启动 + 自动验证入口（只改 FighterTester.as）：
游戏目录放 watch_launch.txt 时，启动后自动：
  - 设 SINGLE_WATCH (23) 观战模式
  - 用文件里指定的两个角色 id（每行一个，缺省 ichigo/naruto）
  - 自动 loadGame() 进入观战，无需点侧栏

不改正常启动路径（无文件时一切照旧）。
"""
from pathlib import Path

BASE = Path(r"E:\xmanbian\games_local\bvn_official")
SRC = BASE / r"FighterTester_allscripts\scripts\FighterTester.as"
OUT_ROOT = BASE / "FighterTester_final_scripts" / "scripts"
OUT = OUT_ROOT / "FighterTester.as"

s = SRC.read_text(encoding="utf-8")

def rep(old, new, tag):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit("anchor [%s] mismatch: %d" % (tag, n))
    s = s.replace(old, new, 1)
    print("  ok:", tag)

# 1) import 文件类 + GameMode
rep(
    "   import flash.display.Sprite;\n",
    """   import flash.display.Sprite;
   import flash.filesystem.File;
   import flash.filesystem.FileStream;
   import flash.filesystem.FileMode;
   import net.play5d.game.obvn.data.GameMode;
""",
    "imports")

# 2) initBackHandler 里加自动启动检测
rep(
    """      private function initBackHandler() : void
      {
         buildTestUI();
      }
""",
    """      private function initBackHandler() : void
      {
         buildTestUI();
         _autoWatchLaunch();
      }

      private function _autoWatchLaunch() : void
      {
         var _loc1_:File = File.applicationDirectory.resolvePath("watch_launch.txt");
         if(!_loc1_.exists)
         {
            return;
         }
         var _loc2_:String = "ichigo";
         var _loc3_:String = "naruto";
         try
         {
            var _loc4_:FileStream = new FileStream();
            _loc4_.open(_loc1_,FileMode.READ);
            var _loc5_:Array = _loc4_.readUTFBytes(_loc4_.bytesAvailable).split(/\\r?\\n/);
            _loc4_.close();
            if(_loc5_.length > 0 && _loc5_[0].replace(/\\s/g,"").length > 0)
            {
               _loc2_ = _loc5_[0].replace(/\\s/g,"");
            }
            if(_loc5_.length > 1 && _loc5_[1].replace(/\\s/g,"").length > 0)
            {
               _loc3_ = _loc5_[1].replace(/\\s/g,"");
            }
         }
         catch(e:Error)
         {
         }
         GameMode.currentMode = GameMode.SINGLE_WATCH;
         GameData.I.p1Select = new SelectVO();
         GameData.I.p2Select = new SelectVO();
         GameData.I.p1Select.fighter1 = _loc2_;
         GameData.I.p2Select.fighter1 = _loc3_;
         GameData.I.selectMap = MapModel.I.getAllMaps()[1].id;
         loadGame();
      }
""",
    "autoWatchLaunch")

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(s, encoding="utf-8")
print("written:", OUT, len(s.splitlines()), "lines")
for kw in ["_autoWatchLaunch()", "GameMode.SINGLE_WATCH", "watch_launch.txt"]:
    print("  contains", kw, ":", kw in s)
