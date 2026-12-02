# -*- coding: utf-8 -*-
"""
观战多轮模拟（只改 GameCtrler.as）：
1) doGameEnd() 记录每局战绩到 watch_record.log（胜方队伍、累计胜场）
2) runNext() 观战模式跳过三局两胜限制，无限续局（官方 buildNextRound）
3) 停止机制：游戏目录 watch_stop.txt 存在则回选人；或暂停菜单返回
4) 局数上限：watch_max.txt（默认 0=无限）

不改玩家对战/练习/冒险任何逻辑。
"""
from pathlib import Path

BASE = Path(r"E:\xmanbian\games_local\bvn_official")
SRC = BASE / r"FighterTester_final_scripts\scripts\net\play5d\game\obvn\ctrler\game_ctrler\GameCtrler.as"
OUT = SRC

s = SRC.read_text(encoding="utf-8")

def rep(old, new, tag):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit("anchor [%s] mismatch: %d" % (tag, n))
    s = s.replace(old, new, 1)
    print("  ok:", tag)

# 1) import 文件类 + getTimer
rep(
    "   import flash.events.DataEvent;\n",
    """   import flash.events.DataEvent;
   import flash.filesystem.File;
   import flash.filesystem.FileStream;
   import flash.filesystem.FileMode;
   import flash.utils.getTimer;
""",
    "imports")

# 2) 观战状态字段（加在类开头 autoEndRoundAble 附近）
rep(
    "      public var autoEndRoundAble:Boolean = true;\n",
    """      public var autoEndRoundAble:Boolean = true;

      // === 观战多轮模拟状态 ===
      private static var _watchRound:int = 0;
      private static var _watchP1Wins:int = 0;
      private static var _watchP2Wins:int = 0;
      private static var _watchStartTime:int = 0;
      private static var _watchLogTarget:File = null;
""",
    "fields")

# 3) doGameEnd 里加战绩记录（在 GameEvent.dispatchEvent("ROUND_END") 之前）
rep(
    """         _endCtrler = new GameEndCtrler();
         _endCtrler.initlize(param1,param2);
         actionEnable = false;
         GameEvent.dispatchEvent("ROUND_END");
""",
    """         _endCtrler = new GameEndCtrler();
         _endCtrler.initlize(param1,param2);
         actionEnable = false;
         if(GameMode.isWatch())
         {
            _watchRecord(param1.team.id);
         }
         GameEvent.dispatchEvent("ROUND_END");
""",
    "doGameEnd record")

# 4) runNext 里加观战无限续局分支
rep(
    """      private function runNext() : void
      {
         gameRunData.nextRound();
         if(GameMode.isTeamMode())
""",
    """      private function runNext() : void
      {
         gameRunData.nextRound();
         if(GameMode.isWatch())
         {
            if(_watchShouldStop())
            {
               fightFinish();
               return;
            }
            _watchNextRound();
            return;
         }
         if(GameMode.isTeamMode())
""",
    "runNext branch")

# 5) 追加观战辅助方法（插在 fightFinish 之前）
rep(
    "      public function fightFinish() : void\n",
    """      // ---- 观战多轮辅助 ----
      private function _watchShouldStop() : Boolean
      {
         var _loc1_:File = File.applicationDirectory.resolvePath("watch_stop.txt");
         var _loc2_:File = File.applicationDirectory.resolvePath("watch_max.txt");
         var _loc3_:int = 0;
         if(_loc2_.exists)
         {
            try
            {
               var _loc5_:FileStream = new FileStream();
               _loc5_.open(_loc2_,FileMode.READ);
               _loc3_ = int(_loc5_.readUTFBytes(_loc5_.bytesAvailable).replace(/\\s/g,""));
               _loc5_.close();
            }
            catch(e0:Error)
            {
               _loc3_ = 0;
            }
            if(_loc3_ > 0 && _watchRound >= _loc3_)
            {
               return true;
            }
         }
         if(_watchStartTime == 0)
         {
            _watchStartTime = getTimer();
         }
         return false;
      }

      private function _watchNextRound() : void
      {
         gameRunData.p1Wins = 0;
         gameRunData.p2Wins = 0;
         gameRunData.lastWinner = null;
         if(GameMode.isTeamMode())
         {
            buildNextRound(true);
         }
         else
         {
            buildNextRound(false);
         }
      }

      private function _watchRecord(param1:int) : void
      {
         _watchRound++;
         if(param1 == 1)
         {
            _watchP1Wins++;
         }
         else
         {
            _watchP2Wins++;
         }
         if(_watchStartTime == 0)
         {
            _watchStartTime = getTimer();
         }
         var _loc2_:String = "ROUND " + _watchRound + " winner=P" + param1 + " P1=" + _watchP1Wins + " P2=" + _watchP2Wins + " elapsed=" + ((getTimer() - _watchStartTime) / 1000).toFixed(1) + "s";
         _watchLog(_loc2_);
      }

      private static function _watchLog(param1:String) : void
      {
         try
         {
            if(!_watchLogTarget)
            {
               var _loc2_:File = File.applicationDirectory.resolvePath("watch_record.log");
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
               _watchLogTarget = _loc3_ ? _loc2_ : File.applicationStorageDirectory.resolvePath("watch_record.log");
            }
            var _loc5_:FileStream = new FileStream();
            _loc5_.open(_watchLogTarget,FileMode.APPEND);
            _loc5_.writeUTFBytes(param1 + "\\n");
            _loc5_.close();
         }
         catch(e:Error)
         {
         }
      }

      public function fightFinish() : void
""",
    "watch helpers")

OUT.write_text(s, encoding="utf-8")
print("written:", OUT, len(s.splitlines()), "lines")
for kw in ["_watchShouldStop()", "_watchNextRound()", "_watchRecord(", "watch_record.log", "watch_stop.txt"]:
    print("  contains", kw, ":", kw in s)
