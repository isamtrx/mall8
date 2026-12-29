# Mall8 · architecture

Relevée le 20 décembre 2026 par lecture des sources sous `local\mall8\Escalator`. En cas d'écart, les sources font foi.

## Vue d'ensemble

```text
Mall8DemoMode  (entrées, écrans, fondus, seuils)
   │ position de la capsule → DecisionGate (Descente, Retour, Raccords, Rue)
   │
VisitSequencer ──► IFloorStage  = Mall8DemoStage (acteurs, sons, sous-titres)
   │
RunDirector  (niveau, phase, tirage, verdict)
   │
RunStore ──► ISlotStorage = Mall8SlotStorage (run.a, run.b)
   ▲
Mall8RunSubsystem : possède la partie pour toute l'instance de jeu
```

## Modules

| Élément | Rôle |
| --- | --- |
| `mall8/director` | Niveau, repérage, un verdict par visite, journal CSV, forçage en développement (`MALL8_DEV`, hors Shipping) |
| `mall8/draw` | Graine rejouable, parts égales, trois identiques au plus, sac des anomalies |
| `mall8/save` | Encodage V2, lecture V1, deux emplacements |
| `mall8/gate` | Seuils orientés armés par éloignement ; joints déclencheurs, une fois par visite |
| `mall8/floor` | Libellés des paliers, courbes A04 et A06, contrat `IFloorStage`, ordre d'application et de restauration |
| `Mall8DemoMode`, `Mall8DemoPersistence` | Parcours, écrans, ouverture et réparation des sauvegardes |
| `Mall8DemoStage` | Présentation et restauration des anomalies sur la carte |
| `Mall8DemoOptions` | Réglages du joueur |
| `Mall8DemoHUD` | Panneaux et messages |
| `Mall8DemoQA` | Commandes de recette, actives avec `-Mall8DemoQA` |
| `Mall8EscalatorBelt` | Entraînement du joueur sur la volée |
| `Mall8DemoCatalog.inl` | Catalogue généré depuis les fiches ; ne pas l'éditer à la main |
| `Mall8GameMode`, `Mall8Lot1Mode` | Modes historiques : navigateur et travée V9 |

## Cycle d'une visite

1. `Present()` : état normal, anomalie éventuelle, armement des événements, hors champ.
2. La scène confirme ce qui est réellement affiché. Le verdict se juge là-dessus.
3. Franchissement d'un seuil : `Commit()` enregistre verdict, destination et visite suivante dans un même enregistrement.
4. Le joueur poursuit par le raccord ; la visite suivante est présentée après le virage.
5. Retour au témoin : arrêt des événements, restauration, destruction des temporaires. Une restauration refusée bloque présentation et verdict.

Une anomalie impossible à installer donne une visite normale journalisée (`presentationFallback`).

## Données persistantes

| Donnée | Emplacement | Format |
| --- | --- | --- |
| Partie | `Saved/SaveGames/Mall8/run.a`, `run.b` du paquet | En-tête : magie `M8SV`, schéma (4 o), séquence (8 o), longueur (4 o) ; état ; CRC32 |
| Réglages | `GameUserSettings.ini`, section `Mall8.Demo.Options` | FOV 65 à 105 (78 depuis R9, 85 avant), sensibilité 0,06 à 0,40 (0,16), volume, balancement, flou, sous-titres, touches |

La séquence la plus élevée parmi les enregistrements valides est reprise. L'écriture vise l'autre emplacement puis relit les octets. Un schéma plus récent bloque lecture et écriture. Les réglages sont indépendants de la partie.

## Fabrication et vérification

| Étape | Outil |
| --- | --- |
| Contrat des fiches | `SourceArt/Production/Anomalies/validate_catalogue.py --require-bindings` |
| Cœur seul | `coeur\build.ps1` |
| Module dans Unreal | `coeur\unreal\brancher.ps1`, test `Mall8.Core.Run` |
| Paquet | `Tools/BuildMall8Demo.ps1`, étapes `Check`, `Stage`, `Editor`, `Scene`, `Game`, `Package`, `All`, `CopyCandidate` |
| Paquet joué | [`recette/Windows`](../recette/Windows/README.md) |

La fabrication travaille sur une copie isolée du projet, verrouille le bac, refuse un autre outil lourd actif et s'arrête si les sources bougent. Environnement : Unreal 5.9.0, MSVC 14.44.35230, SDK Windows 10.0.26100.0, x64.

## Outils de scène

Sous `local\mall8\Escalator\Tools` : `CreateMall8Demo.py` (carte de la démo) et `Mall8DemoValidation.py` (contrôle des acteurs) ; `CreateMall8Lot1.py`, `BuildMall8Lot1.ps1`, `CaptureMall8Lot1.ps1` (travée) ; les autres `Mall8*.py` et `Build*.py` produisent la galerie, l'atrium, la sortie, les matériaux et les maillages.
