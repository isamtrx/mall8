[CmdletBinding(DefaultParameterSetName = 'Run')]
param(
    [ValidateSet('v9')]
    [string] $Revision = 'v9',
    [Parameter(ParameterSetName = 'Run')]
    [ValidateRange(15, 300)]
    [int] $TimeoutSeconds = 180,
    [Parameter(Mandatory, ParameterSetName = 'Replay')]
    [ValidateNotNullOrEmpty()]
    [string] $ReplayLog
)

$ErrorActionPreference = 'Stop'
function Measure-HorizontalDistanceCm ($first, $second) {
    $dx = $second.x - $first.x
    $dy = $second.y - $first.y
    [Math]::Round([Math]::Sqrt($dx * $dx + $dy * $dy), 2)
}

function Get-TraveeLogResult ([string] $LogText) {
    $prefix = '(?m)^(?:\[[^\]\r\n]+\]\[[ \t]*[0-9]+\])?'
    $loadBlocks = [regex]::Split($LogText, "${prefix}LogLoad: LoadMap:[ \t]*")
    $matchingLoads = @(
        # The first block precedes any LoadMap event. Each next marker closes its predecessor.
        foreach ($block in ($loadBlocks | Select-Object -Skip 1)) {
            if ($block -cnotmatch '\A/Game/Mall8/Production/Lot1(?:\?[^\r\n]*)?[ \t]*(?=\r?\n|\z)') {
                continue
            }
            $modes = [regex]::Matches($block, "${prefix}LogLoad: Game class is '([^'\r\n]+)'[ \t]*\r?$")
            if ($modes.Count -eq 1 -and $modes[0].Groups[1].Value -ceq 'Mall8Lot1Mode') {
                # Pose lines precede the next LoadMap and follow this event's game mode.
                $block.Substring($modes[0].Index + $modes[0].Length)
            }
        }
    )
    $mapLoaded = $matchingLoads.Count -eq 1
    $coordinates = '[+-]?[0-9]+(?:\.[0-9]+)?'
    $posePattern = "${prefix}LogCheatManager: BugItGo[ \t]+($coordinates)[ \t]+($coordinates)[ \t]+($coordinates)[ \t]+($coordinates)[ \t]+($coordinates)[ \t]+($coordinates)[ \t]*\r?$"
    $poseMatches = if ($matchingLoads.Count -eq 1) { [regex]::Matches($matchingLoads[0], $posePattern) }
    $poses = @(
        foreach ($match in $poseMatches) {
            $values = @($match.Groups | Select-Object -Skip 1 | ForEach-Object {
                [double]::Parse($_.Value, [Globalization.CultureInfo]::InvariantCulture)
            })
            [ordered] @{ x = $values[0]; y = $values[1]; z = $values[2]; pitch = $values[3]; yaw = $values[4]; roll = $values[5] }
        }
    )

    $forwardCm = $null
    $returnCm = $null
    $returnDistanceToStartCm = $null
    $pivotDegrees = $null
    $pivotDriftCm = $null
    $stillOnUpperSlab = $false
    if ($poses.Count -eq 4) {
        $before, $landing, $turned, $returned = $poses
        $yaw = $before.yaw * [Math]::PI / 180
        $cosYaw = [Math]::Cos($yaw)
        $sinYaw = [Math]::Sin($yaw)
        $forwardCm = [Math]::Round(($landing.x - $before.x) * $cosYaw + ($landing.y - $before.y) * $sinYaw, 2)
        $returnCm = [Math]::Round(($returned.x - $turned.x) * $cosYaw + ($returned.y - $turned.y) * $sinYaw, 2)
        $returnDistanceToStartCm = Measure-HorizontalDistanceCm $before $returned
        $pivotDegrees = [Math]::Round([Math]::Abs((($turned.yaw - $landing.yaw + 540) % 360) - 180), 2)
        $pivotDriftCm = Measure-HorizontalDistanceCm $landing $turned
        $stillOnUpperSlab = $landing.x -lt 0 -and [Math]::Abs($before.z - $landing.z) -le 3 -and [Math]::Abs($landing.z - $turned.z) -le 3
    }

    $walkPassed = $poses.Count -eq 4 -and $forwardCm -ge 730 -and $forwardCm -le 910 -and $stillOnUpperSlab
    $pivotPassed = $poses.Count -eq 4 -and $pivotDegrees -ge 174 -and $pivotDriftCm -le 10
    $returnPassed = $poses.Count -eq 4 -and $returnCm -le -720 -and $returnDistanceToStartCm -le 105

    [ordered] @{
        result = if ($mapLoaded -and $walkPassed -and $pivotPassed -and $returnPassed) { 'passed' } else { 'failed' }
        mapLoaded = $mapLoaded
        matchingLoads = $matchingLoads.Count
        poses = $poses
        forwardCm = $forwardCm
        returnCm = $returnCm
        returnDistanceToStartCm = $returnDistanceToStartCm
        pivotDegrees = $pivotDegrees
        pivotDriftCm = $pivotDriftCm
        stillOnUpperSlab = $stillOnUpperSlab
        walkPassed = $walkPassed
        pivotPassed = $pivotPassed
        returnPassed = $returnPassed
    }
}

if ($PSCmdlet.ParameterSetName -eq 'Replay') {
    $journal = Get-Item -LiteralPath $ReplayLog
    if ($journal.PSIsContainer) {
        throw "Un fichier journal est attendu : $ReplayLog"
    }
    $evaluation = Get-TraveeLogResult (Get-Content -LiteralPath $journal.FullName -Raw)
    $evaluation['revision'] = $Revision
    $evaluation['evaluation'] = 'recorded-log'
    $evaluation['log'] = $journal.FullName
    $evaluation | ConvertTo-Json -Depth 6
    if ($evaluation.result -eq 'passed') { exit 0 }
    exit 1
}

$archive = "$PSScriptRoot\..\local\mall8\Windows\Lot1-Development-$Revision"
$game = Join-Path $archive 'Mall8Escalator\Binaries\Win64\Mall8Escalator.exe'
if (!(Test-Path -LiteralPath $game -PathType Leaf)) {
    throw "Exécutable de développement introuvable : $game"
}

$timeStamp = Get-Date -Format 'yyyyMMdd-HHmmssfff'
$run = Join-Path $PSScriptRoot "$Revision-entrees-$timeStamp"
New-Item -ItemType Directory -Path $run | Out-Null
$profile = Join-Path $run 'User'
$log = Join-Path $run 'Windows.log'
$earlyImage = Join-Path $run '00-premiere-seconde.png'
$startImage = Join-Path $run '01-depart.png'
$landingImage = Join-Path $run '02-palier.png'
$pivotImage = Join-Path $run '03-pivot.png'
$returnImage = Join-Path $run '04-retour.png'

# Walk the upper slab, stop before the escalator, rotate with normal look input, then walk back.
$frames = @(
    "3:Shot FILENAME=$earlyImage -NOSUFFIX"
    '20:LogLoc'
    "23:Shot FILENAME=$startImage -NOSUFFIX"
    '30:Input.+key W'
    '74:Input.-key W'
    '96:LogLoc'
    "99:Shot FILENAME=$landingImage -NOSUFFIX"
    '107:Input.+key Gamepad_Right2D X=0.55 Y=0.0'
    "187:Shot FILENAME=$pivotImage -NOSUFFIX"
    '273:Input.-key Gamepad_Right2D'
    '302:LogLoc'
    '312:Input.+key W'
    '356:Input.-key W'
    '367:LogLoc'
    "370:Shot FILENAME=$returnImage -NOSUFFIX"
    '376:FlushLog'
) -join ','
$arguments = @(
    '/Game/Mall8/Production/Lot1', '-d3d11', '-RenderOffScreen', '-Windowed', '-ResX=1280', '-ResY=720',
    '-NoSound', '-Unattended', '-NoSplash', '-UseFixedTimeStep', '-fps=30', '-ExitAfterCsvProfiling',
    '-ExecCmds="EnableCheats,CsvProfile Frames=382"', "-csvExecCmds=`"$frames`"",
    "-abslog=`"$log`"", "-UserDir=`"$profile`""
)
$process = Start-Process -FilePath $game -ArgumentList $arguments -WorkingDirectory (Split-Path -Parent $game) `
    -PassThru -WindowStyle Hidden
$timedOut = !$process.WaitForExit($TimeoutSeconds * 1000)
if ($timedOut) {
    Stop-Process -InputObject $process -Force -ErrorAction SilentlyContinue
    [void] $process.WaitForExit(5000)
}

$logText = if (Test-Path -LiteralPath $log) { Get-Content -LiteralPath $log -Raw } else { '' }
$evaluation = Get-TraveeLogResult $logText

$early = Get-ChildItem -LiteralPath $run -File -Filter '00-premiere-seconde*.png' | Select-Object -First 1
$first = Get-ChildItem -LiteralPath $run -File -Filter '01-depart*.png' | Select-Object -First 1
$landingShot = Get-ChildItem -LiteralPath $run -File -Filter '02-palier*.png' | Select-Object -First 1
$pivot = Get-ChildItem -LiteralPath $run -File -Filter '03-pivot*.png' | Select-Object -First 1
$returnShot = Get-ChildItem -LiteralPath $run -File -Filter '04-retour*.png' | Select-Object -First 1
$imagesPresent = $early.Length -gt 0 -and $first.Length -gt 0 -and $landingShot.Length -gt 0 -and $pivot.Length -gt 0 -and $returnShot.Length -gt 0
# The executable can be shared across revisions. Record the cooked content hashes as well.
$packageDirectory = Join-Path $archive 'Mall8Escalator\Content\Paks'
$packageFiles = @(
    Get-ChildItem -LiteralPath $packageDirectory -File |
        Where-Object Extension -in '.pak', '.utoc', '.ucas' |
        Sort-Object Name |
        ForEach-Object {
            [ordered] @{ file = $_.Name; size = $_.Length; sha256 = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash }
        }
)
$result = [ordered] @{
    revision = $Revision
    binarySha256 = (Get-FileHash -LiteralPath $game -Algorithm SHA256).Hash
    packageFiles = $packageFiles
    result = if (!$timedOut -and $process.ExitCode -eq 0 -and $evaluation.result -eq 'passed' -and $imagesPresent) { 'passed' } else { 'failed' }
    timedOut = $timedOut
    exitCode = if ($process.HasExited) { $process.ExitCode } else { $null }
    mapLoaded = $evaluation.mapLoaded
    rhi = 'Direct3D 11'
    resolution = '1280x720'
    inputMethod = 'Enhanced Input key injection on the live player with a fixed simulation step of 1/30 s'
    audio = 'Disabled for this run. Human audio check pending.'
    poses = $evaluation.poses
    forwardCm = $evaluation.forwardCm
    returnCm = $evaluation.returnCm
    returnDistanceToStartCm = $evaluation.returnDistanceToStartCm
    pivotDegrees = $evaluation.pivotDegrees
    pivotDriftCm = $evaluation.pivotDriftCm
    stillOnUpperSlab = $evaluation.stillOnUpperSlab
    walkPassed = $evaluation.walkPassed
    pivotPassed = $evaluation.pivotPassed
    returnPassed = $evaluation.returnPassed
    earlyImage = $early.FullName
    firstImage = $first.FullName
    landingImage = $landingShot.FullName
    pivotImage = $pivot.FullName
    returnImage = $returnShot.FullName
    log = $log
    arguments = $arguments
}
$receipt = Join-Path $run 'resultat.json'
$result | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $receipt -Encoding utf8
Get-Content -LiteralPath $receipt -Raw
if ($result.result -ne 'passed') { exit 1 }







