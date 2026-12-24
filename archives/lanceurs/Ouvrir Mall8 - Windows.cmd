@echo off
setlocal
set "MALL8_HOME=%~dp0..\..\local\mall8\Windows\Lot1-Development-v9"
if not exist "%MALL8_HOME%\Mall8Escalator.exe" (
    echo Travee de reference V9 introuvable dans "%MALL8_HOME%".
    if /i not "%~1"=="--check" pause
    exit /b 1
)
echo Mall8 - Travee de reference V9
if /i "%~1"=="--check" exit /b 0
start "Mall8 - Travee V9" /D "%MALL8_HOME%" "%MALL8_HOME%\Mall8Escalator.exe" /Game/Mall8/Production/Lot1 -d3d11 -windowed -ResX=1280 -ResY=720 %*
exit /b %errorlevel%
