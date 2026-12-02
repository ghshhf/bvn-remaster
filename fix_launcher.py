# -*- coding: utf-8 -*-
"""重建桌面启动器：GBK 编码 + CRLF 换行 + 绝对路径，修好 cmd 的 goto/set /p 错乱。"""
from pathlib import Path

path = Path(r'C:\Users\Public\Desktop\死神VS火影.bat')

lines = [
    '@echo off',
    'set "GAME=E:\\xmanbian\\games_local\\bvn_patched_game"',
    'set "LEVEL=%GAME%\\ai_level.txt"',
    'if not exist "%GAME%\\FighterTester.exe" goto missing',
    ':menu',
    'cls',
    'echo ================================',
    'echo   死神VS火影 - AI 难度选择',
    'echo ================================',
    'echo   1. 普通   (对手会打，但留有破绽)',
    'echo   2. 强化   (抓破绽更凶，会预判格挡)',
    'echo   3. 变态   (满级+全部战术倍率，搏命一击)',
    'echo   4. 沿用上次难度直接启动',
    'echo   0. 退出',
    'echo.',
    'echo   [!] 换难度前请先完全退出正在运行的游戏',
    'echo.',
    'set /p c=请输入 1/2/3/4/0 :',
    'if "%c%"=="1" goto lv2',
    'if "%c%"=="2" goto lv4',
    'if "%c%"=="3" goto lv6',
    'if "%c%"=="4" goto launch',
    'if "%c%"=="0" exit',
    'goto menu',
    ':lv2',
    '<nul set /p "=2" > "%LEVEL%"',
    'echo 已设为 普通',
    'goto launch',
    ':lv4',
    '<nul set /p "=4" > "%LEVEL%"',
    'echo 已设为 强化',
    'goto launch',
    ':lv6',
    '<nul set /p "=6" > "%LEVEL%"',
    'echo 已设为 变态',
    'goto launch',
    ':launch',
    'start "" /D "%GAME%" "%GAME%\\FighterTester.exe"',
    'if errorlevel 1 goto launchfail',
    'exit',
    ':missing',
    'echo 找不到游戏目录: %GAME%',
    'pause',
    'exit',
    ':launchfail',
    'echo 启动失败，请检查 FighterTester.exe',
    'pause',
    'exit',
]

text = '\r\n'.join(lines) + '\r\n'
path.write_bytes(text.encode('gbk'))

raw = path.read_bytes()
decoded = raw.decode('gbk')
print('path:', path)
print('size:', len(raw), 'bytes')
print('CR:', raw.count(b'\r'), 'LF:', raw.count(b'\n'))
print('GBK chinese:', 'OK' if '死神VS火影' in decoded else 'BROKEN')
print('CRLF-only:', raw.count(b'\r') == raw.count(b'\n'))
print('--- first 5 lines ---')
for line in decoded.splitlines()[:5]:
    print(repr(line))
