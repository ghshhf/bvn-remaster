# -*- coding: utf-8 -*-
"""
getDamage 改为外部配置驱动：
- 观战 vs 玩家：用 GameMode.isWatch() 区分，观战读 damage_rate.txt（默认 2.5x）加速对局。
- 玩家对战：保留原版分级（必杀 1.25 / 投技 0.9），不动手感。
- 静态缓存配置，避免每帧读盘。
"""
import io

P = r'E:\xmanbian\games_local\bvn_official\FighterTester_final_scripts\scripts\net\play5d\game\obvn\fighter\vo\HitVO.as'
s = io.open(P, encoding='utf-8').read()

# 1) 加静态字段 + 读取函数（在类体开头 class 行后插）
marker = 'public class HitVO'
idx = s.find(marker)
brace = s.find('{', idx)
insert = '''

      // === 观战伤害倍率（外部 damage_rate.txt 驱动，默认 2.5x）===
      private static var _dmgRateLoaded:Boolean = false;
      private static var _dmgRate:Number = 2.5;
      private static function _getWatchDamageRate() : Number
      {
         if(!_dmgRateLoaded)
         {
            _dmgRateLoaded = true;
            try
            {
               var _f:File = File.applicationDirectory.resolvePath("damage_rate.txt");
               if(_f.exists)
               {
                  var _s:String = "";
                  var _fs:FileStream = new FileStream();
                  _fs.open(_f,FileMode.READ);
                  _s = _fs.readUTFBytes(_fs.bytesAvailable);
                  _fs.close();
                  var _v:Number = Number(_s.replace(/\\s/g,""));
                  if(_v > 0 && _v < 20)
                  {
                     _dmgRate = _v;
                  }
               }
            }
            catch(e:Error)
            {
               _dmgRate = 2.5;
            }
         }
         return _dmgRate;
      }
'''
s = s[:brace+1] + insert + s[brace+1:]

# 确保 import File/FileStream
if 'flash.filesystem.File' not in s:
    imp = 'import flash.filesystem.File;\n import flash.filesystem.FileStream;\n import flash.filesystem.FileMode;\n'
    # 插到 package 块后第一个 import 前
    im = s.find('import ')
    s = s[:im] + imp + s[im:]

old = '''      public function getDamage() : int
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
      }'''

new = '''      public function getDamage() : int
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
         // 观战：套用外部倍率，让双 AI 对局从"磨 4 分钟"压到 1 分钟内
         if(GameMode.isWatch())
         {
            _loc1_ = _loc1_ * _getWatchDamageRate();
         }
         return _loc1_;
      }'''

if old not in s:
    print('getDamage block NOT FOUND')
    raise SystemExit(1)

s = s.replace(old, new)

# import GameMode
if 'game.GameMode' not in s and 'import net.play5d.game.obvn.data.GameMode' not in s:
    im = s.find('import ')
    s = s[:im] + 'import net.play5d.game.obvn.data.GameMode;\n' + s[im:]

io.open(P, 'w', encoding='utf-8').write(s)
print('OK: getDamage -> 观战外部倍率注入完成')
