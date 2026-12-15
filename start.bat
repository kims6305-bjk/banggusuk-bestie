@echo off
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
if not exist config.toml py -3 setup.py
py -3 bot.py
pause
