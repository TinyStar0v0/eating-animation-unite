@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Checking build environment...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\check-env.ps1"
echo.
pause
