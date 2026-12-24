# Validates the canonical module sources, compiles the editor module and runs Mall8.Core in the engine.
# Refuses to start while anything else builds or edits MALL8. Does not rewrite the module or its build rules.
[CmdletBinding()]
param(
    [string] $Mall8 = "$PSScriptRoot\..\..\local\mall8",
    [string] $Engine = "$PSScriptRoot\..\..\local\ue\Engine",
    [double] $MinimumCommitGB = 6,
    [switch] $CheckOnly
)

$ErrorActionPreference = 'Stop'
$core = Split-Path -Parent $PSScriptRoot
$projectRoot = Join-Path $Mall8 'Escalator'
$project = Join-Path $projectRoot 'Mall8Escalator.uproject'
$module = Join-Path $projectRoot 'Source\Mall8Escalator'
$buildCs = Join-Path $module 'Mall8Escalator.Build.cs'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$logs = Join-Path $Mall8 "Logs\Coeur-$stamp"

# 1. Nobody else may be working in the project.
$busy = @(Get-CimInstance Win32_Process | Where-Object {
        $_.ProcessId -ne $PID -and $_.CommandLine -match 'Mall8Escalator' -and
        $_.Name -match '^(dotnet|cl|link|UnrealEditor|UnrealEditor-Cmd|AutomationTool)(\.exe)?$' })
if ($busy.Count -gt 0) {
    $busy | ForEach-Object { Write-Output "En cours : $($_.Name) $($_.ProcessId) depuis $($_.CreationDate.ToString('HH:mm'))" }
    throw 'Une autre compilation ou un éditeur travaille sur MALL8. Rien n''a été modifié.'
}
$recent = Get-ChildItem $module, (Join-Path $projectRoot 'Tools') -Recurse -File |
    Where-Object FullName -notmatch '__pycache__' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
Write-Output "Dernière écriture dans les sources : $($recent.Name) à $($recent.LastWriteTime.ToString('dd/MM HH:mm'))"
$canonical = @(
    'mall8\director.cpp', 'mall8\draw.cpp', 'mall8\floor.cpp', 'mall8\gate.cpp', 'mall8\save.cpp',
    'mall8\director.h', 'mall8\draw.h', 'mall8\floor.h', 'mall8\gate.h', 'mall8\save.h',
    'Mall8RunSubsystem.cpp', 'Mall8RunSubsystem.h', 'Mall8SlotStorage.cpp', 'Mall8SlotStorage.h', 'Mall8CoreTests.cpp',
    'Mall8DemoStage.cpp', 'Mall8DemoStage.h'
)
$missing = @($canonical | Where-Object { !(Test-Path -LiteralPath (Join-Path $module $_) -PathType Leaf) })
if ($missing.Count -gt 0) { throw "Sources canoniques absentes du module : $($missing -join ', ')" }
$rules = Get-Content -LiteralPath $buildCs -Raw
if ([regex]::Matches($rules,'PrivateIncludePaths\.Add\(ModuleDirectory\)').Count -ne 1 -or
    [regex]::Matches($rules,'PrivateDefinitions\.Add\("MALL8_DEV=1"\)').Count -ne 1) {
    throw 'Contrat de compilation du module absent ou dupliqué.'
}
if ($CheckOnly) { Write-Output 'Sources et configuration vérifiées. Aucune compilation demandée.'; return }
$free = (Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory / 1MB
if ($free -lt $MinimumCommitGB) {
    throw ('Mémoire engageable insuffisante : {0:N1} Go libres, {1} Go demandés.' -f $free, $MinimumCommitGB)
}
New-Item -ItemType Directory -Force -Path $logs | Out-Null
$env:UE_SDKS_ROOT = Join-Path $Mall8 'Fabrication\VC2022\AutoSDK'
$scratch = Join-Path $Mall8 'Cache\Coeur\Temp'
New-Item -ItemType Directory -Force -Path $scratch | Out-Null
$env:TEMP = $scratch
$env:TMP = $scratch
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath', (Join-Path $Mall8 'Cache\DDC'), 'Process')
[Environment]::SetEnvironmentVariable('UE-ZenDataPath', (Join-Path $Mall8 'Cache\Zen'), 'Process')
$dotnet = Join-Path $Engine 'Binaries\ThirdParty\DotNet\10.0\win-x64\dotnet.exe'
$ubt = Join-Path $Engine 'Binaries\DotNET\UnrealBuildTool\UnrealBuildTool.dll'
& $dotnet $ubt Mall8EscalatorEditor Win64 Development "-Project=$project" -NoPCH -NoHotReloadFromIDE `
    -NoUBA -NoUBALocal '-Compiler=VisualStudio2022' '-CompilerVersion=14.44.35230' '-MaxParallelActions=1' `
    > (Join-Path $logs 'editor-ubt.log') 2>&1
if ($LASTEXITCODE -ne 0) {
    Get-Content (Join-Path $logs 'editor-ubt.log') -Tail 40
    throw 'La compilation du module a échoué.'
}
Write-Output 'Compilation du module éditeur réussie.'
# 4. Run the engine test. The sources stay in place: they compiled.
$testLog = Join-Path $logs 'automation.log'
& (Join-Path $Engine 'Binaries\Win64\UnrealEditor-Cmd.exe') $project '-ExecCmds=Automation RunTests Mall8.Core' `
    '-TestExit=Automation Test Queue Empty' -Unattended -NullRHI -NoSound -NoP4 -stdout `
    '-DisablePlugins=AllToolsets' "-UserDir=$logs/User" "-abslog=$testLog" > (Join-Path $logs 'automation-console.log') 2>&1
if ($LASTEXITCODE -ne 0) { throw "Échec de l'éditeur de recette ($LASTEXITCODE)." }
$result = Select-String -LiteralPath $testLog -Pattern 'Test Completed\. Result=\{(\w+)\}.*Mall8\.Core' | Select-Object -Last 1
if (!$result -or $result.Matches[0].Groups[1].Value -ne 'Success') {
    throw "Le test moteur Mall8.Core n'a pas réussi. Journal : $testLog"
}
Write-Output "Mall8.Core réussi dans Unreal. Journal : $testLog"
