[CmdletBinding()]
param(
    [ValidateSet('v1', 'v2', 'v3', 'v4', 'v5', 'v6', 'v7', 'v8', 'v9')]
    [string] $Revision = 'v1',
    [ValidateSet('D3D11', 'D3D12')]
    [string] $Rhi = 'D3D11',
    [ValidateRange(640, 3840)]
    [int] $Width = 1280,
    [ValidateRange(360, 2160)]
    [int] $Height = 720,
    [switch] $Full45Seconds
)

$ErrorActionPreference = 'Stop'
$mall8Root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$suffix = if ($Revision -eq 'v1') { '' } else { "-$Revision" }
$archive = Join-Path $mall8Root "Windows\Lot1-Development$suffix"
$logs = Join-Path $mall8Root "Logs\Production-Lot1$suffix"
$runDirectory = Join-Path $logs ("Capture-$Rhi-" + (Get-Date -Format 'yyyyMMdd-HHmmssfff'))
$imageDirectory = Join-Path $runDirectory 'Images'
$log = Join-Path $runDirectory 'Windows.log'
if (!(Test-Path -LiteralPath $archive -PathType Container)) {
    throw "Le paquet Development est introuvable - $archive"
}
$executables = @(Get-ChildItem -LiteralPath $archive -Filter 'Mall8Escalator.exe' -File -Recurse |
    Where-Object { $_.DirectoryName -like '*\Binaries\Win64' })
if ($executables.Count -ne 1) { throw 'Exécutable Win64 de la build archivée introuvable.' }
$executable = $executables[0]
if ($Full45Seconds) {
    $encoder = Get-Command ffmpeg -ErrorAction Stop
    $probe = Get-Command ffprobe -ErrorAction Stop
}

New-Item -ItemType Directory -Path $imageDirectory | Out-Null
$arguments = @(
    '/Game/Mall8/Production/Lot1', "-$Rhi", '-RenderOffScreen', '-Windowed', "-ResX=$Width", "-ResY=$Height",
    '-NoSound', '-NoScreenMessages', '-NoVSync', '-Unattended', '-NoSplash', '-Mall8Lot1Capture',
    '-Mall8Lot1AtriumAnchor', "-Mall8Lot1CaptureDir=`"$imageDirectory`"", "-abslog=`"$log`"",
    "-UserDir=`"$runDirectory\User`""
)
if ($Full45Seconds) { $arguments += '-Mall8Lot1Frames' }
Write-Output "Capture $runDirectory"
$process = Start-Process -FilePath $executable.FullName -ArgumentList $arguments -WorkingDirectory $executable.DirectoryName `
    -PassThru -Wait -WindowStyle Hidden
if ($process.ExitCode -ne 0) { throw "Échec de la capture Windows - code $($process.ExitCode), journal $log" }
if (!(Select-String -LiteralPath $log -SimpleMatch 'MALL8 LOT1 CAPTURE finished success=1' -Quiet)) {
    throw "La build ne confirme pas la prise attendue. Journal $log"
}
foreach ($anchor in '01-depart.png', '02-vitrine.png', '03-palier.png', '04-atrium.png') {
    $image = Get-Item -LiteralPath (Join-Path $imageDirectory $anchor)
    if ($image.Length -le 0) { throw "Image vide - $($image.FullName)" }
}

if ($Full45Seconds) {
    $frames = @(Get-ChildItem -LiteralPath $imageDirectory -Filter 'frame-*.png' -File)
    if ($frames.Count -ne 1350) { throw "1350 images sont attendues, $($frames.Count) enregistrées." }
    $video = Join-Path $runDirectory 'Travée Mall8 - 45 s.mp4'
    & $encoder.Source -hide_banner -loglevel error -n -framerate 30 -start_number 0 `
        -i (Join-Path $imageDirectory 'frame-%06d.png') -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -movflags +faststart -threads 2 $video
    if ($LASTEXITCODE -ne 0) { throw "Échec de l'encodage du film - $video" }
    $metadata = & $probe.Source -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,duration -of json $video
    if ($LASTEXITCODE -ne 0) { throw "Vérification vidéo impossible - $video" }
    $stream = ($metadata | ConvertFrom-Json).streams[0]
    if ($stream.nb_frames -ne '1350' -or $stream.r_frame_rate -ne '30/1' -or [math]::Abs([double]$stream.duration - 45) -gt 0.001) {
        throw "Durée ou cadence inattendue - $video"
    }
    $metadata | Set-Content -LiteralPath (Join-Path $runDirectory 'video.json') -Encoding utf8
    Write-Output $video
}
Write-Output $imageDirectory
