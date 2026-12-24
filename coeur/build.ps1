# Validates the sheets, compiles the core without Unreal, runs the tests and the draw analysis.
[CmdletBinding()]
param(
    [string] $Toolchain = "$PSScriptRoot\..\local\mall8\Fabrication\VC2022\AutoSDK\HostWin64\Win64",
    [string] $Msvc = '14.44.35230',
    [string] $WindowsSdk = '10.0.26100.0',
    [string] $Module = "$PSScriptRoot\..\local\mall8\Escalator\Source\Mall8Escalator",
    [string] $Catalogue = "$PSScriptRoot\..\local\mall8\Escalator\SourceArt\Production\Anomalies"
)

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$build = Join-Path $root 'build'
$vc = Join-Path $Toolchain "VS2022\$Msvc"
$kits = Join-Path $Toolchain 'Windows Kits\10'
$cl = Join-Path $vc 'bin\Hostx64\x64\cl.exe'
if (!(Test-Path -LiteralPath $cl)) { throw "Compilateur introuvable - $cl" }
New-Item -ItemType Directory -Force -Path $build, "$build\tmp", "$build\obj-test", "$build\obj-analyse" | Out-Null
$env:TMP = "$build\tmp"
$env:TEMP = "$build\tmp"
$env:INCLUDE = @("$vc\include", "$kits\Include\$WindowsSdk\ucrt", "$kits\Include\$WindowsSdk\um", "$kits\Include\$WindowsSdk\shared") -join ';'
$env:LIB = @("$vc\lib\x64", "$kits\Lib\$WindowsSdk\ucrt\x64", "$kits\Lib\$WindowsSdk\um\x64") -join ';'

python -I "$root\tools\catalogue.py" $Catalogue "$build\catalogue_gen.h"
if ($LASTEXITCODE -ne 0) { throw 'Fiches d''anomalie invalides.' }

$sources = @(Get-ChildItem "$Module\mall8\*.cpp" | ForEach-Object FullName) + @("$root\src\file_storage.cpp")
$common = @('/nologo', '/std:c++17', '/W4', '/WX', '/O2', '/utf-8', '/EHsc', '/DMALL8_DEV=1', "/I$Module", "/I$root\include", "/I$build")

& $cl @common @sources "$root\tests\test_core.cpp" "/Fo$build\obj-test\" "/Fe$build\test_core.exe"
if ($LASTEXITCODE -ne 0) { throw 'Compilation des tests en échec.' }
& $cl @common @sources "$root\tests\analyse.cpp" "/Fo$build\obj-analyse\" "/Fe$build\analyse.exe"
if ($LASTEXITCODE -ne 0) { throw 'Compilation de l''analyse en échec.' }

# The player build must also compile with the development tools absent.
New-Item -ItemType Directory -Force -Path "$build\obj-player" | Out-Null
& $cl /nologo /std:c++17 /W4 /WX /O2 /utf-8 /EHsc /c "/I$Module" "/I$root\include" @sources "/Fo$build\obj-player\"
if ($LASTEXITCODE -ne 0) { throw 'Compilation joueur en échec.' }

& "$build\test_core.exe" "$build\save-test" | Tee-Object -FilePath "$build\tests.txt"
if ($LASTEXITCODE -ne 0) { throw 'Tests en échec.' }
& "$build\analyse.exe" | Tee-Object -FilePath "$build\analyse.txt"
if ($LASTEXITCODE -ne 0) { throw 'Analyse en échec.' }
