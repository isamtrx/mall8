[CmdletBinding()]
param(
    [ValidateSet('Check', 'Stage', 'Editor', 'Scene', 'Game', 'Package', 'All', 'CopyCandidate')]
    [string] $Step = 'Check',
    [ValidatePattern('^[a-zA-Z0-9][a-zA-Z0-9_-]{0,40}$')]
    [string] $Session = 'r4',
    [ValidatePattern('^Demo-R[1-9][0-9]*$')]
    [string] $Release = 'Demo-R4',
    [string] $Evidence = 'local\dossiers\refonte-20261214',
    [string] $Engine = 'local\ue\Engine',
    [string] $PinnedSceneManifest,
    [ValidateRange(10,120)][int] $BuildTimeoutMinutes = 45,
    [ValidateRange(10,120)][int] $CookTimeoutMinutes = 75
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$mallRoot = Split-Path -Parent $projectRoot
$cache = Join-Path $mallRoot 'Cache\ProductionDemo'
$proof = [IO.Path]::GetFullPath($Evidence)
$sourceReady = Join-Path $proof 'source-prete.txt'
$archive = Join-Path (Join-Path $mallRoot 'Windows') $Release
$dotnet = Join-Path $Engine 'Binaries\ThirdParty\DotNet\10.0\win-x64\dotnet.exe'
$ubt = Join-Path $Engine 'Binaries\DotNET\UnrealBuildTool\UnrealBuildTool.dll'
$uat = Join-Path $Engine 'Binaries\DotNET\AutomationTool\AutomationTool.dll'
$editor = Join-Path $Engine 'Binaries\Win64\UnrealEditor-Cmd.exe'
$sdk = Join-Path $mallRoot 'Fabrication\VC2022\AutoSDK'
$map = '/Game/Mall8/Demo/Mall8Demo'
$projectName = 'Mall8Escalator.uproject'
$runRoot = Join-Path $cache $Session
$stagedProject = Join-Path $runRoot 'Escalator'
$project = Join-Path $stagedProject $projectName
$generator = Join-Path $stagedProject 'Tools\CreateMall8Demo.py'
$mapFile = Join-Path $stagedProject 'Content\Mall8\Demo\Mall8Demo.umap'
$buildStamp = Get-Date -Format 'yyyyMMdd-HHmmssfff'
$logs = Join-Path $runRoot "Journaux\$buildStamp"
$identity = Join-Path $runRoot 'entrees.json'
$compiler = Join-Path $sdk 'HostWin64\Win64\VS2022\14.44.35230\bin\Hostx64\x64\cl.exe'
$kit = Join-Path $sdk 'HostWin64\Win64\Windows Kits\10\Include\10.0.26100.0\um\Windows.h'
$sourcePaths = @($projectName, 'Build', 'Config', 'Content', 'Source', 'SourceArt', 'Tools')
$requiredSources = @(
    'Tools\CreateMall8Demo.py', 'Tools\Mall8DemoValidation.py', 'Source\Mall8Escalator\Mall8DemoCatalog.inl',
    'Source\Mall8Escalator\Mall8DemoMode.h', 'Source\Mall8Escalator\Mall8DemoMode.cpp',
    'Source\Mall8Escalator\Mall8DemoStage.h', 'Source\Mall8Escalator\Mall8DemoStage.cpp',
    'Source\Mall8Escalator\mall8\director.cpp',
    'Source\Mall8Escalator\Mall8RunSubsystem.cpp'
)

function Get-SourceFiles {
    param([string] $Root)
    foreach ($entry in $sourcePaths) {
        $path = Join-Path $Root $entry
        if (Test-Path -LiteralPath $path -PathType Leaf) {
            Get-Item -LiteralPath $path
        } else {
            Get-ChildItem -LiteralPath $path -Recurse -File | Where-Object { $_.Extension -ne '.pyc' }
        }
    }
}

function Get-Inventory {
    param([string] $Root, [IO.FileInfo[]] $Files)
    foreach ($file in ($Files | Sort-Object FullName)) {
        if ($file.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Entrée liée : $($file.FullName)" }
        [ordered]@{
            path = [IO.Path]::GetRelativePath($Root, $file.FullName).Replace('\', '/')
            size = $file.Length
            sha256 = (Get-FileHash -LiteralPath $file.FullName).Hash
        }
    }
}

function Assert-Inputs {
    & python -B -X utf8 (Join-Path $projectRoot 'SourceArt/Production/Anomalies/validate_catalogue.py') --require-bindings
    if ($LASTEXITCODE -ne 0) { throw 'Catalogue de production incomplet ou périmé.' }
    foreach ($source in $requiredSources) {
        $path = Join-Path $projectRoot $source
        if (!(Test-Path -LiteralPath $path -PathType Leaf)) { throw "Source de démo absente : $source" }
    }
    if (!(Test-Path -LiteralPath $sourceReady -PathType Leaf)) { throw "Feu de départ absent : $sourceReady" }
}

function Assert-ReadyManifest {
    param([object[]] $Inventory)
    $symbols = @('Tools/CreateMall8Demo.py', 'Source/Mall8Escalator/Mall8DemoMode.cpp', 'Source/Mall8Escalator/Mall8DemoStage.cpp')
    $seen = @{}
    foreach ($line in Get-Content -LiteralPath $sourceReady -Encoding UTF8) {
        if ($line -match '^([0-9a-fA-F]{64})\s+(.+)$') {
            $hash = $Matches[1].ToUpperInvariant()
            $path = [IO.Path]::GetRelativePath($projectRoot, [IO.Path]::GetFullPath($Matches[2].Trim())).Replace('\','/')
            if ($path -in $symbols) { $seen[$path] = $hash }
        }
    }
    foreach ($path in $symbols) {
        $entry = @($Inventory | Where-Object path -eq $path)
        if ($entry.Count -ne 1 -or $seen[$path] -cne $entry[0].sha256) {
            throw "La feuille de départ ne couvre pas les octets du bac : $path."
        }
    }
}

function Set-StagedDefaults {
    $ini = Join-Path $stagedProject 'Config\DefaultEngine.ini'
    $config = [IO.File]::ReadAllText($ini)
    foreach ($setting in @{
        GameDefaultMap = "$map.Mall8Demo"
        GlobalDefaultGameMode = '/Script/Mall8Escalator.Mall8DemoMode'
    }.GetEnumerator()) {
        $pattern = '(?m)^' + [regex]::Escape($setting.Key) + '[ \t]*=.*$'
        if ([regex]::Matches($config, $pattern).Count -ne 1) { throw "La configuration du bac attend une seule clé $($setting.Key)." }
        $config = [regex]::Replace($config, $pattern, "$($setting.Key)=$($setting.Value)")
    }
    [IO.File]::WriteAllText($ini, $config)
    $windowsIni = Join-Path $stagedProject 'Config\Windows\WindowsEngine.ini'
    $windowsConfig = [IO.File]::ReadAllText($windowsIni)
    $windowsMap = '(?m)^GameDefaultMap[ \t]*=.*$'
    if ([regex]::Matches($windowsConfig, $windowsMap).Count -ne 1) { throw 'Surcharge Windows de carte attendue.' }
    $windowsConfig = [regex]::Replace($windowsConfig, $windowsMap, "GameDefaultMap=$map.Mall8Demo")
    [IO.File]::WriteAllText($windowsIni, $windowsConfig)
    $gameIni = Join-Path $stagedProject 'Config\DefaultGame.ini'
    $gameConfig = [IO.File]::ReadAllText($gameIni)
    $mapList = '(?m)^\+MapsToCook=\(FilePath="/Game/Mall8/Escalator"\)[ \t]*\r?$'
    if ([regex]::Matches($gameConfig, $mapList).Count -ne 1) { throw 'Liste de cartes initiale inattendue.' }
    $gameConfig = [regex]::Replace($gameConfig, $mapList, ('+MapsToCook=(FilePath="{0}")' -f $map))
    [IO.File]::WriteAllText($gameIni, $gameConfig)
    $windowsGame = Join-Path $stagedProject 'Config/Windows/WindowsGame.ini'
    $config = [IO.File]::ReadAllText($windowsGame)
    $pattern = '(?m)^\+MapsToCook=\(FilePath="/Game/Mall8/Production/Lot1"\)[ \t]*\r?$'
    if ([regex]::Matches($config, $pattern).Count -ne 1) { throw 'Profil Windows Lot1 inattendu.' }
    [IO.File]::WriteAllText($windowsGame, [regex]::Replace($config, $pattern, ('+MapsToCook=(FilePath="{0}")' -f $map)))
}

function Write-Json {
    param([string] $Path, $Value)
    $Value | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $Path -Encoding utf8
}

function Initialize-StagedProject {
    Assert-Inputs
    if (Test-Path -LiteralPath $identity) { throw "La session $Session existe déjà. Reprendre par étape, ou choisir une session neuve après un changement de sources." }
    $files = @(Get-SourceFiles $projectRoot)
    $original = @(Get-Inventory $projectRoot $files)
    Assert-ReadyManifest $original
    foreach ($file in $files) {
        $relative = [IO.Path]::GetRelativePath($projectRoot, $file.FullName)
        $destination = Join-Path $stagedProject $relative
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $destination) | Out-Null
        Copy-Item -LiteralPath $file.FullName -Destination $destination -ErrorAction Stop
    }
    $copy = @(Get-Inventory $stagedProject @(Get-SourceFiles $stagedProject))
    if ((ConvertTo-Json -InputObject $original -Depth 5 -Compress) -cne (ConvertTo-Json -InputObject $copy -Depth 5 -Compress)) {
        throw 'Entrées modifiées pendant la copie. Utiliser une nouvelle session quand la source est stabilisée.'
    }
    Set-StagedDefaults
    $defaults = [ordered]@{}
    foreach ($path in 'Config/DefaultEngine.ini','Config/DefaultGame.ini','Config/Windows/WindowsEngine.ini','Config/Windows/WindowsGame.ini') {
        $defaults[$path] = (Get-FileHash -LiteralPath (Join-Path $stagedProject $path)).Hash
    }
    Write-Json $identity ([ordered]@{
        started = (Get-Date).ToString('o')
        sourceReady = $sourceReady
        sourceReadySha256 = (Get-FileHash -LiteralPath $sourceReady).Hash
        stagedDefaultsSha256 = $defaults
        files = $original
    })
    "Copie isolée $stagedProject · $($original.Count) fichiers"
}

function Assert-StagedProject {
    if (!(Test-Path -LiteralPath $identity -PathType Leaf)) { throw "Copier d’abord les entrées avec -Step Stage -Session $Session." }
    $manifest = Get-Content -LiteralPath $identity -Raw | ConvertFrom-Json
    Assert-ReadyManifest @($manifest.files)
    # Scene generation may write assets in its own staged Content. Source/config are pinned.
    foreach ($entry in $manifest.files | Where-Object { $_.path -notlike 'Content/*' }) {
        $live = Join-Path $projectRoot $entry.path
        $copy = Join-Path $stagedProject $entry.path
        $expected = $manifest.stagedDefaultsSha256.($entry.path)
        if (!$expected) { $expected = $entry.sha256 }
        if ((Get-FileHash -LiteralPath $live).Hash -cne $entry.sha256) {
            throw "Entrée source modifiée : $($entry.path). Recréer la session."
        }
        # The completed cook rewrites these ordering logs in the staged project.
        if ($Step -eq 'CopyCandidate' -and $entry.path -in 'Build/Windows/FileOpenOrder/CookerOpenOrder.log',
            'Build/Windows/FileOpenOrder/EditorOpenOrder.log') { continue }
        if ((Get-FileHash -LiteralPath $copy).Hash -cne $expected) {
            throw "Entrée du bac modifiée : $($entry.path). Recréer la session."
        }
    }
    $known = @($manifest.files | Where-Object { $_.path -notlike 'Content/*' } | ForEach-Object path)
    $current = @(Get-SourceFiles $projectRoot | ForEach-Object { [IO.Path]::GetRelativePath($projectRoot, $_.FullName).Replace('\','/') } |
        Where-Object { $_ -notlike 'Content/*' })
    if (Compare-Object $known $current) { throw 'Ensemble des entrées source modifié. Recréer la session.' }
}

function Get-HeavyProcesses {
    Get-CimInstance Win32_Process | Where-Object {
        $_.Name -match '^(UnrealEditor(?:-Cmd)?|UnrealBuildTool|UnrealPak|AutomationTool|ShaderCompileWorker|cl|link|Mall8Escalator)\.exe$' -or
        ($_.Name -eq 'dotnet.exe' -and $_.CommandLine -match 'UnrealBuildTool\.dll|AutomationTool\.dll')
    }
}

function Invoke-DemoTool {
    param([string] $Name, [string] $Program, [string[]] $ToolArgs, [int] $TimeoutMinutes)
    $busy = @(Get-HeavyProcesses)
    if ($busy.Count -gt 0) { throw "Outil lourd déjà actif : $(($busy | ForEach-Object { "$($_.Name)#$($_.ProcessId)" }) -join ', ')" }
    $memory = Get-CimInstance Win32_OperatingSystem
    if ($memory.FreePhysicalMemory -lt 900MB/1KB -or $memory.FreeVirtualMemory -lt 4GB/1KB) {
        throw 'Mémoire avant lancement insuffisante (0,9 Gio physique et 4 Gio engageables requis).'
    }
    $info = [Diagnostics.ProcessStartInfo]::new($Program)
    $info.WorkingDirectory = $stagedProject
    $info.UseShellExecute = $false
    $info.CreateNoWindow = $true
    $info.RedirectStandardOutput = $true
    $info.RedirectStandardError = $true
    foreach ($argument in $ToolArgs) { [void] $info.ArgumentList.Add($argument) }
    foreach ($entry in @{
        TEMP = 'Temp'; TMP = 'Temp'; DOTNET_CLI_HOME = 'Dotnet'
        LOCALAPPDATA = 'LocalAppData'; APPDATA = 'AppData'; uebp_EngineSavedFolder = 'AutomationSaved'
        'UE-LocalDataCachePath' = 'DDC'; 'UE-ZenDataPath' = 'Zen'
    }.GetEnumerator()) {
        $folder = Join-Path $cache $entry.Value
        New-Item -ItemType Directory -Force -Path $folder | Out-Null
        $info.Environment[$entry.Key] = $folder
    }
    $uatLogs = Join-Path $logs 'UAT'
    New-Item -ItemType Directory -Force -Path $uatLogs | Out-Null
    $info.Environment['uebp_LogFolder'] = $uatLogs
    $info.Environment['uebp_FinalLogFolder'] = $uatLogs
    $info.Environment['UE_SDKS_ROOT'] = $sdk
    $info.Environment['UE-SharedDataCachePath'] = 'None'
    $info.Environment['DOTNET_CLI_TELEMETRY_OPTOUT'] = '1'
    $stdout = Join-Path $logs "$Name.stdout.txt"
    $stderr = Join-Path $logs "$Name.stderr.txt"
    $trace = Join-Path $logs "$Name.memoire.csv"
    'time,availablePhysicalKiB,availableCommitKiB' | Set-Content -LiteralPath $trace -Encoding utf8
    $receipt = [ordered]@{ name = $Name; executable = $Program; arguments = $ToolArgs; stdout = $stdout; stderr = $stderr; telemetry = $trace
        started = (Get-Date).ToString('o'); timeoutMinutes = $TimeoutMinutes }
    $receiptPath = Join-Path $logs "$Name.execution.json"
    Write-Json $receiptPath $receipt
    "Démarrage $Name · $stdout"
    $outStream = [IO.File]::Create($stdout)
    $errStream = [IO.File]::Create($stderr)
    $process = $null
    try {
        $process = [Diagnostics.Process]::Start($info)
        $receipt['pid'] = $process.Id
        Write-Json $receiptPath $receipt
        $pumpOut = $process.StandardOutput.BaseStream.CopyToAsync($outStream)
        $pumpErr = $process.StandardError.BaseStream.CopyToAsync($errStream)
        $deadline = (Get-Date).AddMinutes($TimeoutMinutes)
        $low = 0
        while (!$process.WaitForExit(8000)) {
            $memory = Get-CimInstance Win32_OperatingSystem
            Add-Content -LiteralPath $trace "$(Get-Date -Format o),$($memory.FreePhysicalMemory),$($memory.FreeVirtualMemory)"
            if ($memory.FreeVirtualMemory -lt 1700MB/1KB) { $low++ } else { $low = 0 }
            if ((Get-Date) -ge $deadline) { throw "Délai dépassé : $Name" }
            if ($low -ge 3) { throw "Arrêt $Name après trois mesures sous 1,66 Gio engageables." }
        }
        [void] [Threading.Tasks.Task]::WaitAll(@($pumpOut, $pumpErr), 15000)
        $receipt['exitCode'] = $process.ExitCode
        if ($process.ExitCode -ne 0) { throw "$Name se termine avec le code $($process.ExitCode). Voir $stdout et $stderr." }
    } catch {
        $receipt['problem'] = $_.Exception.Message
        throw
    } finally {
        if ($process) {
            if (!$process.HasExited) { $process.Kill($true); [void] $process.WaitForExit(10000) }
            $process.Dispose()
        }
        $errStream.Dispose()
        $outStream.Dispose()
        $receipt['completed'] = (Get-Date).ToString('o')
        Write-Json $receiptPath $receipt
    }
}

function Confirm-Artifact {
    param([string] $Root)
    $launchers = @(Get-ChildItem -LiteralPath $Root -Filter 'Mall8Escalator.exe' -File -Recurse |
        Where-Object DirectoryName -notlike '*\Binaries\*')
    if ($launchers.Count -ne 1) { throw "Un seul lanceur autonome attendu dans $Root." }
    $folder = $launchers[0].Directory.FullName
    foreach ($item in @('Mall8Escalator/Binaries/Win64/Mall8Escalator.exe', 'Mall8Escalator/Content/Paks')) {
        if (!(Test-Path -LiteralPath (Join-Path $folder $item))) { throw "Paquet incomplet : $item" }
    }
    $containers = @(Get-ChildItem -LiteralPath (Join-Path $folder 'Mall8Escalator/Content/Paks') -File)
    foreach ($suffix in '.pak', '.utoc', '.ucas') {
        if (!($containers | Where-Object Extension -eq $suffix)) { throw "Paquet sans conteneur $suffix." }
    }
    $folder
}

foreach ($file in @((Join-Path $projectRoot $projectName), $dotnet, $ubt, $uat, $editor, $compiler, $kit)) {
    if (!(Test-Path -LiteralPath $file -PathType Leaf)) { throw "Outil ou projet introuvable : $file" }
}

if ($Step -eq 'Check') {
    [pscustomobject]@{
        toolchainPresent = $true; sourceReady = (Test-Path -LiteralPath $sourceReady -PathType Leaf)
        missingSources = @($requiredSources | Where-Object { !(Test-Path -LiteralPath (Join-Path $projectRoot $_) -PathType Leaf) })
        staged = (Test-Path -LiteralPath $identity -PathType Leaf); destination = $archive
    } | ConvertTo-Json
    return
}

Assert-Inputs
New-Item -ItemType Directory -Force -Path $cache | Out-Null
# Exclusive handle covers all phases with this workspace, including attempts in other sessions.
try {
    $lock = [IO.File]::Open((Join-Path $cache 'fabrication.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
} catch { throw 'Un autre processus tient le bac ProductionDemo.' }
try {
    New-Item -ItemType Directory -Force -Path $logs | Out-Null
    if ($Step -eq 'Stage' -or ($Step -eq 'All' -and !(Test-Path -LiteralPath $identity))) { Initialize-StagedProject }
    if ($Step -eq 'Stage') { return }
    Assert-StagedProject
    $options = @("-Project=$project", '-WaitMutex', '-NoPCH', '-NoHotReloadFromIDE', '-NoUBA', '-NoUBALocal',
        '-Compiler=VisualStudio2022', '-CompilerVersion=14.44.35230', '-MaxParallelActions=1')
    $editorOutput = Join-Path $stagedProject 'Binaries\Win64\UnrealEditor-Mall8Escalator.dll'
    $gameBinary = Join-Path $stagedProject 'Binaries\Win64\Mall8Escalator.exe'
    $gameReceipt = Join-Path $stagedProject 'Binaries\Win64\Mall8Escalator.target'

    $sceneReceipt = Join-Path $runRoot 'carte.json'

    if ($Step -in 'Editor','All') {
        Invoke-DemoTool 'editor' $dotnet (@($ubt, 'Mall8EscalatorEditor', 'Win64', 'Development', "-Log=$(Join-Path $logs 'editor-ubt.log')") + $options) $BuildTimeoutMinutes
        if (!(Test-Path -LiteralPath $editorOutput -PathType Leaf)) { throw 'Module éditeur absent.' }
    }
    if ($Step -in 'Scene','All' -and $PinnedSceneManifest) {
        # Use the approved scene only when every pinned binary input matches.
        $sceneRoot = Split-Path -Parent $mapFile
        $expectedScene = @(Get-Content -LiteralPath $PinnedSceneManifest -Raw | ConvertFrom-Json)
        $files = @(Get-ChildItem -LiteralPath $sceneRoot -Recurse -File)
        if ($expectedScene.Count -lt 6 -or $files.Count -ne $expectedScene.Count) { throw 'Inventaire de scène incomplet.' }
        foreach ($file in $files) {
            $name = [IO.Path]::GetRelativePath($sceneRoot, $file.FullName)
            $item = @($expectedScene | Where-Object Fichier -eq $name)
            if ($item.Count -ne 1 -or (Get-FileHash -LiteralPath $file.FullName).Hash -ne $item[0].SHA256) {
                throw "Scène de référence modifiée : $name"
            }
        }
        Write-Json $sceneReceipt ([ordered]@{status='ready'; pinnedManifest=$PinnedSceneManifest; sha256=(Get-FileHash -LiteralPath $mapFile).Hash; inputs=$expectedScene})
    } elseif ($Step -in 'Scene','All') {
        if (!(Test-Path -LiteralPath $editorOutput -PathType Leaf)) { throw 'Compiler le module avant de générer la carte.' }
        $sceneLog = Join-Path $logs 'generation-unreal.log'
        $sceneStarted = [datetime]::UtcNow
        Write-Json $sceneReceipt ([ordered]@{ status = 'pending'; log = $sceneLog })
        Invoke-DemoTool 'scene' $editor @($project, '-run=pythonscript', "-script=$generator", '-Multiprocess',
            '-NullRHI', '-NoSound', '-NoP4', '-Unattended', '-stdout', '-noshaderworker', '-DisablePlugins=AllToolsets',
            "-UserDir=$(Join-Path $runRoot 'ProfilGeneration')", "-ZenDataPath=$(Join-Path $cache 'Zen')", "-abslog=$sceneLog") 30
        if (!(Test-Path -LiteralPath $mapFile -PathType Leaf) -or
            (Get-Item -LiteralPath $mapFile).LastWriteTimeUtc -lt $sceneStarted.AddSeconds(-2) -or
            !(Select-String -LiteralPath $sceneLog -Pattern 'LogPython:.*(MALL8_DEMO_READY|MALL8_DEMO_SAVED)' -Quiet)) {
            throw "La génération doit produire la carte et confirmer sa sauvegarde. Journal : $sceneLog"
        }
        Write-Json $sceneReceipt ([ordered]@{ status = 'ready'; log = $sceneLog; sha256 = (Get-FileHash -LiteralPath $mapFile).Hash })
    }
    if ($Step -in 'Game','All') {
        Invoke-DemoTool 'game' $dotnet (@($ubt, 'Mall8Escalator', 'Win64', 'Development', "-Log=$(Join-Path $logs 'game-ubt.log')") +
            $options + @('-NoDebugInfo', '-NoLinkerDebugInfo', '-NoPDB')) $BuildTimeoutMinutes
        foreach ($file in $gameBinary, $gameReceipt) {
            if (!(Test-Path -LiteralPath $file -PathType Leaf)) { throw "Sortie Win64 absente : $file" }
        }
    }
    $candidate = Join-Path $runRoot 'candidat.json'
    if ($Step -in 'Package','All') {
        foreach ($file in $mapFile, $gameBinary, $gameReceipt) {
            if (!(Test-Path -LiteralPath $file -PathType Leaf)) { throw "Entrée manquante pour le paquet : $file" }
        }
        $scene = Get-Content -LiteralPath $sceneReceipt -Raw | ConvertFrom-Json
        if ($scene.status -ne 'ready' -or (Get-FileHash -LiteralPath $mapFile).Hash -cne $scene.sha256) {
            throw 'La carte doit correspondre à une génération validée de cette session.'
        }
        if ($scene.pinnedManifest) {
            $sceneRoot = Split-Path -Parent $mapFile
            foreach ($item in $scene.inputs) {
                if ((Get-FileHash -LiteralPath (Join-Path $sceneRoot $item.Fichier)).Hash -ne $item.SHA256) {
                    throw "Ressource de la scène modifiée après contrôle : $($item.Fichier)"
                }
            }
        }
        $staging = Join-Path $runRoot "Stages\$buildStamp"
        $attempt = Join-Path $runRoot "Paquets\$buildStamp"
        $cookOptions = "-CookProcessCount=1 -noshaderworker -UserDir=$(Join-Path $runRoot 'ProfilCook') -ZenDataPath=$(Join-Path $cache 'Zen')"
        Invoke-DemoTool 'package' $dotnet @($uat, '-NoCompile', 'BuildCookRun', "-project=$project", '-target=Mall8Escalator',
            '-platform=Win64', '-clientarchitecture=x64', '-clientconfig=Development', '-skipbuild', '-nocompileeditor',
            '-cook', "-map=$map", "-AdditionalCookerOptions=$cookOptions", '-stage', '-pak', '-iostore', '-package',
            '-archive', '-prereqs', "-stagingdirectory=$staging", "-archivedirectory=$attempt", '-NoP4', '-unattended',
            '-utf8output') $CookTimeoutMinutes
        $built = Confirm-Artifact $attempt
        Write-Json $candidate ([ordered]@{
            root = $built; session = $Session; settings = 'Windows Development'; map = $map; logs = $logs
            gameSha256 = (Get-FileHash -LiteralPath (Join-Path $built 'Mall8Escalator/Binaries/Win64/Mall8Escalator.exe')).Hash
            mapSha256 = (Get-FileHash -LiteralPath $mapFile).Hash
            inputs = $identity
            sourceReadySha256 = (Get-FileHash -LiteralPath $sourceReady).Hash
            files = @(Get-Inventory $built @(Get-ChildItem -LiteralPath $built -Recurse -File))
        })
        "Candidat de recette $built"
    }
    if ($Step -eq 'CopyCandidate') {
        if (Test-Path -LiteralPath $archive) { throw "Destination existante : $archive" }
        $receipt = Get-Content -LiteralPath $candidate -Raw | ConvertFrom-Json
        if ($receipt.inputs -cne $identity -or $receipt.sourceReadySha256 -cne (Get-FileHash -LiteralPath $sourceReady).Hash) {
            throw 'Le paquet ne correspond plus aux entrées du candidat.'
        }
        $folder = Confirm-Artifact $receipt.root
        $candidateRoot = [IO.Path]::GetFullPath((Join-Path $runRoot 'Paquets')) + [IO.Path]::DirectorySeparatorChar
        if (!$folder.StartsWith($candidateRoot, [StringComparison]::OrdinalIgnoreCase)) { throw 'Dossier candidat hors du bac.' }
        $inventory = @(Get-Inventory $folder @(Get-ChildItem -LiteralPath $folder -Recurse -File))
        $expected = $receipt.files | ForEach-Object { [ordered]@{ path = $_.path; size = $_.size; sha256 = $_.sha256 } }
        if ((ConvertTo-Json -InputObject $inventory -Depth 5 -Compress) -cne (ConvertTo-Json -InputObject @($expected) -Depth 5 -Compress)) {
            throw 'Empreintes du paquet de recette modifiées.'
        }
        if ((Get-FileHash -LiteralPath (Join-Path $folder 'Mall8Escalator/Binaries/Win64/Mall8Escalator.exe')).Hash -cne $receipt.gameSha256) {
            throw 'Le binaire à copier diverge du candidat.'
        }
        $transfer = Join-Path $runRoot "Transfert\$buildStamp"
        New-Item -ItemType Directory -Path (Split-Path -Parent $transfer) -Force | Out-Null
        Copy-Item -LiteralPath $folder -Destination $transfer -Recurse -ErrorAction Stop
        $copied = @(Get-Inventory $transfer @(Get-ChildItem -LiteralPath $transfer -Recurse -File))
        if ((ConvertTo-Json -InputObject $inventory -Depth 5 -Compress) -cne (ConvertTo-Json -InputObject $copied -Depth 5 -Compress)) {
            throw 'Copie du paquet non conforme.'
        }
        $transferInfo = Get-Item -LiteralPath $transfer
        $deliveryParent = Get-Item -LiteralPath (Join-Path $mallRoot 'Windows')
        $deliveryPath = Join-Path $deliveryParent.FullName $Release
        if ($transferInfo.FullName -cne [IO.Path]::GetFullPath($transfer) -or
            ($transferInfo.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
            ($deliveryParent.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
            $deliveryPath -cne [IO.Path]::GetFullPath($archive)) {
            throw 'Chemin de transfert ou de livraison hors des emplacements attendus.'
        }
        [IO.Directory]::Move($transferInfo.FullName, $deliveryPath)
        Write-Json (Join-Path $logs ('paquet-' + $Release.Substring(5).ToLowerInvariant() + '.json')) ([ordered]@{ candidate = $candidate; localArchive = $archive; files = $copied })
        "Paquet local $archive"
    }
} finally { $lock.Dispose() }
