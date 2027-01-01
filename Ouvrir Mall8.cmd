@echo off
rem Un seul bouton : installe la demo dans "jeu\" a cote de ce fichier si besoin, puis la lance.
rem Si une demo plus recente (Demo-R12) est deja dans "jeu\", c'est elle qui s'ouvre. Le depot public contient R7.
rem Tout est dans ce depot (dossier "installation") : aucun telechargement, aucun autre disque.
rem   --check   : dit si le jeu est installe, sans rien installer ni lancer
rem   --install : installe sans lancer
setlocal
set "VERSION=Demo-R7"
set "ARCHIVE=Mall8-Demo-R7.zip"
set "SHA=c98d8881ba003b83450d3501bc1cd0312103c49d07020d6a208d6ddc551b3a7b"
set "ICI=%~dp0"
set "PARTIES=%ICI%installation\%ARCHIVE%"
set "JEU=%ICI%jeu"
set "MALL8_HOME=%JEU%\%VERSION%"
set "ZIP=%JEU%\%ARCHIVE%"
set "TMPDIR8=%JEU%\%VERSION%.partiel"
set "SYS=%SystemRoot%\System32"
set "NOM=Demo R7"

if not exist "%JEU%\Demo-R12\Mall8Escalator.exe" goto publique
set "MALL8_HOME=%JEU%\Demo-R12"
set "NOM=Demo R12"
goto installe

:publique

if exist "%MALL8_HOME%\Mall8Escalator.exe" goto installe
if /i "%~1"=="--check" goto absent

rem Double-clic dans le ZIP sans l'avoir extrait : tout irait dans un dossier temporaire.
echo "%ICI%" | "%SYS%\findstr.exe" /i /l /c:".zip" >nul && goto nonextrait
if not exist "%SYS%\tar.exe" goto tropvieux
if not exist "%JEU%" mkdir "%JEU%"
if not exist "%JEU%" goto ecriture

echo Mall8 n'est pas encore installe. Installation dans :
echo   "%MALL8_HOME%"
echo Il faut environ 1,2 Go libres. A ne faire qu'une fois.
echo.
for %%P in (001 002 003 004 005) do if not exist "%PARTIES%.%%P" goto incomplet
echo [1/3] Assemblage...
copy /b /y "%PARTIES%.001"+"%PARTIES%.002"+"%PARTIES%.003"+"%PARTIES%.004"+"%PARTIES%.005" "%ZIP%" >nul
if errorlevel 1 goto ecriture

echo [2/3] Verification...
"%SYS%\certutil.exe" -hashfile "%ZIP%" SHA256 | "%SYS%\findstr.exe" /i /x "%SHA%" >nul
if errorlevel 1 goto abime
echo [3/3] Decompression...
if exist "%TMPDIR8%" rmdir /s /q "%TMPDIR8%"
mkdir "%TMPDIR8%"
"%SYS%\tar.exe" -x -f "%ZIP%" -C "%TMPDIR8%"
if errorlevel 1 goto ecriture
if not exist "%TMPDIR8%\Mall8Escalator.exe" goto ecriture
move "%TMPDIR8%" "%MALL8_HOME%" >nul
if errorlevel 1 goto ecriture
del "%ZIP%"
echo Installation terminee.
echo.

:installe
echo Mall8 %NOM% - /Game/Mall8/Demo/Mall8Demo
if /i "%~1"=="--check" exit /b 0
if /i "%~1"=="--install" exit /b 0
start "Mall8 - %NOM%" /D "%MALL8_HOME%" "%MALL8_HOME%\Mall8Escalator.exe" /Game/Mall8/Demo/Mall8Demo -d3d11 -windowed -ResX=1280 -ResY=720 %*
exit /b %errorlevel%

:absent
echo Mall8 Demo R7 n'est pas installe dans "%MALL8_HOME%". Lancez ce fichier sans option pour l'installer.
exit /b 1

:nonextrait
echo Ce fichier est encore dans un ZIP. Faites un clic droit sur le ZIP, "Extraire tout",
echo puis relancez "Ouvrir Mall8.cmd" depuis le dossier extrait.
goto echec

:tropvieux
echo Il faut Windows 10 version 1803 ou plus recent.
goto echec

:incomplet
echo Il manque des fichiers du jeu dans le dossier "installation".
echo Reprenez le depot complet : Code, Download ZIP, puis Extraire tout.
goto echec

:abime
del "%ZIP%"
echo Fichiers du jeu incomplets ou modifies, rien n'est installe. Reprenez un ZIP neuf du depot.
goto echec

:ecriture
echo Ecriture impossible dans "%JEU%". Verifiez la place libre et choisissez un dossier a vous, puis relancez.
goto echec

:echec
if /i not "%~1"=="--install" pause
exit /b 1
