# -*- coding: utf-8 -*-
"""更新桌面启动器：默认 Godot HD 版，保留旧 SWF 备选。严格 GBK + CRLF。"""
from pathlib import Path

content = r'''@echo off
chcp 936 >nul
set "NEW=E:\xmanbian\games_local\bvn_godot\build\死神VS火影HD.exe"
set "OLDG=E:\xmanbian\games_local\bvn_patched_game"
if not exist "%NEW%" goto missing
:menu
cls
echo ==================================
echo   死神VS火影 - HD 重制版 (Godot)
echo ==================================
echo   1. 开始游戏 (选人/对战/双人)
echo   2. 观战模式 (满级AI炫技)
echo   3. 旧版 SWF (怀旧)
echo   0. 退出
echo.
set /p c=请选择 1/2/3/0 :
if "%c%"=="1" goto new
if "%c%"=="2" goto watch
if "%c%"=="3" goto old
if "%c%"=="0" exit
goto menu
:new
start "" "%NEW%"
exit
:watch
start "" "%NEW%" --watch
exit
:old
start "" /D "%OLDG%" "%OLDG%\FighterTester.exe"
exit
:missing
echo 找不到新引擎版: %NEW%
echo 请先运行导出脚本生成 exe
pause
exit
'''

p = Path(r"C:\Users\Public\Desktop\死神VS火影.bat")
data = content.replace("\n", "\r\n").encode("gbk")
p.write_bytes(data)
print("written GBK+CRLF", len(data), "bytes ->", p)
