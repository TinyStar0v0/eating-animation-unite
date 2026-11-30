@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Building (Fabric + NeoForge + Forge). First run downloads dependencies and may take a while...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\build.ps1" %*
echo.
pause
