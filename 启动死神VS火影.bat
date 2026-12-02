@echo off
chcp 65001 >nul
cd /d "%~dp0bvn_patched_game"
start "" "FighterTester.exe"
exit
