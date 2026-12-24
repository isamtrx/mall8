# Data Model

Source : `local\mall8\Escalator\Source\Mall8Escalator\mall8` et `Mall8DemoOptions.h`.

## RunState

| Champ | Contrainte |
| --- | --- |
| `seed` | entier 64 bits |
| `phase` | `Tutorial`, `Evaluated`, `GroundFloor`, `Completed` |
| `visit`, `last`, `draw` | écrits ensemble |

## Visit

| Champ | Contrainte |
| --- | --- |
| `id` | croissant |
| `level` | 0 à 8 |
| `drawn` | vide pour normal ; au plus 64 octets |
| `presentationFallback`, `forced` | booléens |

## Commitment

| Champ | Contrainte |
| --- | --- |
| `visitId` | 0 tant que rien n'est engagé |
| `route` | `None`, `Descent`, `Return` |
| `correct`, `destination` | destination de 0 à 8 |

## DrawState

| Champ | Contrainte |
| --- | --- |
| `rng`, `lastAnomalous` | état du tirage |
| `runLength` | 0 à 3 |
| `bag`, `bagPos` | au plus 1 024 identifiants |

## FMall8DemoOptions

| Champ | Contrainte |
| --- | --- |
| `Fov` | 65 à 105, défaut 85 |
| `Sensitivity` | 0,06 à 0,40, défaut 0,16 |
| `Volume` | 0 à 1 |
| `Motion`, `Blur`, `Subtitles` | booléens |
| `MoveKeys` | quatre touches |

## Fiche d'anomalie

Champs de `SourceArt\Production\Anomalies\A0n.json`, contrôlés par `validate_catalogue.py`.
