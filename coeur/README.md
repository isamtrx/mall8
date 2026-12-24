# MALL8 · cœur de partie

Le module du jeu dans `local\mall8\Escalator\Source\Mall8Escalator\mall8` est la source unique des
cinq unités C++ communes et de leurs en-têtes. `Mall8RunSubsystem`, `Mall8SlotStorage`,
`Mall8CoreTests` et `Mall8DemoStage` restent canoniques à la racine du module. Le cœur autonome
conserve ici uniquement l'adaptateur `file_storage`; `build.ps1` compile les sources canoniques du
module E et les tests D contre les fiches de production.

```powershell
pwsh -NoProfile -File coeur\build.ps1
```

Résultat attendu : `CATALOGUE OK : 6 fiches`, `0 echec(s)`, puis l'analyse du tirage.
Les sorties sont dans `build\tests.txt` et `build\analyse.txt`.

## Contenu

| Module | Rôle |
|---|---|
| `director` | Niveau, repérage, verdict unique par visite, journal CSV, forçage en développement (`MALL8_DEV`) |
| `draw` | Graine rejouable, normal ou anomalie à parts égales, série de trois au plus, sac des anomalies |
| `save`, `file_storage` | Deux emplacements alternés, schéma versionné, CRC32 |
| `gate` | Seuils orientés armés par éloignement, joints déclencheurs |
| `floor` | Chiffres des paliers, courbes de A04 et A06, ordre d'application et de restauration |
| `SourceArt/Production/Anomalies` | Fiches A01 à A06 et ancrages attendus de l'étage maître, données d'entrée du build |

## Sauvegardes V1 et V2

Le cœur écrit le schéma V2 dans les deux emplacements alternés `run.a` et `run.b`. Il lit encore les sauvegardes V1 et leur attribue `force=0`, car V1 ne conserve pas cette information. La lecture seule ne réécrit aucun fichier. À la prochaine sauvegarde réussie, l’autre emplacement reçoit la V2 et l’emplacement V1 reste disponible jusqu’à sa réutilisation. Si les deux schémas coexistent, la reprise sélectionne l’enregistrement valide le plus récent.

Un ancien exécutable V1 détecte la V2 comme un schéma plus récent et refuse de charger ou de sauvegarder tant qu’un enregistrement V2 valide est présent. Garder une copie séparée de la paire V1 avant le premier démarrage avec la version V2. Pour revenir au code V1, ouvrir cette copie avec la version V1 et archiver les fichiers V2 séparément. La copie reprend l’état qu’elle contenait avant la migration.

## Branchement dans Unreal

Le 9 décembre, le module et l’hôte ont été compilés dans une copie du projet sous Unreal 5.9. Le test `Mall8.Core.Run` a réussi avec le stockage `IPlatformFile`. Il vérifie huit décisions, la reprise après chacune et l’absence de double verdict. La copie de qualification laisse le projet de fabrication distinct. [Résultat et commandes](../local/dossiers/audit-cahier-20261209/integration-resultat.md)

Le script de qualification du module vérifie les sources déjà présentes, compile le module et
lance le test moteur. Il ne copie plus le cœur ni les adaptateurs.

```powershell
pwsh -NoProfile -File coeur\unreal\brancher.ps1
```

Le contrôle en lecture seule avec `-CheckOnly` vérifie la disponibilité du projet et la présence des sources et règles de compilation. Pour compiler, le script requiert également 6 Go de mémoire engageable. Les règles Build.cs sont vérifiées sans réécriture. La recette utilise un profil isolé.

| Adaptateur du module E | Rôle |
|---|---|
| `Mall8SlotStorage` | Adaptateur canonique des deux emplacements `IPlatformFile`, sous `Saved/SaveGames/Mall8` |
| `Mall8RunSubsystem` | Adaptateur canonique qui possède la partie pour toute l'instance de jeu |
| `Mall8CoreTests` | Test moteur canonique de huit décisions et rechargements |
| `Mall8DemoStage` | Adaptateur canonique de présentation et de restauration des acteurs du niveau maître |

Le contrat de `IFloorStage` exige maintenant un résultat pour l'installation d'une anomalie et pour
la restauration. Si une anomalie échoue pendant sa présentation, le séquenceur arrête les événements,
restaure et nettoie l'état partiel, réapplique le normal, puis ne confirme que ce repli si la
restauration a réussi. Sinon la présentation reste bloquée et peut être retentée. A02 contrôle le
déplacement réel vers l'ancrage et inclut le collider dans le témoin de restauration.

Le test moteur utilise un catalogue d’essai de trois anomalies. Les six variantes, les seuils
physiques et les arrêts pendant une écriture dans le jeu restent à recetter.

### Contrat de la démo Windows

La démo intègre ce cycle dans Mall8DemoMode, Mall8DemoPersistence et Mall8DemoStage. Les points suivants décrivent le contrat à vérifier lors des évolutions.

1. `Open(catalogue, graine)` sur le sous-système. `Corrupt` ou `NewerSchema` → le dire au joueur
   avant tout `Restart`.
2. Le niveau implémente `IFloorStage` ; un `VisitSequencer` applique la visite hors champ.
3. À chaque mise à jour du mouvement, donner le centre de la capsule aux `DecisionGate`. Appeler
   `BeginVisit()` après `Present()`, `Teleported()` après tout transfert.
4. Seuil franchi → `Commit(visitId, issue, durée)`. Acteurs remplacés hors de vue → `Teardown()`
   puis `Present()`.
5. « Fin du repérage » → `EndTutorial`. Porte de la rue → `ReachStreet`.

Le [guide de recette](../recette/README.md) conserve le modèle JavaScript par paquets 4/4 comme référence historique et indique comment rejouer le contrat retenu dans le cœur.

## Écarts avec `Mall8GameMode` (lu le 3 décembre à 00:15, en cours de modification)

| Existant | Cahier et cœur |
|---|---|
| Les huit étages sont tirés au départ, 3 chances sur 6 d'être normal (`PickAnomalies`) | Une visite tirée à la fois, série de trois au plus, sac des anomalies sans répétition |
| Remonter une volée est toujours accepté et change d'étage | Exploration libre ; seuls DESCENTE et RETOUR décident |
| Le retour est filtré par un étage « supprimé » et le signe de la vitesse | Seuil orienté armé après éloignement, verrou par identifiant de visite |
| Aucune sauvegarde de partie dans ce fichier | Reprise à l'entrée de la visite avec la même anomalie |
| Huit étages distincts dans la carte | Un étage maître |

## Règle de tirage : sans paquet, série de trois au plus

Décision de L, le 3 décembre 2026. **Elle remplace** le « paquet équilibré de quatre visites
normales et quatre anormales, séries limitées à deux » du prompt et du cahier (page 8). Chaque
visite est tirée à parts égales ; après trois visites identiques, l'autre issue est imposée. Le
sac des six anomalies sans répétition est conservé.

Raison : un joueur qui ne regarde jamais le décor profitait de la règle d'origine. Sortie par
tentative depuis le +8 (`build\analyse.txt` et `tools\variantes_tirage.py`) :

| Règle | Sortie par tentative | Visites à réponse certaine |
|---|---|---|
| Pile ou face sans mémoire (référence) | 0,39 % | 0 % |
| Cahier : paquets 4/4, série de 2 au plus | 6,5 % | 39 % |
| Paquets 4/4, série de 3 | 2,8 % | 25 % |
| Paquets 8/8, série de 3 | 2,5 % | 19 % |
| **Retenue : sans paquet, série de 3** | **1,0 %** | **14 %** |
| Sans paquet, série de 4 | 0,6 % | 7 % |

La moitié des joueurs aveugles qui connaissent la règle atteint la sortie en 161 visites au plus,
contre 44 avec la règle d'origine et 356 au hasard.

Conséquence pour le test à huit joueurs : une partie ne garantit plus quatre visites normales et
quatre anormales. Préparer l'ordre contrebalancé et, en build de développement, appeler
`DevForce(niveau courant, ordre[i])` avant chaque `Present()`, tant que la phase est `Evaluated`.
Passer une chaîne vide pour une visite normale et un identifiant présent dans le catalogue pour une anomalie. Un identifiant inconnu ou de plus de 64 octets est refusé avant toute modification. Le journal conserve `force=1` après rechargement d’une visite forcée en V2, y compris si elle est normale ou présentée en repli normal. La visite suivante ouverte par le jeu porte `force=0`.

`DevForce` renvoie `true` quand la visite forcée a été sauvegardée. Si une écriture valide échoue, il renvoie `false` et la visite forcée reste en mémoire avec `SaveIsCurrent() == false`. Appeler `RetrySave()` après résolution du défaut d’écriture pour sauvegarder cette même visite.

## Ce que les tests ne prouvent pas

La restauration des vrais acteurs, lumières, sons et collisions, les seuils sur la géométrie
réelle et l’interruption réelle d’une écriture dans le moteur restent à tester. Les durées d’A04 et A06 sont des valeurs de départ à régler à l’image.
