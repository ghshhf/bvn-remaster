# -*- coding: utf-8 -*-
"""
游戏内静音：测试时放一个 silent.txt 到游戏目录，游戏启动时检测并把自身音量设为 0。
不碰系统音量（系统静音会影响用户看抖音）。
注入点：FighterTester._autoWatchLaunch() 开头，在观战自动启动前判断。
"""
import os

DST = r'E:\xmanbian\games_local\bvn_official\FighterTester_final_scripts\scripts\FighterTester.as'
with open(DST, encoding='utf-8') as f:
    s = f.read()

old = '''      private function _autoWatchLaunch() : void
      {
         var _loc1_:File = File.applicationDirectory.resolvePath("watch_launch.txt");
'''
new = '''      private function _autoWatchLaunch() : void
      {
         // 游戏内静音：silent.txt 存在时把音效 + 背景音乐都设为 0（不碰系统音量）
         var _sf:File = File.applicationDirectory.resolvePath("silent.txt");
         if(_sf.exists)
         {
            try
            {
               GameData.I.config.soundVolume = 0;
               GameData.I.config.bgmVolume = 0;
               SoundCtrler.I.setSoundVolumn(0);
               SoundCtrler.I.setBgmVolumn(0);
            }
            catch(e:Error)
            {
            }
         }
         var _loc1_:File = File.applicationDirectory.resolvePath("watch_launch.txt");
'''
assert old in s, 'anchor missing'
s = s.replace(old, new, 1)

# 补 import SoundCtrler（若缺）
imp_anchor = '   import net.play5d.game.obvn.data.GameData;\n'
if 'import net.play5d.game.obvn.ctrler.SoundCtrler;' not in s:
    assert imp_anchor in s, 'import anchor missing'
    s = s.replace(imp_anchor, imp_anchor + '   import net.play5d.game.obvn.ctrler.SoundCtrler;\n', 1)

with open(DST, 'w', encoding='utf-8') as f:
    f.write(s)

print('OK injected game-mute into FighterTester.as')
print('  soundVolume=0 :', 'GameData.I.config.soundVolume = 0' in s)
print('  setSoundVolumn :', 'SoundCtrler.I.setSoundVolumn(0)' in s)
