<# Met à jour la copie unreal/ depuis le projet Unreal, enregistre et pousse vers GitHub (demande de L, 23 décembre 2026).
   La source éditable reste local\mall8\Escalator ; unreal/ n'est qu'une copie. Content, sons et modèles n'y vont pas. #>
param([Parameter(Mandatory)][string] $Message, [switch] $SansPousser)
$ErrorActionPreference = 'Stop'
$depot = Split-Path -Parent $PSScriptRoot; $source = Join-Path $depot 'local\mall8\Escalator'
if (!(Test-Path "$source\Mall8Escalator.uproject")) { throw "Source absente : $source" }
foreach ($d in 'Source', 'Tools', 'Config', 'Tests', 'SourceArt\Production\Anomalies') {
    robocopy "$source\$d" "$depot\unreal\$d" /MIR /XD __pycache__ /XF *.pyc /NJH /NJS /NDL /NFL /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "Copie impossible : $d" }
}
Copy-Item "$source\Mall8Escalator.uproject" "$depot\unreal\"
# Aucun chemin du poste ni donnée personnelle dans le dépôt public (demande de L, 24 décembre 2026).
python -B "$PSScriptRoot\neutraliser.py"; if ($LASTEXITCODE) { throw 'Chemin du poste ou donnée personnelle, rien n''est poussé.' }
git -C $depot add -A; if ($LASTEXITCODE) { throw 'git add' }
$suspects = git -C $depot -c core.quotepath=off grep --cached -lIE '(gh[pousr]_|sk-)[A-Za-z0-9]{20}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|@gmail\.com' -- . ':!outils/Pousser.ps1'
if ($suspects) { throw "Donnée privée possible, rien n'est poussé : $($suspects -join ', ')" }
git -C $depot diff --cached --quiet
if ($LASTEXITCODE) { git -C $depot commit -q -m $Message -m 'Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>'; if ($LASTEXITCODE) { throw 'git commit' } }
if (!$SansPousser) { git -C $depot push -u origin main; if ($LASTEXITCODE) { throw 'git push' } }
git -C $depot log --oneline -1
