@echo off
set "DIR=%~dp0bvn_patched_game"
set "APP=%APPDATA%\net.play5d.obvn\Local Store"
:menu
cls
echo ================================
echo   死神VS火影 - 日志查看
echo ================================
echo   1. AI 决策日志 (ai_debug.log)
echo   2. 输入诊断日志 (input_debug.log)
echo   0. 退出
echo.
set /p c=请选择 1/2/0 :
if "%c%"=="1" goto ai
if "%c%"=="2" goto input
if "%c%"=="0" exit
goto menu
:ai
set "LOG=%DIR%\ai_debug.log"
if not exist "%LOG%" set "LOG=%APP%\ai_debug.log"
goto show
:input
set "LOG=%DIR%\input_debug.log"
if not exist "%LOG%" set "LOG=%APP%\input_debug.log"
goto show
:show
if not exist "%LOG%" (
  echo 还没生成该日志：先完全退出游戏，重启后玩一局再看。
  pause
  exit /b
)
echo 日志位置：%LOG%
notepad "%LOG%"
exit
