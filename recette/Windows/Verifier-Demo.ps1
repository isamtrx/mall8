[CmdletBinding()]
param(
    [string] $Package,
    [string] $ProofRoot,
    [ValidateRange(0,2147483647)][int] $Seed = 16,
    [ValidateRange(0,2147483647)][int] $WalkSeed = 2,
    [string[]] $ExpectedDraws = @('A05','A01','A06','Normal','A03','A04','Normal','A02'),
    [ValidateSet('Boot','Reperage','Fresh','Errors','Eight','Resume','Anomaly','Walk','WalkReturn','Panneau','All')][string] $Scenario = 'Eight',
    [ValidateRange(45,900)][int] $TimeoutSeconds = 450,
    [switch] $Render,
    [switch] $Audio,
    [switch] $DryRun
)
$ErrorActionPreference = 'Stop'
$seed = $Seed
$walkSeed = $WalkSeed
$draws = @($ExpectedDraws)
$joints = @{ A04 = 'JointCurtain'; A05 = 'JointAnnounce'; A06 = 'JointTicket' }

$qaRoot = if ($ProofRoot) { [IO.Path]::GetFullPath($ProofRoot) } else { $null }
$bootTools = $PSScriptRoot
$walkShots = @('01-petit-numero','02-dans-la-volee','03-apres-seuil','04-nouveau-couloir')
$returnShots = @('01-entree-galerie','02-apres-seuil','03-service','04-nouveau-couloir')
$panelShots = @('01-panneau-normal-8','02-panneau-A01-8','03-panneau-normal-4','04-panneau-A01-4','05-panneau-normal-1','06-panneau-A01-1')

function Require ([bool] $Condition, [string] $Explanation) {
    if (!$Condition) { throw $Explanation }
}

Require ($draws.Count -eq 8 -and @($draws | Where-Object { $_ -notin @('Normal','A01','A02','A03','A04','A05','A06') }).Count -eq 0) 'Fournir huit tirages attendus connus avec -ExpectedDraws.'
Require (@($draws | Where-Object { $_ -eq 'Normal' }).Count -ge 1 -and @($draws | Where-Object { $_ -ne 'Normal' } | Select-Object -Unique).Count -eq @($draws | Where-Object { $_ -ne 'Normal' }).Count) 'La série Eight doit contenir au moins une normale et des anomalies sans répétition.'
$streak = 0
$previousCategory = $null
foreach ($id in $draws) {
    $category = if ($id -eq 'Normal') { 'Normal' } else { 'Anomaly' }
    $streak = if ($category -eq $previousCategory) { $streak + 1 } else { 1 }
    Require ($streak -le 3) 'La séquence attendue dépasse trois visites de même catégorie.'
    $previousCategory = $category
}

function Get-Calendar ([string] $Name, [string] $Run) {
    $clock = [pscustomobject]@{ Frame = 95 }
    $events = [Collections.Generic.List[string]]::new()
    function Queue-Command ([string] $Command, [int] $Delay = 4) {
        $clock.Frame += $Delay
        $events.Add(("{0}:{1}" -f $clock.Frame,$Command))
    }
    function State ([int] $Delay = 5) { Queue-Command 'Mall8DemoState' $Delay }
    function Key ([string] $KeyName, [int] $HeldFrames, [int] $Delay = 4) {
        Queue-Command "Mall8DemoKey $KeyName true" $Delay
        Queue-Command "Mall8DemoKey $KeyName false" $HeldFrames
    }
    function Cross ([string] $Gate, [int] $HeldFrames = 34) {
        Queue-Command "Mall8DemoPlace $Gate"
        Key 'W' $HeldFrames
        State 44
    }
    function Cross-Decision ([string] $Gate) {
        Cross $Gate
        Cross "Seam$Gate"
    }
    function Shot ([string] $Label, [int] $Delay = 8) {
        if ($Render) { Queue-Command ('Shot FILENAME={0} -NOSUFFIX' -f (Join-Path $Run "$Label.png")) $Delay }
    }
    # Première visite : la plaque n'accepte la fin du repérage qu'après un passage à la porte de service.
    function Learn {
        Queue-Command 'Mall8DemoPlace Return'
        Key 'W' 8
        State 6
        Cross 'Learn'
    }
    function Force-Visit ([int] $Floor, [string] $Id) {
        Queue-Command "Mall8DemoForce $Floor $Id"
        State 45
    }
    function Visit-Joint ([string] $Id) {
        if ($joints.ContainsKey($Id)) {
            Cross $joints[$Id] 29
            State 104
        }
    }

    State
    switch ($Name) {
        'Reperage' {
            Key 'E' 3
            Cross 'Learn' 200
            State 60
            Key 'S' 206
            State 6
            Cross 'Learn'
        }
        'Fresh' {
            Queue-Command 'Mall8DemoPlace LearnBack'
            Key 'E' 3
            State 42
            Cross 'ReturnExit'
            Shot '01-temoin'
            Cross 'Learn'
            Shot '02-visite-evaluee'
        }
        'Errors' {
            Learn
            Force-Visit 8 'A01'
            Cross-Decision 'Down'
            Force-Visit 1 'Normal'
            Cross-Decision 'Return'
        }
        'Eight' {
            Learn
            foreach ($id in $draws) {
                Visit-Joint $id
                Cross-Decision $(if ($id -eq 'Normal') { 'Down' } else { 'Return' })
            }
            Shot '01-rdc'
            Cross 'Street'
            Shot '02-rue'
        }
        'Walk' {
            Key 'S' 170
            State 12
            Queue-Command 'Mall8DemoKey W true' 12
            $pressFrame = $clock.Frame
            State 95
            State 170
            State ($pressFrame + 413 - $clock.Frame)
            Shot $walkShots[0] 1
            State ($pressFrame + 435 - $clock.Frame)
            Shot $walkShots[1] 1
            State ($pressFrame + 465 - $clock.Frame)
            Shot $walkShots[2] 1
            Queue-Command 'Mall8DemoKey W false' ($pressFrame + 482 - $clock.Frame)
            State 12
            State 10
            Key 'D' 52 12
            State 8
            Key 'W' 43
            State 19
            Shot $walkShots[3] 1
        }
        'WalkReturn' {
            Key 'S' 162
            State 12
            Key 'W' 204
            State 46
            Key 'W' 23
            State 10
            Shot $returnShots[0]
            Key 'S' 49
            State 12
            State 10
            Shot $returnShots[1]
            Queue-Command 'Mall8DemoKey A true'
            State 24
            Shot $returnShots[2] 3
            $turnStart = if ($Render) { 27 } else { 24 }
            Queue-Command 'Mall8DemoKey A false' (52 - $turnStart)
            State 8
            Key 'S' 43
            State 12
            Shot $returnShots[3]
        }
        'Panneau' {
            Learn
            $shot = 0
            foreach ($floor in 8,4,1) {
                foreach ($variant in 'Normal','A01') {
                    Force-Visit $floor $variant
                    Queue-Command 'Mall8DemoPlace Learn'
                    State 6
                    Shot $panelShots[$shot] 1
                    $shot++
                }
            }
        }
        'ResumeWrite' {
            Learn
            Cross 'Return'
        }
        'ResumeRead' {
            State 45
            Shot '01-reprise'
        }
        'Anomaly' {
            Learn
            foreach ($id in 'A01','A02','A03','A04','A05','A06') {
                Force-Visit 8 $id
                Visit-Joint $id
                Shot "$id-actif"
                Cross-Decision 'Return'
                Force-Visit 7 'Normal'
                Shot "$id-retabli"
            }
        }
        default { throw "Calendrier inconnu pour $Name." }
    }
    Queue-Command 'FlushLog' 8
    [pscustomobject]@{ Events = $events.ToArray(); FrameCount = $clock.Frame + 20 }
}

function Read-Trace ([string[]] $Lines) {
    $events = [Collections.Generic.List[object]]::new()
    $i = 0
    $sampleFrame = $null
    foreach ($line in $Lines) {
        $i++
        $sample = [regex]::Match($line,'\bCSVEvent "CsvExecCommand : Mall8DemoState" \[Frame (\d+)\]')
        if ($sample.Success) {
            $sampleFrame = [int]$sample.Groups[1].Value
            continue
        }
        $shot = [regex]::Match($line,'\bCSVEvent "CsvExecCommand : Shot FILENAME=(.+?\.png) -NOSUFFIX" \[Frame (\d+)\]')
        if ($shot.Success) {
            $events.Add([pscustomobject]@{
                Type = 'CAPTURE'; Index = $i; Raw = $line
                Data = @{ Name = [IO.Path]::GetFileNameWithoutExtension($shot.Groups[1].Value); Frame = [int]$shot.Groups[2].Value }
            })
            continue
        }
        $match = [regex]::Match($line,'\bMALL8 DEMO (STATE|OPEN|PRESENT|LEARN|GALLERY|STREET|VERDICT|PLACE|SCENE|WRITE_PENDING|PLACE_FAILED|LINK_START|LINK_END) (.*)$')
        $prefix = ''
        if (!$match.Success) {
            $inputEvent = [regex]::Match($line,'\bCSVEvent "CsvExecCommand : Mall8DemoKey (\w+) (true|false)"')
            if ($inputEvent.Success) {
                $events.Add([pscustomobject]@{
                    Type = 'KEY'; Index = $i; Raw = $line
                    Data = @{ Key = $inputEvent.Groups[1].Value; Pressed = $inputEvent.Groups[2].Value }
                })
                continue
            }
        }
        if (!$match.Success) {
            $match = [regex]::Match($line,'\bMALL8_DEMO_STAGE (presented|triggered|settled|restored) (.*)$')
            $prefix = 'STAGE_'
        }
        if (!$match.Success) { continue }
        $fields = @{}
        foreach ($field in [regex]::Matches($match.Groups[2].Value,'(\w+)=([^\s]+)')) {
            $fields[$field.Groups[1].Value] = $field.Groups[2].Value
        }
        if ($match.Groups[1].Value -eq 'STATE' -and $null -ne $sampleFrame) {
            $fields.csvFrame = $sampleFrame
            $sampleFrame = $null
        }
        $events.Add([pscustomobject]@{
            Type = $prefix + $match.Groups[1].Value
            Index = $i
            Data = $fields
            Raw = $line
        })
    }
    $events.ToArray()
}

function Same-Destination ($Pending, $Reloaded) {
    foreach ($key in 'phase','floor','visit','drawn','saved') {
        if (!$Pending.Data.ContainsKey($key) -or $Pending.Data[$key] -cne $Reloaded.Data[$key]) { return $false }
    }
    return ($Pending.Data.passage -eq 'return' -and $Reloaded.Data.passage -eq 'none' -and
            $Reloaded.Data.presented -eq $Pending.Data.drawn -and [double]$Reloaded.Data.x -lt -1000 -and
            [Math]::Abs([double]$Reloaded.Data.z - 418.15) -le 10)
}

function Assert-Verdict ($Verdict, [int] $Floor, [string] $Id, [string] $Choice,
                         [int] $Correct, [int] $Destination) {
    $data = $Verdict.Data
    Require ($data.floor -eq "$Floor" -and $data.presented -eq $Id -and $data.choice -eq $Choice -and
             $data.correct -eq "$Correct" -and $data.destination -eq "$Destination" -and $data.saved -eq '1') (
             "Verdict inattendu au +$Floor pour $Id via $Choice : $($Verdict.Raw)")
}

function Assert-Joint ($Events, $Presented, $Verdict, [string] $Id) {
    $window = @($Events | Where-Object { $_.Index -gt $Presented.Index -and $_.Index -lt $Verdict.Index })
    $placed = @($window | Where-Object { $_.Type -eq 'PLACE' -and $_.Data.marker -eq $joints[$Id] })
    $triggered = @($window | Where-Object { $_.Type -eq 'STAGE_triggered' -and
        $_.Data.visit -eq $Presented.Data.visit -and $_.Data.anomaly -eq $Id })
    Require ($placed.Count -eq 1 -and $triggered.Count -eq 1) "Franchissement unique du joint attendu pour $Id."
    $walk = @($window | Where-Object { $_.Type -eq 'KEY' -and $_.Data.Key -eq 'W' -and
        $_.Data.Pressed -eq 'true' -and $_.Index -gt $placed[0].Index -and $_.Index -lt $triggered[0].Index })
    Require ($walk.Count -eq 1) "Effet $Id déclenché en dehors de la marche après placement."
    if ($Id -in 'A04','A06') {
        $settled = @($window | Where-Object { $_.Type -eq 'STAGE_settled' -and $_.Data.visit -eq $Presented.Data.visit -and
            $_.Data.anomaly -eq $Id -and $_.Index -gt $triggered[0].Index })
        Require ($settled.Count -eq 1) "Fin d’animation non démontrée pour $Id."
    }
}
 
function Assert-Restored ($Events, $Presented, $Verdict, [string] $Id) {
    $restored = @($Events | Where-Object { $_.Type -eq 'STAGE_restored' -and $_.Data.visit -eq $Presented.Data.visit -and
            $_.Data.anomaly -eq $Id -and $_.Index -gt $Verdict.Index })
    Require ($restored.Count -ge 1) "Trace de restauration absente après $Id."
}

function Assert-Link ($Events, $Verdict) {
    $visit = $Verdict.Data.visit
    $route = $Verdict.Data.choice
    $destination = $Verdict.Data.destination
    $starts = @($Events | Where-Object { $_.Type -eq 'LINK_START' -and $_.Data.visit -eq $visit })
    $ends = @($Events | Where-Object { $_.Type -eq 'LINK_END' -and $_.Data.visit -eq $visit })
    Require ($starts.Count -eq 1 -and $ends.Count -eq 1) "Début ou raccord unique absent pour la visite $visit."
    $start = $starts[0]
    $end = $ends[0]
    Require ($Verdict.Index -lt $start.Index -and $start.Index -lt $end.Index -and
            $start.Data.saved -eq '1' -and $start.Data.route -eq $route -and $end.Data.route -eq $route -and
            $start.Data.destination -eq $destination -and $end.Data.destination -eq $destination) (
            "Ordre verdict, passage, raccord ou destination incohérent pour la visite $visit.")
    $next = @($Events | Where-Object { $_.Type -eq 'PRESENT' -and $_.Data.visit -eq ([string]([int]$visit + 1)) })
    Require ($next.Count -eq 1 -and $next[0].Index -gt $end.Index -and $next[0].Data.floor -eq $destination) (
            "La destination doit être présentée après le raccord de la visite $visit.")
    $fromGate = if ($route -eq 'descend') { 3700.0 } else { -1000.0 }
    $seamX = if ($route -eq 'descend') { 4170.0 } else { -1640.0 }
    $seamY = if ($route -eq 'descend') { 350.0 } else { -420.0 }
    $arrivalX = if ($destination -eq '0') { 920.0 } else { -1640.0 }
    $arrivalY = if ($destination -eq '0') { 610.0 } else { -640.0 }
    $arrivalZ = if ($destination -eq '0') { -2141.85 } else { 418.15 }
    foreach ($key in 'from_x','from_y','to_x','to_y','to_z','local_speed','local_speed_after','velocity_delta',
                     'local_yaw','local_yaw_after','local_pitch','local_pitch_after') {
        Require ($end.Data.ContainsKey($key)) "Champ $key absent de la trace du raccord."
    }
    Require ($start.Data.ContainsKey('x') -and [Math]::Abs([double]$start.Data.x - $fromGate) -le 55 -and
            [Math]::Abs([double]$end.Data.from_x - $seamX) -le 125 -and
            [Math]::Abs([double]$end.Data.from_y - $seamY) -le 55 -and
            [Math]::Abs([double]$end.Data.to_x - $arrivalX) -le 125 -and
            [Math]::Abs([double]$end.Data.to_y - $arrivalY) -le 60 -and
            [Math]::Abs([double]$end.Data.to_z - $arrivalZ) -le 40) "Raccord hors de la zone prévue pour la visite $visit."
    Require ([double]$end.Data.local_speed -ge 30 -and
            [Math]::Abs([double]$end.Data.local_speed - [double]$end.Data.local_speed_after) -le 0.15 -and
            [double]$end.Data.velocity_delta -le 0.15 -and
            [Math]::Abs([Math]::IEEERemainder([double]$end.Data.local_yaw - [double]$end.Data.local_yaw_after, 360)) -le 0.15 -and
            [Math]::Abs([double]$end.Data.local_pitch - [double]$end.Data.local_pitch_after) -le 0.15) (
            "Le raccord de la visite $visit modifie la vitesse ou le regard dans le repère du couloir.")
    Require (@($Events | Where-Object { $_.Type -eq 'STAGE_restored' -and $_.Data.visit -eq $visit -and
                $_.Index -gt $start.Index -and $_.Index -lt $end.Index }).Count -eq 0) (
                "Le décor de la visite $visit doit rester en place jusqu’au raccord.")
    [pscustomobject]@{ Start = $start; End = $end; Next = $next[0] }
}

function Read-ShotPose ($Events, [string] $Label) {
    $shots = @($Events | Where-Object { $_.Type -eq 'CAPTURE' -and $_.Data.Name -eq $Label })
    Require ($shots.Count -eq 1) "Capture unique attendue pour $Label."
    $shot = $shots[0]
    $state = $Events | Where-Object { $_.Type -eq 'STATE' -and $_.Index -lt $shot.Index -and $_.Data.ContainsKey('csvFrame') } |
        Select-Object -Last 1
    Require ($null -ne $state -and $shot.Data.Frame -eq ($state.Data.csvFrame + 1)) "Pose de la trame précédente absente pour $Label."
    [ordered]@{
        label = $Label; frame = $shot.Data.Frame; sampleFrame = $state.Data.csvFrame
        index = $state.Index; x = [double]$state.Data.x; y = [double]$state.Data.y; z = [double]$state.Data.z
        yaw = [double]$state.Data.yaw; pitch = [double]$state.Data.pitch; floor = [int]$state.Data.floor
        phase = $state.Data.phase; passage = $state.Data.passage; shown = $state.Data.presented
    }
}

function Inspect ([string] $Name, [string[]] $Lines) {
    $levels = @($Lines | Where-Object { $_ -match 'LogLoad: LoadMap:\s+' })
    Require ($levels.Count -eq 1 -and $levels[0] -match 'LogLoad: LoadMap: /Game/Mall8/Demo/Mall8Demo(?:\?[^\s]+)?\s*$') 'Carte active incorrecte.'
    Require (@($Lines | Where-Object { $_ -match "LogLoad: Game class is 'Mall8DemoMode'\s*$" }).Count -eq 1) 'Mode joueur incorrect.'
    Require (!($Lines -match 'MALL8 DEMO (SCENE |PLACE_FAILED |WRITE_PENDING |LINK_FAILED |PLACE (?:unknown|blocked|wrong_passage)=|FORCE refused|KEY refused)|MALL8_DEMO_STAGE A02 could not move' )) 'Défaut de scène, sauvegarde ou placement signalé.'
    $events = @(Read-Trace $Lines)
    $present = @($events | Where-Object Type -eq 'PRESENT')
    $learn = @($events | Where-Object Type -eq 'LEARN')
    $streets = @($events | Where-Object Type -eq 'STREET')
    $verdicts = @($events | Where-Object Type -eq 'VERDICT')
    $states = @($events | Where-Object Type -eq 'STATE')
    $capturePoses = @()
    Require (@($verdicts | Group-Object { $_.Data.visit } | Where-Object Count -ne 1).Count -eq 0) 'Double verdict sur une visite.'
    Require ($present.Count -ge 1 -and $present[0].Data.saved -eq '1') 'Aucune visite enregistrée et présentée.'
    if ($Name -ne 'ResumeRead') {
        Require ($present[0].Data.phase -eq 'tutorial' -and $present[0].Data.floor -eq '8' -and
                $present[0].Data.presented -eq 'Normal') 'Témoin normal au huitième absent.'
        Require ($learn.Count -eq 1 -and $learn[0].Data.floor -eq '8' -and $learn[0].Data.phase -eq 'evaluated') 'Fin unique du repérage non démontrée.'
    }
    if ($Name -eq 'ResumeWrite') {
        Require (@($events | Where-Object Type -eq 'LINK_START').Count -eq 1 -and
                @($events | Where-Object Type -eq 'LINK_END').Count -eq 0) 'La fermeture doit interrompre le passage après le verdict.'
    } else {
        Require (@($events | Where-Object Type -eq 'LINK_START').Count -eq $verdicts.Count -and
                @($events | Where-Object Type -eq 'LINK_END').Count -eq $verdicts.Count) (
                'Chaque verdict doit donner exactement un raccord terminé.')
        foreach ($verdict in $verdicts) { $null = Assert-Link $events $verdict }
    }

    if ($learn.Count) {
        $seen = @($events | Where-Object Type -eq 'GALLERY')
        Require ($seen.Count -eq 1 -and $seen[0].Index -lt $learn[0].Index) 'Le repérage doit passer une fois par la porte de service avant la plaque.'
    }
    switch ($Name) {
        'Reperage' {
            Require ($verdicts.Count -eq 0) 'Verdict déclenché pendant le témoin.'
            $first = @($events | Where-Object { $_.Type -eq 'PLACE' -and $_.Data.marker -eq 'Learn' })
            Require ($first.Count -eq 2 -and $first[0].Index -lt $seen[0].Index) 'La plaque doit être essayée avant et après la galerie.'
            Require ([Math]::Abs([double]$states[0].Data.x - 2140) -le 5) 'La partie doit s’ouvrir face à l’escalator.'
            $back = @($present | Where-Object { $_.Index -gt $first[0].Index -and $_.Index -lt $seen[0].Index -and
                [Math]::Abs([double]$_.Data.x - 2140) -le 60 -and $_.Data.phase -eq 'tutorial' })
            Require ($back.Count -ge 1) 'Une descente sans repérage doit ramener au départ.'
        }
        'Fresh' {
            Require ($verdicts.Count -eq 0) 'Verdict déclenché pendant le témoin.'
            $wrongFacing = @($events | Where-Object { $_.Type -eq 'PLACE' -and $_.Data.marker -eq 'LearnBack' })
            $returnIn = @($events | Where-Object { $_.Type -eq 'PLACE' -and $_.Data.marker -eq 'ReturnExit' })
            $rightFacing = @($events | Where-Object { $_.Type -eq 'PLACE' -and $_.Data.marker -eq 'Learn' })
            Require ($wrongFacing.Count -eq 1 -and $returnIn.Count -eq 1 -and $rightFacing.Count -eq 1 -and
                    $wrongFacing[0].Index -lt $returnIn[0].Index -and $returnIn[0].Index -lt $rightFacing[0].Index -and
                    $rightFacing[0].Index -lt $learn[0].Index) 'Le témoin doit rester ouvert à contresens et se terminer face à la plaque.'
            $checks = @($events | Where-Object { $_.Type -eq 'STATE' -and $_.Data.phase -eq 'tutorial' -and
                $_.Index -gt $wrongFacing[0].Index -and $_.Index -lt $rightFacing[0].Index })
            Require ($checks.Count -ge 3) 'États du contre-essai de repérage non relevés.'
            $read = @($events | Where-Object { $_.Type -eq 'KEY' -and $_.Data.Key -eq 'E' -and
                $_.Data.Pressed -eq 'true' -and $_.Index -gt $wrongFacing[0].Index -and $_.Index -lt $returnIn[0].Index })
            Require ($read.Count -eq 1) 'Appui E face opposée non consigné.'
        }
        'Errors' {
            Require ($verdicts.Count -eq 2) 'Deux mauvais choix sont attendus.'
            Assert-Verdict $verdicts[0] 8 'A01' 'descend' 0 8
            Assert-Verdict $verdicts[1] 1 'Normal' 'return' 0 8
            Require ($present[-1].Index -gt $verdicts[-1].Index -and $present[-1].Data.floor -eq '8') 'Retour au +8 non présenté.'
        }
        'Eight' {
            Require ($verdicts.Count -eq $draws.Count -and $streets.Count -eq 1) 'Huit choix et une sortie sont attendus.'
            for ($i = 0; $i -lt $draws.Count; $i++) {
                $id = $draws[$i]
                $v = $verdicts[$i]
                $floor = 8 - $i
                $approach = if ($id -eq 'Normal') { 'descend' } else { 'return' }
                Assert-Verdict $v $floor $id $approach 1 ($floor - 1)
                $state = @($present | Where-Object { $_.Data.visit -eq $v.Data.visit -and $_.Index -lt $v.Index })
                Require ($state.Count -eq 1 -and $state[0].Data.phase -eq 'evaluated' -and
                        $state[0].Data.drawn -eq $id -and $state[0].Data.presented -eq $id -and $state[0].Data.saved -eq '1') (
                        "Tirage affiché différent de la référence à la visite $($v.Data.visit).")
                Require ([int]$v.Data.visit -eq ([int]$present[0].Data.visit + $i + 1)) 'Visites tirées non consécutives.'
                if ($joints.ContainsKey($id)) { Assert-Joint $events $state[0] $v $id }
                if ($id -ne 'Normal') { Assert-Restored $events $state[0] $v $id }
            }
            $ground = @($present | Where-Object { $_.Data.phase -eq 'ground' -and $_.Data.floor -eq '0' -and $_.Data.saved -eq '1' })
            Require ($ground.Count -eq 1 -and $ground[0].Index -gt $verdicts[-1].Index -and
                    $streets[0].Index -gt $ground[0].Index -and $streets[0].Data.phase -eq 'completed' -and
                    $streets[0].Data.saved -eq '1' -and $streets[0].Data.visit -eq $ground[0].Data.visit) 'Distinction du RDC et de la sortie non démontrée.'
        }
        { $_ -in 'Walk','WalkReturn' } {
            Require (@($events | Where-Object Type -eq 'PLACE').Count -eq 0) 'Un placement rend la marche non concluante.'
            Require ($present.Count -eq 3 -and $verdicts.Count -eq 1 -and $streets.Count -eq 0) 'Visites ou verdict inattendus en marche longue.'
            $route = if ($Name -eq 'Walk') { 'descend' } else { 'return' }
            $id = if ($Name -eq 'Walk') { 'Normal' } else { 'A05' }
            $turn = if ($Name -eq 'Walk') { 'D' } else { 'A' }
            $verdict = $verdicts[0]
            Assert-Verdict $verdict 8 $id $route 1 7
            $link = Assert-Link $events $verdict
            $origin = $present[1]
            Require ($origin.Data.phase -eq 'evaluated' -and $origin.Data.floor -eq '8' -and
                    $origin.Data.drawn -eq $id -and $origin.Data.presented -eq $id -and
                    $origin.Data.saved -eq '1' -and $origin.Data.visit -eq $verdict.Data.visit) (
                    'La première visite évaluée est incorrecte.')
            Require ($learn[0].Data.ContainsKey('x') -and
                    [Math]::Abs([double]$learn[0].Data.x - 2820) -le 60) 'Le témoin doit finir à la plaque.'
            $turns = @($events | Where-Object { $_.Type -eq 'KEY' -and $_.Data.Key -eq $turn -and
                $_.Data.Pressed -eq 'true' -and $_.Index -gt $link.Start.Index -and $_.Index -lt $link.End.Index })
            $paused = @($states | Where-Object { $_.Data.passage -eq $route -and
                $_.Index -gt $link.Start.Index -and $_.Index -lt $link.End.Index })
            Require ($turns.Count -eq 1 -and $paused.Count -ge 2) 'Le virage et un arrêt dans le passage sont attendus après le verdict.'
            Require ([Math]::Abs([double]$paused[-2].Data.x - [double]$paused[-1].Data.x) -le 8 -and
                    [Math]::Abs([double]$paused[-2].Data.y - [double]$paused[-1].Data.y) -le 8 -and
                    [Math]::Abs([double]$link.End.Data.local_yaw) -ge 45) (
                    'Une pause après le verdict et une reprise avec le regard décentré sont attendues.')
            Require ($states[-1].Index -gt $link.Next.Index -and $states[-1].Data.floor -eq '7' -and
                    [double]$states[-1].Data.x -gt -980 -and [double]$states[-1].Data.x -lt 100 -and
                    [Math]::Abs([double]$states[-1].Data.y + 46) -le 140) (
                    "La marche après le raccord doit entrer dans la nouvelle galerie : $($states[-1].Raw)")
            if ($Render -and $Name -eq 'Walk') {
                $capturePoses = @($walkShots | ForEach-Object { Read-ShotPose $events $_ })
                $upper, $flight, $landing, $next = $capturePoses
                Require ($upper.phase -eq 'evaluated' -and $upper.floor -eq 8 -and $upper.x -ge 2700 -and $upper.x -le 2960 -and
                         [Math]::Abs($upper.z - 418.15) -le 12 -and $upper.index -lt $link.Start.Index) 'La vue du petit numéro doit précéder la première marche.'
                Require ($flight.floor -eq 8 -and $flight.x -ge 3070 -and $flight.x -le 3545 -and $flight.z -gt 120 -and
                         $flight.z -lt 385 -and $flight.index -lt $link.Start.Index) 'La vue intermédiaire doit se situer dans la volée.'
                Require ($landing.passage -eq 'descend' -and $landing.x -ge 3800 -and $landing.x -le 3950 -and
                         [Math]::Abs($landing.z - 98.15) -le 12 -and $landing.index -gt $link.Start.Index -and
                         $landing.index -lt $link.End.Index) 'La vue basse doit se trouver après le seuil et avant le virage.'
                Require ($next.floor -eq 7 -and $next.passage -eq 'none' -and $next.x -gt -980 -and
                         $next.index -gt $link.End.Index) 'La vue finale doit se trouver dans la galerie du +7.'
            }
        }
        'Panneau' {
            Require ($verdicts.Count -eq 0 -and $present.Count -eq 8 -and $streets.Count -eq 0) 'Six prises de panneau, sans verdict, sont attendues.'
            $capturePoses = @($panelShots | ForEach-Object { Read-ShotPose $events $_ })
            for ($i = 0; $i -lt 3; $i++) {
                $normal = $capturePoses[$i * 2]
                $anomaly = $capturePoses[$i * 2 + 1]
                $floor = @(8,4,1)[$i]
                Require ($normal.shown -eq 'Normal' -and $anomaly.shown -eq 'A01' -and
                    $normal.floor -eq $floor -and $anomaly.floor -eq $floor -and
                    $normal.x -lt 3000 -and $anomaly.x -lt 3000) (
                    "Paires normal/A01 absentes au +$floor.")
                foreach ($axis in 'x','y','z','yaw','pitch') {
                    Require ([Math]::Abs($normal[$axis] - $anomaly[$axis]) -le 2) "Poses du panneau différentes au +$floor sur $axis."
                }
            }
        }
        'ResumeWrite' {
            Require ($verdicts.Count -eq 1) 'Un seul verdict attendu avant la fermeture.'
            Assert-Verdict $verdicts[0] 8 'A05' 'return' 1 7
            Require ($present[-1].Index -lt $verdicts[0].Index -and $states[-1].Index -gt $verdicts[0].Index -and
                    $states[-1].Data.floor -eq '7' -and $states[-1].Data.drawn -eq 'A01' -and
                    $states[-1].Data.saved -eq '1' -and $states[-1].Data.passage -eq 'return') 'Destination +7 attendue avant la fermeture.'
        }
        'ResumeRead' {
            Require ($verdicts.Count -eq 0 -and $learn.Count -eq 0 -and $present.Count -eq 1) 'Un nouveau verdict ou une nouvelle visite après reprise.'
        }
        'Anomaly' {
            Require ($verdicts.Count -eq 6) 'Les six anomalies doivent donner chacune un verdict.'
            for ($i = 0; $i -lt 6; $i++) {
                $id = "A0$($i+1)"
                $v = $verdicts[$i]
                Assert-Verdict $v 8 $id 'return' 1 7
                $state = @($present | Where-Object { $_.Data.visit -eq $v.Data.visit -and $_.Index -lt $v.Index })
                Require ($state.Count -eq 1 -and $state[0].Data.presented -eq $id -and $state[0].Data.saved -eq '1') "Variante $id non présentée."
                if ($joints.ContainsKey($id)) { Assert-Joint $events $state[0] $v $id }
                if ($id -ne 'Normal') { Assert-Restored $events $state[0] $v $id }
                $end = if ($i -lt 5) { $verdicts[$i+1].Index } else { [int]::MaxValue }
                Require (@($present | Where-Object { $_.Index -gt $v.Index -and $_.Index -lt $end -and
                        $_.Data.presented -eq 'Normal' -and $_.Data.floor -eq '7' }).Count -gt 0) (
                        "Retour au normal non présenté après $id.")
            }
        }
    }
    [pscustomobject]@{ LastPresent = $present[-1]; LastState = $states | Select-Object -Last 1; Verdicts = $verdicts.Count;
        Events = $events; CapturePoses = $capturePoses }
}

function Invoke-Case ([string] $Name, [string] $Profile) {
    $run = Join-Path $qaRoot ("Jeu-$Name-" + (Get-Date -Format 'yyyyMMdd-HHmmssfff'))
    New-Item -ItemType Directory -Path $run | Out-Null
    if (!$Profile) {
        $Profile = Join-Path $run 'User'
        New-Item -ItemType Directory -Path $Profile | Out-Null
    }
    $calendar = Get-Calendar $Name $run
    $caseSeed = if ($Name -eq 'Walk') { $walkSeed } else { $seed }
    $log = Join-Path $run 'Windows.log'
    $receiptPath = Join-Path $run 'execution.json'
    $launchArgs = @('/Game/Mall8/Demo/Mall8Demo','-Unattended','-NoSplash','-NoVSync',
        '-UseFixedTimeStep','-fps=30','-ExitAfterCsvProfiling','-Mall8DemoQA','-Mall8DemoTrace',
        "-Mall8DemoSeed=$caseSeed", "-UserDir=$Profile", "-abslog=$log", '-forcelogflush',
        ('-ExecCmds=EnableCheats,CsvProfile Frames={0}' -f $calendar.FrameCount),
        ('-csvExecCmds={0}' -f ($calendar.Events -join ',')))
    if ($Render) { $launchArgs += @('-d3d11','-RenderOffScreen','-Windowed','-ResX=1280','-ResY=720') }
    else { $launchArgs += '-NullRHI' }
    if (!$Audio) { $launchArgs += '-NoSound' }
    $receipt = [ordered]@{
        scenario = $Name; executable = $binary; package = $root; buildSha256 = $sha
        containers = $containers; profile = $Profile; log = $log; arguments = $launchArgs
        events = $calendar.Events; seed = $caseSeed; expectedDraws = $draws; begun = (Get-Date).ToString('o')
    }
    $receipt | ConvertTo-Json -Depth 7 | Set-Content -LiteralPath $receiptPath -Encoding utf8
    $process = $null
    try {
        $info = [Diagnostics.ProcessStartInfo]::new($binary)
        $info.WorkingDirectory = Split-Path -Parent $binary
        $info.UseShellExecute = $false
        $info.CreateNoWindow = $true
        foreach ($entry in @{ TEMP = 'Temp'; TMP = 'Temp'; LOCALAPPDATA = 'LocalAppData'; APPDATA = 'AppData' }.GetEnumerator()) {
            $folder = Join-Path $run $entry.Value
            New-Item -ItemType Directory -Force -Path $folder | Out-Null
            $info.Environment[$entry.Key] = $folder
        }
        foreach ($arg in $launchArgs) { $info.ArgumentList.Add($arg) }
        $process = [Diagnostics.Process]::Start($info)
        $receipt.pid = $process.Id
        Write-Host "QA $Name · PID $($process.Id) · $run"
        if (!$process.WaitForExit($TimeoutSeconds * 1000)) {
            $receipt.timedOut = $true
            throw "Délai du scénario $Name dépassé."
        }
        $receipt.timedOut = $false
        $receipt.exitCode = $process.ExitCode
        Require ($process.ExitCode -eq 0 -and (Test-Path -LiteralPath $log -PathType Leaf)) "Exécution $Name en échec."
        $observed = Inspect $Name @(Get-Content -LiteralPath $log)
        $receipt.trace = @($observed.Events | ForEach-Object Raw)
        $receipt.verdicts = $observed.Verdicts
        $receipt.lastPresent = $observed.LastPresent.Data
        $receipt.lastState = $observed.LastState.Data
        if ($Name -in 'Walk','WalkReturn','Panneau' -and $Render) {
            $shots = switch ($Name) {
                'Walk' { $walkShots }
                'WalkReturn' { $returnShots }
                'Panneau' { $panelShots }
            }
            $receipt.images = @($shots | ForEach-Object {
                $imagePath = Join-Path $run "$_.png"
                Require ((Test-Path -LiteralPath $imagePath -PathType Leaf) -and (Get-Item -LiteralPath $imagePath).Length -gt 0) (
                    "Capture de marche manquante : $imagePath")
                @{ path = $imagePath; sha256 = (Get-FileHash -LiteralPath $imagePath).Hash }
            })
            $receipt.capturePoses = $observed.CapturePoses
        }
        $receipt.saveSlots = @(Get-ChildItem -LiteralPath $Profile -File -Recurse -Filter 'run.?' |
            Where-Object { $_.Name -in 'run.a','run.b' } |
            ForEach-Object { @{ path = $_.FullName; sha256 = (Get-FileHash -LiteralPath $_.FullName).Hash } })
        if ($Name -like 'Resume*') { Require ($receipt.saveSlots.Count -gt 0) 'Aucun slot créé dans le profil dédié.' }
        $receipt.result = 'passed'
        [pscustomobject]@{ Path = $receiptPath; Profile = $Profile; LastPresent = $observed.LastPresent; LastState = $observed.LastState }
    } catch {
        $receipt.result = 'failed'
        $receipt.error = $_.Exception.Message
        throw "$($receipt.error) Voir $receiptPath."
    } finally {
        if ($process) {
            if (!$process.HasExited) { $process.Kill($true); [void]$process.WaitForExit(10000) }
            $process.Dispose()
        }
        $receipt.ended = (Get-Date).ToString('o')
        $receipt | ConvertTo-Json -Depth 7 | Set-Content -LiteralPath $receiptPath -Encoding utf8
    }
}

function Test-TraceOracle {
    $fixture = [Collections.Generic.List[string]]::new()
    $fixture.Add("LogLoad: LoadMap: /Game/Mall8/Demo/Mall8Demo?Name=Player")
    $fixture.Add("LogLoad: Game class is 'Mall8DemoMode'")
    $fixture.Add('MALL8 DEMO PRESENT phase=tutorial floor=8 visit=1 drawn=Normal presented=Normal saved=1')
    $fixture.Add('MALL8 DEMO GALLERY phase=tutorial floor=8 visit=1 drawn=Normal presented=Normal saved=1')
    $fixture.Add('MALL8 DEMO LEARN phase=evaluated floor=8 visit=2 drawn=A05 presented=A05 saved=1')
    for ($i = 0; $i -lt $draws.Count; $i++) {
        $id = $draws[$i]
        $visit = $i + 2
        $floor = 8 - $i
        $direction = if ($id -eq 'Normal') { 'descend' } else { 'return' }
        $fixture.Add("MALL8 DEMO PRESENT phase=evaluated floor=$floor visit=$visit drawn=$id presented=$id saved=1")
        if ($joints.ContainsKey($id)) {
            $fixture.Add("MALL8 DEMO PLACE marker=$($joints[$id])")
            $fixture.Add('LogCsvProfiler: Display: CSVEvent "CsvExecCommand : Mall8DemoKey W true" [Frame 170]')
            $fixture.Add("MALL8_DEMO_STAGE triggered visit=$visit anomaly=$id")
            if ($id -in 'A04','A06') { $fixture.Add("MALL8_DEMO_STAGE settled visit=$visit anomaly=$id") }
        }
        $fixture.Add("MALL8 DEMO VERDICT visit=$visit floor=$floor choice=$direction presented=$id correct=1 destination=$($floor-1) saved=1")
        $thresholdX = if ($direction -eq 'descend') { '3709' } else { '-1010' }
        $seamX = if ($direction -eq 'descend') { '4170' } else { '-1640' }
        $seamY = if ($direction -eq 'descend') { '355' } else { '-431' }
        $arrival = if ($floor -eq 1) { 'to_x=920 to_y=625 to_z=-2141.85' } else { 'to_x=-1640 to_y=-625 to_z=418.15' }
        $fixture.Add("MALL8 DEMO LINK_START route=$direction visit=$visit destination=$($floor-1) saved=1 x=$thresholdX")
        $fixture.Add("MALL8 DEMO LINK_END route=$direction visit=$visit destination=$($floor-1) from_x=$seamX from_y=$seamY $arrival local_speed=550 local_speed_after=550 velocity_delta=0 local_yaw=-5 local_yaw_after=-5 local_pitch=1 local_pitch_after=1")
        if ($id -ne 'Normal') { $fixture.Add("MALL8_DEMO_STAGE restored visit=$visit anomaly=$id") }
    }
    $fixture.Add('MALL8 DEMO PRESENT phase=ground floor=0 visit=10 drawn=Normal presented=Normal saved=1')
    $fixture.Add('MALL8 DEMO STREET phase=completed floor=0 visit=10 drawn=Normal presented=Normal saved=1')
    Require ((Inspect 'Eight' $fixture.ToArray()).Verdicts -eq 8) 'La trace synthétique complète doit réussir.'
    foreach ($fault in 'Gallery','Verdict','Joint','Street','Link','Momentum','EarlyDestination') {
        $variant = switch ($fault) {
            'Gallery' { $fixture.ToArray() | Where-Object { $_ -notmatch 'MALL8 DEMO GALLERY ' } }
            'Verdict' { $fixture.ToArray() -replace 'choice=return presented=A05','choice=descend presented=A05' }
            'Joint' { $fixture.ToArray() | Where-Object { $_ -notmatch 'triggered visit=2 ' } }
            'Street' { $fixture.ToArray() | Where-Object { $_ -notmatch 'MALL8 DEMO STREET ' } }
            'Link' { $fixture.ToArray() | Where-Object { $_ -notmatch 'LINK_END route=return visit=2 ' } }
            'Momentum' { $fixture.ToArray() -replace 'local_speed_after=550 velocity_delta=0','local_speed_after=0 velocity_delta=550' }
            'EarlyDestination' {
                $early = $fixture.ToArray() | Where-Object { $_ -match 'PRESENT phase=evaluated floor=7 visit=3 ' }
                foreach ($line in $fixture) {
                    if ($line -match 'LINK_END route=return visit=2 ') { $early }
                    if ($line -ne $early) { $line }
                }
            }
        }
        $rejected = $false
        try { $null = Inspect 'Eight' $variant } catch { $rejected = $true }
        Require $rejected "L’oracle aurait accepté le défaut synthétique $fault."
    }
    [pscustomobject]@{ scenario = 'Oracle synthétique'; frames = '-'; commands = '-'; controle = '1 positif et 7 refus' }
}
if ($DryRun) {
    Test-TraceOracle
    foreach ($name in 'Reperage','Fresh','Errors','Eight','ResumeWrite','ResumeRead','Anomaly','Walk','WalkReturn','Panneau') {
        $plan = Get-Calendar $name $PSScriptRoot
        Require ($plan.FrameCount -gt 95 -and $plan.Events[-1] -match '^\d+:FlushLog$') "Calendrier $name invalide."
        $downKeys = @($plan.Events | Where-Object { $_ -match ':Mall8DemoKey \w+ true$' })
        $upKeys = @($plan.Events | Where-Object { $_ -match ':Mall8DemoKey \w+ false$' })
        Require ($downKeys.Count -eq $upKeys.Count) "Touche non relâchée dans $name."
        if ($name -eq 'Eight') {
            Require (!($plan.Events -match 'Mall8Demo(Fresh|Force)')) 'Forçage détecté dans le parcours libre.'
            Require (@($plan.Events -match 'Mall8DemoPlace Joint').Count -eq 3) 'Trois joints attendus.'
            Require (@($plan.Events -match 'Mall8DemoPlace Seam').Count -eq 8) 'Huit raccords attendus.'
        }
        if ($name -in 'Walk','WalkReturn') {
            Require (!($plan.Events -match 'Mall8Demo(Place|Fresh|Force)') -and $downKeys.Count -ge 3) (
                'Les marches continues utilisent seulement les commandes de déplacement.')
            if ($Render) { Require (@($plan.Events -match ':Shot ').Count -eq 4) 'Quatre captures sont attendues.' }
        }
        if ($name -eq 'Walk' -and $Render) {
            foreach ($frame in 712,734,764,941) {
                Require (@($plan.Events -match "^${frame}:Shot ").Count -eq 1 -and
                         ($plan.Events -contains "$($frame - 1):Mall8DemoState")) "Capture ou pose absente autour de la trame $frame."
            }
        }
        if ($name -eq 'Panneau') {
            Require (@($plan.Events -match 'Mall8DemoForce (8|4|1) (Normal|A01)$').Count -eq 6) 'Le panneau exige des paires normal/A01 aux +8, +4 et +1.'
            if ($Render) { Require (@($plan.Events -match ':Shot ').Count -eq 6) 'Six vues comparables du panneau sont attendues.' }
        }
        [pscustomobject]@{ scenario = $name; frames = $plan.FrameCount; commands = $plan.Events.Count; controle = "calendrier valide" }
    }
    return
}

Require (![string]::IsNullOrWhiteSpace($Package)) 'Fournir le chemin du paquet avec -Package.'
Require (![string]::IsNullOrWhiteSpace($qaRoot)) 'Fournir un dossier de preuve isolé avec -ProofRoot.'
Require ($Scenario -ne 'Panneau' -or $Render) 'Le scénario Panneau exige -Render.'
$root = (Get-Item -LiteralPath $Package).FullName
$binary = Join-Path $root 'Mall8Escalator\Binaries\Win64\Mall8Escalator.exe'
Require (Test-Path -LiteralPath $binary -PathType Leaf) "Exécutable du paquet introuvable : $binary"
$sha = (Get-FileHash -LiteralPath $binary).Hash
$pak = Join-Path $root 'Mall8Escalator\Content\Paks'
$containers = @(Get-ChildItem -LiteralPath $pak -File | Where-Object Extension -in '.pak','.ucas','.utoc' |
    ForEach-Object { @{ path = $_.Name; bytes = $_.Length; sha256 = (Get-FileHash -LiteralPath $_.FullName).Hash } })
Require ($containers.Count -ge 1) 'Aucun conteneur de contenu cuisiné.'
$names = if ($Scenario -eq 'All') { @('Boot','Reperage','Fresh','Errors','Eight','Resume','Anomaly') } else { @($Scenario) }

if ('Boot' -in $names) {
    $boot = Join-Path $bootTools 'Essayer-DemoWindows.ps1'
    $receipt = & $boot -Package $root -ProofRoot $qaRoot -Scenario Boot -TimeoutSeconds $TimeoutSeconds -Render:$Render |
        Select-Object -Last 1
    & python -X utf8 -B (Join-Path $bootTools 'Verifier-DemoWindowsTrace.py') $receipt
    Require ($LASTEXITCODE -eq 0) "Oracle du démarrage en échec. Voir $receipt."
    $names = @($names | Where-Object { $_ -ne 'Boot' })
}
if (!$names.Count) { return }

if (Get-Process -Name 'UnrealEditor','UnrealEditor-Cmd','cl','UnrealPak','Mall8Escalator' -ErrorAction SilentlyContinue |
    Where-Object { "$($_.Id)" -notin ("$env:MALL8_PROCESSUS_BLOQUES" -split ',') }) {
    throw 'Fenêtre de recette indisponible : un processus de jeu ou de fabrication existe.'
}
New-Item -ItemType Directory -Force -Path $qaRoot | Out-Null
$lease = [IO.File]::Open((Join-Path $qaRoot 'qa.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
try {
    foreach ($name in $names) {
        if ($name -eq 'Resume') {
            $before = Invoke-Case 'ResumeWrite' ''
            $after = Invoke-Case 'ResumeRead' $before.Profile
            $matched = Same-Destination $before.LastState $after.LastPresent
            $comparison = Join-Path (Split-Path -Parent $after.Path) 'comparaison-reprise.json'
            $summary = [pscustomobject]@{
                scenario = 'Resume'
                result = if ($matched) { 'passed' } else { 'failed' }
                before = $before.Path; after = $after.Path
                beforeState = $before.LastState.Data; afterState = $after.LastPresent.Data
                comparison = $comparison
            }
            $summary | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $comparison -Encoding utf8
            Require $matched "États de reprise divergents. Voir $comparison."
            $summary
        } else {
            $result = Invoke-Case $name ''
            [pscustomobject]@{ scenario = $name; result = 'passed'; receipt = $result.Path }
        }
    }
} finally {
    $lease.Dispose()
}
