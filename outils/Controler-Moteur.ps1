<#
Contrôle en lecture seule : les plug-ins du moteur portent-ils le même BuildId que le moteur ?
Un plug-in recompilé à part (cas de Fab le 10/12/2026 : 61469031 contre 60738873) est ignoré
par le moteur et fait échouer le cook du contenu (code 25). À lancer avant toute fabrication.
Sortie 0 : tout concorde. Sortie 1 : écarts listés.
#>
[CmdletBinding()]
param([string]$Engine = "$PSScriptRoot\..\local\ue\Engine")
$ErrorActionPreference = 'Stop'
function Get-BuildId([string]$Path) { ([regex]::Match((Get-Content -LiteralPath $Path -Raw), '"BuildId"\s*:\s*"(\d+)"')).Groups[1].Value }
$attendu = Get-BuildId (Join-Path $Engine 'Binaries\Win64\UnrealEditor.modules')
"BuildId du moteur : $attendu"
$ecarts = @()
foreach ($motif in 'Plugins\*\Binaries\Win64\UnrealEditor.modules', 'Plugins\*\*\Binaries\Win64\UnrealEditor.modules') {
    foreach ($f in Get-ChildItem -Path (Join-Path $Engine $motif) -ErrorAction SilentlyContinue) {
        $id = Get-BuildId $f.FullName
        if ($id -ne $attendu) { $ecarts += [pscustomobject]@{ BuildId = $id; Date = $f.LastWriteTime; Fichier = $f.FullName } }
    }
}
if ($ecarts) { $ecarts | Format-Table -AutoSize | Out-String -Width 220; "ÉCART : $($ecarts.Count) plug-in(s) ignoré(s) par le moteur."; exit 1 }
'CONFORME : tous les plug-ins du moteur portent le BuildId du moteur.'
