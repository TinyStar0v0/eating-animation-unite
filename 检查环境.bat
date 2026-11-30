@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在自检构建环境...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\check-env.ps1"
echo.
pause
