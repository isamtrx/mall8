@echo off
setlocal
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0..\.."
echo === Spec Kit et ASEF ===
python -B outils\verifier_speckit_asef.py
echo.
echo.
echo === Jeu ===
call "%~dp0..\..\Ouvrir Mall8.cmd" --check
echo.
if /i not "%~1"=="--check" pause
