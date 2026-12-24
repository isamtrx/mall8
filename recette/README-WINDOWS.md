# Qualification de la travée Windows Mall8

La V9 Windows Development du 4 décembre 2026 est la travée étalon. L’accord de reprise couvre le départ au 8, les dix premiers mètres, la lecture du 7 depuis le palier haut et le retour. Le cahier réserve la boucle jusqu’à la rue, les six anomalies et les tests joueurs à des lots suivants. [Mandat de la travée](../local/mall8/Logs/Production-Lot1-v9/Controle/mandat-travee.md) · [Cahier de production V1, p. 2, 4–6 et 13–14](../local/cahier/MALL8_Cahier_de_production.pdf) · [Prompt de réalisation](../local/dossiers/audit-cahier-20261209/prompt-realisation-original.txt)

## Identifier le paquet essayé

Le bouton [Ouvrir Mall8 - Windows.cmd](<../archives/lanceurs/Ouvrir Mall8 - Windows.cmd>) privilégie le paquet V9, puis V7, V3, V2, la première build Development et enfin la carte ouverte via Unreal Editor. La V8 est écartée. Le repli rend le lancement possible quand une archive manque. Relever le chemin et la révision réellement ouverts avant d’attribuer un résultat à la V9. Le retour 0 du CMD arrive dès la demande de lancement. La confirmation d’un démarrage ou d’une fermeture propre exige le journal du processus de jeu. Le [suivi de production](../docs/PRODUCTION.md) distingue ce lanceur du parcours navigateur.

Le paquet de référence est sous `local/mall8/Windows/Lot1-Development-v9`. Identifier le lanceur du paquet à sa racine, son exécutable Win64 interne et ses cinq conteneurs. Plusieurs révisions peuvent partager le même binaire interne. Le journal doit contenir l’URL exacte `/Game/Mall8/Production/Lot1` (options éventuelles après un `?`) et la classe `Mall8Lot1Mode` associée au même chargement. Le contrôle ci-dessous relit les 73 entrées du dossier et laisse les portes non démontrées en attente. [Dossier de qualification](../local/mall8/Logs/Production-Lot1-v9/Controle/qualification-paquet.json)

~~~powershell
$mallArchive = 'local/mall8/Windows/Lot1-Development-v9'
$mallGame = Join-Path $mallArchive 'Mall8Escalator/Binaries/Win64/Mall8Escalator.exe'
$mallPaks = Join-Path $mallArchive 'Mall8Escalator/Content/Paks'
Get-FileHash -LiteralPath 'archives/lanceurs/Ouvrir Mall8 - Windows.cmd',
    (Join-Path $mallArchive 'Mall8Escalator.exe'), $mallGame -Algorithm SHA256
Get-ChildItem -LiteralPath $mallPaks -File | Sort-Object Name |
    Get-FileHash -Algorithm SHA256
python -X utf8 -B 'local/referentiel/controle.py' check 'local/mall8' 'local/mall8/Logs/Production-Lot1-v9/Controle/qualification-paquet.json'
~~~

## Rejouer le départ, la marche et le retour

Le [script de recette corrigé](VerifierEntreesTravee.ps1) reprend l’injection d’entrées du script V9 et valide le chargement exact de la carte. Copier cette version dans un nouveau dossier de prise. Chaque essai écrit à côté de cette copie et isole les écritures Unreal avec `-UserDir`. Réserver les ressources nécessaires de la machine, vérifier l’absence de processus concurrent d’Unreal et fermer le jeu avant de lancer un nouvel essai. Donner au dossier un chemin local court pendant la recette pour les commandes de capture. [Script d’origine utilisé le 4 décembre](../local/mall8/Logs/Production-Lot1-v9/Recette/VerifierEntreesTravée.ps1)

~~~powershell
$mallRun = Join-Path $env:TEMP ('Mall8-V9-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $mallRun -ErrorAction Stop | Out-Null
Copy-Item -LiteralPath 'recette/VerifierEntreesTravee.ps1' -Destination $mallRun -ErrorAction Stop
pwsh -NoProfile -File (Join-Path $mallRun 'VerifierEntreesTravee.ps1') -Revision v9
$mallResult = $LASTEXITCODE
"Fin de la recette instrumentée : $mallResult. Pièces : $mallRun"
~~~

Pour contrôler un journal existant, passer `-ReplayLog` suivi du chemin de son fichier `Windows.log`. Le script affiche le verdict sur la carte, le mode et les mesures de mouvement établies par ce journal. Le rejeu du journal V9 et les cas limites de changement de carte ont été vérifiés le 9 décembre. [Contre-essais du script corrigé](../local/dossiers/audit-cahier-20261209/windows-correctif.md)

| Critère | Vérification |
| --- | --- |
| Démarrage | Relever code de sortie du binaire, carte exacte, mode et absence de dépassement du délai. |
| Marche et retour | Déplacement avant de 730 à 910 cm sur la dalle haute, sans descendre. Recul projeté d’au moins 720 cm et arrivée à 105 cm ou moins du départ. |
| Pivot | Au moins 174° avec au plus 10 cm de dérive horizontale. |
| Lisibilité | Au premier regard puis à l’arrêt, lire le 8 entier, le plan et ses repères 8 à 0, ainsi que SORTIE. Au palier, lire le 7 du témoin avant la première marche. Sur le trajet, regarder la vitrine, la balustrade et les surfaces réfléchissantes. |
| Constance visuelle | À hauteur d’œil de 1,65 m, comparer départ, vitrine et palier puis le pivot et le retour avec des poses comparables. Contrôler que les silhouettes restent visibles, que le vitrage et la rambarde ne clignotent pas et qu’un reflet ne ressemble pas à un indice. |

Le script contrôle des fichiers non vides et des poses. Ouvrir les images pour juger la lisibilité et comparer le plan et les chiffres. La référence de descente impossible montre un second 8 parce qu’elle illustre A01. Le 7 de la V9 est attendu sur la scène normale. Le [reçu du parcours](../local/mall8/Logs/Production-Lot1-v9/Recette/v9-entrees-20261204-205620476/resultat.json) mesure un aller de 7,99 m, un pivot de 179,53° sur place et un retour à 19,92 cm du départ, en D3D11 à 1 280 × 720, à pas fixe de 1/30 s et audio coupé. [Départ natif](../local/mall8/Logs/Production-Lot1-v9/Recette/v9-entrees-20261204-205620476/00-premiere-seconde.png) · [Palier natif](../local/mall8/Logs/Production-Lot1-v9/Recette/v9-entrees-20261204-205620476/02-palier.png) · [Comparaison du grand 8 en V7, V8 et V9](../local/mall8/Logs/Production-Lot1-v9/Controle/cadrage.json)

La prise continue de 45 s utilise la caméra scriptée. Elle apporte les vues départ, vitrine, palier et atrium ainsi que le mouvement entre elles. Le film V9 est muet, en 960 × 540 à 30 i/s. La cadence est celle du film encodé. Les reflets plus diffus, le bassin hors du cadre initial et les façades opposées répétitives restent visibles à la comparaison avec le cahier. [Prise de 45 s](<../local/mall8/Logs/Production-Lot1-v9/Capture-D3D11-20261204-210717498/Travée Mall8 - 45 s.mp4>) · [Cible de départ](../visuels/production/depart.jpeg)

~~~powershell
$mallFilm = 'local/mall8/Logs/Production-Lot1-v9/Capture-D3D11-20261204-210717498/Travée Mall8 - 45 s.mp4'
ffprobe -v error -count_frames -show_entries stream=codec_type,width,height,avg_frame_rate,duration,nb_read_frames -of json $mallFilm
ffmpeg -hide_banner -v error -xerror -i $mallFilm -map 0:v:0 -f null NUL
~~~

## Écoute et essai local en temps réel

Pour l’essai sur le poste, ouvrir en fenêtre avec un profil d’essai, audio actif et sans pas fixe. Le bloc ci-dessous appelle le binaire Win64 de la V9. Le test du bouton de lancement reste un cas distinct. Pour mesurer la V9 locale, consigner le pilote et le GPU réellement choisis dans le journal. Fermer le jeu et attendre son processus à la fin de chaque essai.

~~~powershell
$mallArchive = 'local/mall8/Windows/Lot1-Development-v9'
$mallGame = Join-Path $mallArchive 'Mall8Escalator/Binaries/Win64/Mall8Escalator.exe'
$mallRun = Join-Path $env:TEMP ('Mall8-V9-temps-reel-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $mallRun -ErrorAction Stop | Out-Null
$mallLog = Join-Path $mallRun 'Windows.log'
$mallUser = Join-Path $mallRun 'User'
$mallArguments = @('/Game/Mall8/Production/Lot1', '-d3d11', '-Windowed',
    '-ResX=1280', '-ResY=720', '-NoVSync', ('-abslog="{0}"' -f $mallLog),
    ('-UserDir="{0}"' -f $mallUser))
$mallProcess = Start-Process -FilePath $mallGame -WorkingDirectory (Split-Path -Parent $mallGame) -ArgumentList $mallArguments -PassThru -Wait
"Sortie du jeu : $($mallProcess.ExitCode). Journal : $mallLog"
~~~

1. Au casque, rester immobile 60 s au même point. Relever toute couture de boucle, ainsi que ce qui distingue le souffle de plafond du moteur proche du palier.
2. Partir du 8, s’approcher du palier sans franchir la première marche, faire un demi-tour et revenir. Vérifier que le moteur devient audible avant la vue selon le trajet, que sa direction se déplace correctement dans le casque et que l’atténuation évolue avec la distance. Noter la pose et l’instant en cas d’écart. Rejouer sur petites enceintes et en mono pour la cohérence. L’inversion gauche/droite s’évalue au casque stéréo.
3. Inscrire séparément les contrôles réservés à une scène qui les contient. Les pas dalle/peigne et la réverbération du sas restent à éprouver, ainsi que la perception des indices en mode muet lors des lots qui les matérialisent. La source de la travée installe les deux boucles spatialisées et fournit les sons de pas séparément. [Fabrication audio](../local/mall8/Escalator/SourceArt/Audio/Production/README.md)
4. Pour une mesure locale, garder le départ à froid et les passages après chauffe dans des traces distinctes. En mode développement, démarrer et arrêter une capture du profileur CSV avec `CsvProfile Start` et `CsvProfile Stop` si la console est disponible. Récupérer le CSV sous le profil d’essai (`Saved/Profiling/CSV`) et vérifier les heures et la durée. Noter la méthode, les réglages, les poses, la cadence et les défauts. Mesurer en temps réel, avec déplacement effectif et sans rendu hors écran pour le passage en jeu.

Le [démarrage V9 avec audio actif](../local/mall8/Logs/Production-Lot1-v9/Controle/demarrage-paquet.txt) établit l’initialisation audio. Les amplitudes et les durées des sources du [diagnostic V7](../local/mall8/Logs/Production-Lot1-v7/Recette/v7-temps-reel-20261204-202916883/mesures.json) décrivent l’activité du moteur audio sous un autre paquet. Elles laissent l’écoute et la stéréo à vérifier. Son CSV V7, sous D3D11 local à 1 280 × 720 hors écran, donne 8,68 i/s, médiane 114,64 ms, p95 122,03 ms, p99 127,73 ms, maximum 220,46 ms et 648 trames au-dessus de 50 ms sur 649. Ce diagnostic V7 utilise une fenêtre de 74,791 s et des poses en partie téléportées. La mesure temps réel de la V9 reste à exécuter.

## Campagne sur la configuration cible

Le cahier p. 13 prescrit Windows 11, Ryzen 5 5600, RTX 3060 12 Go, 16 Go de RAM et SSD. Fixer la sortie à 1 920 × 1 080, le rendu interne à 1 440 × 810 (75 %), TSR et préréglage Haut. Désactiver la résolution dynamique, la VSync et la génération d’images. Vérifier dans le jeu ou la trace que le profil est réellement appliqué. Si la build ne donne pas accès à ces réglages, consigner le profil constaté et laisser l’essai cible ouvert. Le prompt demande de profiler Lumen comme point de départ. Le paquet V9 du test local démarre avec un profil D3D11 à reflets écran.

1. Identifier le paquet par son empreinte, le moteur, le pilote, le CPU, le GPU et les réglages effectifs. Enregistrer une trace à froid à part et expliquer les pointes récurrentes.
2. Après chauffe, effectuer trois parcours comparables de 90 s, en temps réel, avec le même trajet et les mêmes actions. Garder un CSV ou une trace Unreal Insights par parcours avec les trames brutes et les événements. Distinguer une trace incomplète d’un essai complet.
3. Consigner chaque essai avec médiane, p95, p99, maximum et nombre de trames au-dessus de 50 ms. Les seuils demandés sont médiane **et** p95 ≤ 16,7 ms, p99 ≤ 25 ms, aucune trame > 50 ms. Évaluer séparément toute silhouette indispensable disparue, un numéro illisible avant engagement, une rambarde qui clignote, la traversée d’un objet et les transitions visibles en se retournant.
4. À la démo, vérifier l’installation sur un second PC et le trajet du menu à la rue. Pour la comparaison artistique, présenter à huit évaluateurs trois clips homologues de 30 à 45 s par jeu en ordre alterné et trois arrêts natifs Mall8. Cible par axe (crédibilité, stabilité, lisibilité, cohérence acoustique) : médiane ≥ 4/5 et au plus 0,5 point sous la meilleure médiane des deux références. Relever les défauts horodatés. Les tests de compréhension des huit joueurs et les six paires normal/anormal appartiennent aussi à la recette de la démo.

## Résultat de la contre-épreuve du 9 décembre

Identité du paquet, sélection du CMD sur témoins, journaux de démarrage et de mouvement, cinq images natives, quatre vues de la prise, recalcul du CSV V7 et décodage complet du film vérifiés. Sept cas de sélection du lanceur sur copies ont couvert V9/V7/V3/V2/base/éditeur/absence, y compris le saut de la V8. [Rapport et contre-exemples](../local/dossiers/audit-cahier-20261209/windows.md)

Après la qualification Unreal, le script corrigé a relancé le vrai paquet V9 en D3D11 dans un profil d’essai, à pas fixe et audio désactivé. L’exécution a reproduit la marche de 7,99 m, le pivot de 179,53° et le retour à 19,92 cm du départ. Le 8, le plan et le 7 restent lisibles sur les nouvelles captures. La prochaine recette porte sur l’écoute et le temps réel. La configuration cible et l’acceptation restent ouvertes dans le contrôle V9. [Résultat de l’exécution directe](../local/dossiers/audit-cahier-20261209/windows-execution-v9-resultat.md)
