# -*- coding: utf-8 -*-
"""
用引擎现成的"爆气"实现反打/替身。
原版 updateSpecialSkill() 已经会触发 energyExplode()：受击瞬间震开对手+霸体60帧+无敌+反打判定。
但触发条件苛刻：残血<75% + 气>=120 + 对手距离<80 + 概率低。
观战模式（showoff）下放宽：血量<95%、气>=60、距离<140、概率拉满，让双 AI 频繁爆气反打，形成"替身互拆"的看点。
玩家对战难度不受影响（仅 isWatch 时生效）。
"""
import re, io

P = r'E:\xmanbian\games_local\bvn_official\FighterTester_final_scripts\scripts\net\play5d\game\obvn\fighter\ctrler\ai\FighterAILogic.as'

s = io.open(P, encoding='utf-8').read()

old = '''      private function updateSpecialSkill() : void
      {
         var _loc1_:Point = null;
         specialSkill = false;
         if(_fighter.actionState != 21)
         {
            return;
         }
         if(_fighter.hp > _fighter.hpMax * 0.75)
         {
            return;
         }
         if(_fighter.qi < 120)
         {
            return;
         }
         if(_fighter.data.comicType == 0)
         {
            _loc1_ = getTargetDistance(_target);
            if(_loc1_.x > 80 || _loc1_.y > 80)
            {
               return;
            }
         }
         var _loc2_:Object = {};
         _loc2_.defult = [0,0,0,0,0,0];
         _loc2_[10] = [0,0,0,0.5,1,2];
         _loc2_[11] = [0,0,0,0,0.5,1];
         specialSkill = getAIByFighterState(_loc2_);
      }'''

new = '''      private function updateSpecialSkill() : void
      {
         var _loc1_:Point = null;
         specialSkill = false;
         if(_fighter.actionState != 21)
         {
            return;
         }
         // === 观战爆气反打：放宽血量/气/距离门槛（玩家对战保持原版）===
         var _so:Boolean = _showoff;
         if(_fighter.hp > _fighter.hpMax * (_so ? 0.95 : 0.75))
         {
            return;
         }
         if(_fighter.qi < (_so ? 60 : 120))
         {
            return;
         }
         if(_fighter.data.comicType == 0)
         {
            _loc1_ = getTargetDistance(_target);
            if(_loc1_.x > (_so ? 140 : 80) || _loc1_.y > (_so ? 140 : 80))
            {
               return;
            }
         }
         var _loc2_:Object = {};
         _loc2_.defult = [0,0,0,0,0,0];
         if(_so)
         {
            // 观战：各等级都高频爆气，形成替身互拆
            _loc2_.defult = [3,4,5,6,7,8];
            _loc2_[10] = [6,7,8,9,10,10];
            _loc2_[11] = [5,6,7,8,9,10];
         }
         else
         {
            _loc2_[10] = [0,0,0,0.5,1,2];
            _loc2_[11] = [0,0,0,0,0.5,1];
         }
         specialSkill = getAIByFighterState(_loc2_);
         if(_so && specialSkill)
         {
            _logWrite("[BURST] hp=" + _fighter.hp.toFixed(2) + " qi=" + _fighter.qi + " st=" + _fighter.actionState);
         }
      }'''

if old not in s:
    # 尝试定位真实文本
    idx = s.find('private function updateSpecialSkill')
    print('NOT FOUND exact; snippet:')
    print(s[idx:idx+400])
    raise SystemExit(1)

s = s.replace(old, new)
io.open(P, 'w', encoding='utf-8').write(s)
print('OK: updateSpecialSkill -> 观战爆气反打注入完成')
