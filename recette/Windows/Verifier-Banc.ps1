[CmdletBinding()]
param(
    [Parameter(Mandatory)][string] $Package,
    [Parameter(Mandatory)][string] $ProofRoot
)

$ErrorActionPreference = 'Stop'
$proof = [IO.Path]::GetFullPath($ProofRoot)
$main = Join-Path $PSScriptRoot 'Verifier-Demo.ps1'
$boot = Join-Path $PSScriptRoot 'Essayer-DemoWindows.ps1'
$files = @($main,$boot)
$parser = foreach ($file in $files) {
    $tokens = $null; $errors = $null
    [Management.Automation.Language.Parser]::ParseFile($file,[ref]$tokens,[ref]$errors) | Out-Null
    [pscustomobject]@{ path = $file; errors = @($errors | ForEach-Object Message) }
}
if (@($parser | Where-Object { $_.errors.Count }).Count) { throw 'Erreur de syntaxe PowerShell.' }

$source = ($files | ForEach-Object { Get-Content -LiteralPath $_ -Raw }) -join "`n"
foreach ($stale in [regex]::Matches($source, '\b[A-Za-z]:\\(?!Program Files)\w[^''"\s]*').Value) {
    throw "Chemin hérité non paramétré détecté: $stale"
}
if (!$source.Contains("StartsWith(`$qaRoot + '\', [StringComparison]::OrdinalIgnoreCase)")) {
    throw 'La vérification de confinement du profil isolé est absente.'
}

$dry = (& $main -DryRun 2>&1 | Out-String)
if ($LASTEXITCODE -and $LASTEXITCODE -ne 0) { throw 'Le contrôle à sec a échoué.' }
if (!$dry.Contains('Oracle synthétique') -or !$dry.Contains('1 positif et 6 refus') -or !$dry.Contains('Panneau')) {
    throw 'Calendriers et oracle synthétique incomplets.'
}

$checks = [Collections.Generic.List[object]]::new()
$checks.Add([pscustomobject]@{ name='PowerShell parser'; result='passed'; files=$parser.Count })
$checks.Add([pscustomobject]@{ name='Chemins paramétrés et profil confiné'; result='passed' })
$checks.Add([pscustomobject]@{ name='Oracle synthétique et neuf calendriers'; result='passed'; detail='1 trace admise, 6 contre-épreuves rejetées' })

try {
    & $main -DryRun -ExpectedDraws @('A01','A02','A03','A04','Normal','A05','Normal','A06') 2>&1 | Out-Null
    throw 'Invalid sequence was unexpectedly accepted.'
} catch {
    if ($_.Exception.Message -like 'Invalid sequence*') { throw }
    if ($_.Exception.Message -notlike '*trois visites de même catégorie*') { throw "Rejet inattendu de ExpectedDraws: $($_.Exception.Message)" }
    $checks.Add([pscustomobject]@{ name='Limite: quatre anomalies consécutives'; result='rejected as expected' })
}

try {
    & $main -Package '' -ProofRoot $proof -Scenario Eight 2>&1 | Out-Null
    throw 'Le paquet manquant a été accepté.'
} catch {
    if ($_.Exception.Message -eq 'Le paquet manquant a été accepté.') { throw }
    if ($_.Exception.Message -notlike '*Fournir le chemin du paquet*') { throw "Rejet inattendu du paquet absent: $($_.Exception.Message)" }
    $checks.Add([pscustomobject]@{ name='Limite: paquet absent'; result='rejected as expected' })
}

try {
    & $main -Package $Package -ProofRoot $proof -Scenario Panneau 2>&1 | Out-Null
    throw 'Le panneau sans captures a été accepté.'
} catch {
    if ($_.Exception.Message -eq 'Le panneau sans captures a été accepté.') { throw }
    if ($_.Exception.Message -notlike '*Panneau exige -Render*') { throw "Rejet inattendu du rendu absent: $($_.Exception.Message)" }
    $checks.Add([pscustomobject]@{ name='Limite: scénario panneau sans rendu'; result='rejected as expected' })
}

New-Item -ItemType Directory -Force -Path $proof | Out-Null
$report = [ordered]@{
    result='passed'; package=[IO.Path]::GetFullPath($Package); proofRoot=$proof
    checks=$checks.ToArray(); dryRun=$dry; timestamp=(Get-Date).ToString('o')
}
$report | ConvertTo-Json -Depth 7 | Set-Content -LiteralPath (Join-Path $proof 'verifier-banc.json') -Encoding utf8
$report.checks | Format-Table -AutoSize
