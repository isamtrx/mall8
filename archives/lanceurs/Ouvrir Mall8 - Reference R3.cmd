@echo off
setlocal
set "MALL8_HOME=%~dp0..\..\local\mall8\Windows\Demo-R3"
if not exist "%MALL8_HOME%\Mall8Escalator.exe" (
    echo Mall8 Demo R3 introuvable dans "%MALL8_HOME%".
    if /i not "%~1"=="--check" pause
    exit /b 1
)
echo Mall8 Demo R3 - /Game/Mall8/Demo/Mall8Demo
if /i "%~1"=="--check" exit /b 0
start "Mall8 - Demo R3" /D "%MALL8_HOME%" "%MALL8_HOME%\Mall8Escalator.exe" /Game/Mall8/Demo/Mall8Demo -d3d11 -windowed -ResX=1280 -ResY=720 %*
exit /b %errorlevel%
