[CmdletBinding()]
param(
    [ValidateSet('Development', 'Shipping')]
    [string] $Configuration = 'Development',
    [ValidateSet('Scene', 'Package', 'All')]
    [string] $Step = 'All',
    [string] $Engine = 'local\ue\Engine',
    [switch] $Iterate,
    [switch] $ReuseBinaries,
    [ValidateSet('v2', 'v3', 'v4', 'v5', 'v6', 'v7', 'v8', 'v9')]
    [string] $Revision = 'v2'
)

$ErrorActionPreference = 'Stop'
if (($Revision -notin 'v2', 'v3') -and !$Iterate) { throw "La fabrication $Revision requiert -Iterate." }
$projectRoot = Split-Path -Parent $PSScriptRoot
$mall8Root = Split-Path -Parent $projectRoot
$project = Join-Path $projectRoot 'Mall8Escalator.uproject'
$map = '/Game/Mall8/Production/Lot1'
$sceneTool = Join-Path $PSScriptRoot 'CreateMall8Lot1.py'
$revisionSuffix = if ($Iterate) { "-$Revision" } else { '' }
$logs = Join-Path $mall8Root "Logs\Production-Lot1$revisionSuffix"
$scratch = Join-Path $mall8Root 'Cache\Production\Temp'
$staged = Join-Path $mall8Root "Stage-Production-Lot1-$Configuration$revisionSuffix"
$archive = Join-Path $mall8Root "Windows\Lot1-$Configuration$revisionSuffix"
$dotnet = Join-Path $Engine 'Binaries\ThirdParty\DotNet\10.0\win-x64\dotnet.exe'
$ubt = Join-Path $Engine 'Binaries\DotNET\UnrealBuildTool\UnrealBuildTool.dll'
$uat = Join-Path $Engine 'Build\BatchFiles\RunUAT.bat'
$editor = Join-Path $Engine 'Binaries\Win64\UnrealEditor-Cmd.exe'
foreach ($required in @($project, $dotnet, $ubt, $uat, $editor)) {
    if (!(Test-Path -LiteralPath $required -PathType Leaf)) { throw "Fichier requis introuvable - $required" }
}
New-Item -ItemType Directory -Force -Path $logs, $scratch | Out-Null
$env:UE_SDKS_ROOT = Join-Path $mall8Root 'Fabrication\VC2022\AutoSDK'
$env:WASM_EMSDK_ROOT = 'local\emsdk'
[Environment]::SetEnvironmentVariable('TEMP', $scratch, 'Process')
[Environment]::SetEnvironmentVariable('TMP', $scratch, 'Process')
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath', (Join-Path $mall8Root 'Cache\DDC'), 'Process')
[Environment]::SetEnvironmentVariable('UE-ZenDataPath', (Join-Path $mall8Root 'Cache\Zen'), 'Process')

function Invoke-VerifiedProcess {
    param([string] $Program, [string[]] $Arguments, [string] $Log)
    Write-Output "Journal $Log"
    & $Program @Arguments > $Log 2>&1
    if ($LASTEXITCODE -ne 0) {
        Get-Content -LiteralPath $Log -Tail 30
        throw "Échec de $([IO.Path]::GetFileName($Program)) avec le code $LASTEXITCODE"
    }
}

$compileOptions = @(
    "-Project=$project", '-WaitMutex', '-NoPCH', '-NoHotReloadFromIDE', '-NoUBA', '-NoUBALocal',
    '-Compiler=VisualStudio2022', '-CompilerVersion=14.44.35230', '-MaxParallelActions=2'
)

if ($ReuseBinaries) {
    $buildInputs = @((Get-Item -LiteralPath $project))
    $buildInputs += Get-ChildItem -LiteralPath (Join-Path $projectRoot 'Source'), (Join-Path $projectRoot 'Config') -Recurse -File
    $newestInput = ($buildInputs | Sort-Object LastWriteTimeUtc -Descending | Select-Object -First 1).LastWriteTimeUtc
    $binaries = Join-Path $projectRoot 'Binaries\Win64'
    $editorReceipt = Get-Item -LiteralPath (Join-Path $binaries 'Mall8EscalatorEditor.target')
    $gameName = if ($Configuration -eq 'Shipping') { 'Mall8Escalator-Win64-Shipping' } else { 'Mall8Escalator' }
    $gameReceipt = Get-Item -LiteralPath (Join-Path $binaries "$gameName.target")
    foreach ($binary in 'UnrealEditor-Mall8Escalator.dll', "$gameName.exe") {
        if (!(Test-Path -LiteralPath (Join-Path $binaries $binary) -PathType Leaf)) { throw "Binaire réutilisable introuvable - $binary" }
    }
    if ($editorReceipt.LastWriteTimeUtc -lt $newestInput -or $gameReceipt.LastWriteTimeUtc -lt $newestInput) {
        throw 'Les entrées natives ont changé. Relancer la fabrication avec compilation.'
    }
    Write-Output 'Binaires natifs existants repris pour une révision de contenu.'
}

if ($Step -in 'Scene', 'All') {
    if (!(Test-Path -LiteralPath $sceneTool -PathType Leaf)) { throw "Générateur introuvable - $sceneTool" }
    if (!$ReuseBinaries) {
        Invoke-VerifiedProcess $dotnet (@($ubt, 'Mall8EscalatorEditor', 'Win64', 'Development') + $compileOptions) (Join-Path $logs 'editor-ubt.log')
    }
    $generateLog = Join-Path $logs 'generation-unreal.log'
    Invoke-VerifiedProcess $editor @(
        $project, '-run=pythonscript', "-script=$sceneTool", '-Multiprocess', '-NullRHI',
        '-NoSound', '-NoP4', '-Unattended', '-stdout', '-DisablePlugins=AllToolsets', "-abslog=$generateLog"
    ) (Join-Path $logs 'generation-console.log')
    if (!(Select-String -LiteralPath $generateLog -SimpleMatch 'MALL8_LOT1_READY' -Quiet)) {
        throw "Le générateur n'a pas confirmé la sauvegarde de la travée."
    }
}

if ($Step -in 'Package', 'All') {
    if (!(Test-Path -LiteralPath (Join-Path $projectRoot 'Content\Mall8\Production\Lot1.umap') -PathType Leaf)) {
        throw 'La carte de la travée doit être générée avant le paquet Windows.'
    }
    if (!$ReuseBinaries) {
        $runtimeOptions = $compileOptions + @('-NoDebugInfo', '-NoLinkerDebugInfo', '-NoPDB')
        Invoke-VerifiedProcess $dotnet (@($ubt, 'Mall8Escalator', 'Win64', $Configuration) + $runtimeOptions) (Join-Path $logs "$Configuration-ubt.log")
    }
    $packageOptions = @(
        'BuildCookRun', "-project=$project", '-target=Mall8Escalator', '-platform=Win64',
        '-clientarchitecture=x64', "-clientconfig=$Configuration", '-skipbuild', '-nocompileeditor',
        '-cook', "-map=$map", '-stage', '-pak', '-iostore', '-package', '-archive', '-prereqs',
        "-stagingdirectory=$staged", "-archivedirectory=$archive", '-NoP4', '-unattended', '-utf8output'
    )
    if ($Iterate) {
        # Use the same Windows cook cache, but build a complete package in a fresh stage.
        $packageOptions += '-iterativecooking'
    }
    Invoke-VerifiedProcess $uat $packageOptions (Join-Path $logs "$Configuration-package.log")
    $launchers = @(Get-ChildItem -LiteralPath $archive -Filter 'Mall8Escalator.exe' -File -Recurse |
        Where-Object { $_.DirectoryName -notlike '*\Binaries\*' })
    if ($launchers.Count -ne 1) { throw "Le paquet doit fournir un seul lanceur Mall8Escalator.exe dans $archive." }
    Write-Output $launchers[0].FullName
}
