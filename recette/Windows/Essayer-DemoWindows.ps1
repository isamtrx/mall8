[CmdletBinding()]
param(
    [Parameter(Mandatory)][string] $Package,
    [Parameter(Mandatory)][string] $ProofRoot,
    [ValidateSet('Boot','Witness','Errors','Anomalies','ResumeWrite','ResumeRead','Street','Eight')]
    [string] $Scenario = 'Boot',
    [string] $Profile,
    [ValidateRange(45,900)][int] $TimeoutSeconds = 450,
    [switch] $Render
)

$ErrorActionPreference = 'Stop'

$qaRoot = [IO.Path]::GetFullPath($ProofRoot)
$root = (Get-Item -LiteralPath $Package).FullName
$outer = Join-Path $root 'Mall8Escalator.exe'
$inner = Join-Path $root 'Mall8Escalator\Binaries\Win64\Mall8Escalator.exe'
foreach ($file in $outer, $inner) {
    if (!(Test-Path -LiteralPath $file -PathType Leaf)) { throw "Paquet autonome incomplet : $file" }
}

if (Get-Process -Name 'UnrealEditor','UnrealEditor-Cmd','cl','UnrealPak','Mall8Escalator' -ErrorAction SilentlyContinue |
    Where-Object { "$($_.Id)" -notin ("$env:MALL8_PROCESSUS_BLOQUES" -split ',') }) {
    throw 'Un autre outil lourd existe. Attendre la fin avant cet essai.'
}
New-Item -ItemType Directory -Force -Path $qaRoot | Out-Null
$handle = [IO.File]::Open((Join-Path $qaRoot 'qa.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
try {
    $time = Get-Date -Format 'yyyyMMdd-HHmmssfff'
    $run = Join-Path $qaRoot "$Scenario-$time"
    New-Item -ItemType Directory -Path $run | Out-Null
    if (!$Profile) { $Profile = Join-Path $run 'User' }
    $Profile = [IO.Path]::GetFullPath($Profile)
    if (!$Profile.StartsWith($qaRoot + '\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Profil hors du bac QA.' }
    if ($Scenario -eq 'ResumeRead' -and !(Test-Path -LiteralPath $Profile -PathType Container)) {
        throw 'Fournir le profil produit par ResumeWrite.'
    }
    New-Item -ItemType Directory -Force -Path $Profile | Out-Null
    $log = Join-Path $run 'Windows.log'
    $events = [Collections.Generic.List[string]]::new()
    $timeline = [pscustomobject]@{ Frame = 20 }
    function Queue-Command ([string] $Command, [int] $Gap = 2) {
        $timeline.Frame += $Gap
        $events.Add(("{0}:{1}" -f $timeline.Frame, $Command))
    }
    function State ([int] $Gap = 2) { Queue-Command 'Mall8DemoState' $Gap }
    function Force-Visit ([int] $Floor, [string] $Id) {
        Queue-Command "Mall8DemoForce $Floor $Id" 4
        State 45
    }
    function Cross ([string] $Gate, [string] $Key = 'W') {
        Queue-Command "Mall8DemoPlace $Gate" 6
        Queue-Command "Input.+key $Key" 4
        Queue-Command "Input.-key $Key" 22
        State 45
    }
    function Shot ([string] $Name) {
        if ($Render) { Queue-Command ("Shot FILENAME=" + (Join-Path $run "$Name.png") + ' -NOSUFFIX') 6 }
    }

    switch ($Scenario) {
        'Boot' {}
        'Witness' {
            State
            Queue-Command 'Mall8DemoFresh'
            State 45
            Shot 'témoin'
            Cross 'LearnBack'
            Cross 'ReturnExit'
            Cross 'Learn'
            State 3
        }
        'Errors' {
            foreach ($floor in 8,1) {
                Force-Visit $floor 'Normal'
                Cross 'Return'
                State
            }
        }
        'Anomalies' {
            foreach ($id in 'A01','A02','A03','A04','A05','A06') {
                Force-Visit 8 $id
                Shot "$id-actif"
                Cross 'Return'
                Force-Visit 8 'Normal'
                Shot "$id-retabli"
            }
        }
        'ResumeWrite' {
            Queue-Command 'Mall8DemoFresh'
            State 45
            Force-Visit 5 'A03'
            Cross 'Return'
            State 8
        }
        'ResumeRead' { State 22; State 40 }
        'Street' {
            Force-Visit 1 'Normal'
            Cross 'Down'
            Shot 'rdc'
            Cross 'Street'
            Shot 'fin'
        }
        'Eight' {
            Queue-Command 'Mall8DemoFresh'
            State 45
            Cross 'Return'
            Cross 'Learn'
            # Seed 0 in the verified SplitMix64 core: A03, A04, normal, A02, normal, A06, normal, A05.
            foreach ($id in 'A03','A04','Normal','A02','Normal','A06','Normal','A05') {
                if ($id -eq 'Normal') { Cross 'Down' } else { Cross 'Return' }
            }
            Cross 'Street'
        }
    }
    Queue-Command 'FlushLog' 4
    $frames = $timeline.Frame + 15
    $arguments = @('-Unattended','-NoSplash','-NoVSync','-UseFixedTimeStep','-fps=30',
        '-ExitAfterCsvProfiling','-NoSound', ('-UserDir="{0}"' -f $Profile), ('-abslog="{0}"' -f $log),
        ('-ExecCmds="EnableCheats,CsvProfile Frames={0}"' -f $frames), ('-csvExecCmds="{0}"' -f ($events -join ',')))
    if ($Render) { $arguments += @('-d3d11','-RenderOffScreen','-Windowed','-ResX=1280','-ResY=720') }
    else { $arguments += '-NullRHI' }
    if ($Scenario -eq 'Boot') {
        $binary = $outer
    } else {
        $binary = $inner
        $arguments = @('/Game/Mall8/Demo/Mall8Demo','-Mall8DemoQA','-Mall8DemoTrace','-Mall8DemoSeed=0') + $arguments
    }
    $receipt = [ordered]@{
        scenario = $Scenario; package = $root; executable = $binary; arguments = $arguments
        buildSha256 = (Get-FileHash -LiteralPath $inner).Hash; profile = $Profile; log = $log
        events = $events.ToArray(); begun = (Get-Date).ToString('o')
    }
    $receiptPath = Join-Path $run 'execution.json'
    $receipt | ConvertTo-Json -Depth 7 | Set-Content -LiteralPath $receiptPath -Encoding utf8
    $info = [Diagnostics.ProcessStartInfo]::new($binary)
    $info.WorkingDirectory = $root
    $info.UseShellExecute = $false
    $info.CreateNoWindow = $true
    $info.Arguments = $arguments -join " "
    foreach ($entry in @{ TEMP = 'Temp'; TMP = 'Temp'; LOCALAPPDATA = 'LocalAppData'; APPDATA = 'AppData' }.GetEnumerator()) {
        $folder = Join-Path $run $entry.Value
        New-Item -ItemType Directory -Force -Path $folder | Out-Null
        $info.Environment[$entry.Key] = $folder
    }
    $p = [Diagnostics.Process]::Start($info)
    $receipt['pid'] = $p.Id
    "QA $Scenario PID $($p.Id) · $run"
    try {
        $receipt['timedOut'] = !$p.WaitForExit($TimeoutSeconds * 1000)
        if ($receipt.timedOut) { $p.Kill($true); [void]$p.WaitForExit(10000) }
        $receipt['exitCode'] = $p.ExitCode
        if (!$receipt.timedOut -and $p.ExitCode -eq 0 -and (Test-Path -LiteralPath $log -PathType Leaf)) {
            $lines = Get-Content -LiteralPath $log
            $receipt['exactMap'] = @($lines | Where-Object { $_ -match 'LogLoad: LoadMap: /Game/Mall8/Demo/Mall8Demo(?:\?[^\r\n]*)?\s*$' }).Count
            $receipt['mode'] = @($lines | Where-Object { $_ -match "LogLoad: Game class is 'Mall8DemoMode'\s*$" }).Count
            $receipt['trace'] = @($lines | Where-Object { $_ -match 'MALL8 DEMO (STATE|VERDICT|LEARN|STREET|PRESENT|ERROR|QA)' })
        }
    } finally {
        if (!$p.HasExited) { $p.Kill($true); [void]$p.WaitForExit(10000) }
        $p.Dispose()
        $receipt['ended'] = (Get-Date).ToString('o')
        $receipt | ConvertTo-Json -Depth 7 | Set-Content -LiteralPath $receiptPath -Encoding utf8
    }
    if ($receipt.timedOut -or $receipt.exitCode -ne 0 -or $receipt.exactMap -ne 1 -or $receipt.mode -ne 1) {
        throw "Démarrage ou fermeture non confirmé. Voir $receiptPath"
    }
    $receiptPath
}
finally { $handle.Dispose() }
