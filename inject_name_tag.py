# -*- coding: utf-8 -*-
"""
给两侧血条上方加角色名字标签（火影式）。
注入到 FighterHpBar.as：构造时创建 TextField，setFighter 时写入 FighterVO.name。
位置基于血条填充 _bar 的 bounds 自适应，居中、血条上方。
"""
import os

SRC_ROOT = r'E:\xmanbian\games_local\bvn_official\FighterTester_allscripts\scripts'
DST_ROOT = r'E:\xmanbian\games_local\bvn_official\FighterTester_final_scripts\scripts'
REL = os.path.join('net', 'play5d', 'game', 'obvn', 'ui', 'fight', 'FighterHpBar.as')

src = os.path.join(SRC_ROOT, REL)
dst = os.path.join(DST_ROOT, REL)
os.makedirs(os.path.dirname(dst), exist_ok=True)

with open(src, encoding='utf-8') as f:
    s = f.read()

# 1) imports
old_imp = '   import flash.display.MovieClip;\n'
new_imp = ('   import flash.display.MovieClip;\n'
           '   import flash.geom.Rectangle;\n'
           '   import flash.text.TextField;\n'
           '   import flash.text.TextFormat;\n'
           '   import flash.text.TextFormatAlign;\n')
assert old_imp in s, 'import anchor missing'
s = s.replace(old_imp, new_imp, 1)

# 2) field
old_field = '      private var _justHurtFly:Boolean;\n'
new_field = '      private var _justHurtFly:Boolean;\n      \n      private var _nameText:TextField;\n'
assert old_field in s, 'field anchor missing'
s = s.replace(old_field, new_field, 1)

# 3) constructor: create name label
old_ctor = '''         _bar = _ui.bar;
         _redbar = _ui.redbar;
'''
new_ctor = '''         _bar = _ui.bar;
         _redbar = _ui.redbar;
         var _bd:Rectangle = _bar.getBounds(_ui);
         _nameText = new TextField();
         _nameText.width = Math.max(_bd.width, 150);
         _nameText.height = 24;
         _nameText.x = _bd.x + (_bd.width - _nameText.width) / 2;
         _nameText.y = _bd.y - 26;
         _nameText.mouseEnabled = false;
         _nameText.selectable = false;
         var _tf:TextFormat = new TextFormat();
         _tf.font = "SimHei";
         _tf.size = 16;
         _tf.bold = true;
         _tf.color = 0xFFFFFF;
         _tf.align = TextFormatAlign.CENTER;
         _nameText.defaultTextFormat = _tf;
         _ui.addChild(_nameText);
'''
assert old_ctor in s, 'ctor anchor missing'
s = s.replace(old_ctor, new_ctor, 1)

# 4) setFighter: write name
old_set = '''      public function setFighter(param1:FighterMain) : void
      {
         _fighter = param1;
      }
'''
new_set = '''      public function setFighter(param1:FighterMain) : void
      {
         _fighter = param1;
         if(_nameText)
         {
            var _nm:String = "";
            if(param1 && param1.data && param1.data.name)
            {
               _nm = param1.data.name;
            }
            _nameText.text = _nm;
         }
      }
'''
assert old_set in s, 'setFighter anchor missing'
s = s.replace(old_set, new_set, 1)

with open(dst, 'w', encoding='utf-8') as f:
    f.write(s)

print('OK written:', dst)
print('bytes:', len(s.encode('utf-8')))
for kw in ['_nameText', 'TextFormatAlign.CENTER', 'param1.data.name', '_bd.y - 26']:
    print('  ', kw, '->', kw in s)
