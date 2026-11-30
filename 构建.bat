@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 开始构建（Fabric + NeoForge），首次会下载依赖，可能要好几分钟...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\build.ps1" %*
echo.
pause
