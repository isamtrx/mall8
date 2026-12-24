# Contrats

Les en-têtes sous `local\mall8\Escalator\Source\Mall8Escalator\mall8` font foi.

## IFloorStage (`floor.h`)

| Opération | Contrat |
| --- | --- |
| `Resolve(id)` | Ressources et ancrages disponibles, sinon repli normal |
| `ApplyNormal(level)` | État témoin du niveau |
| `ApplyAnomaly(id, level)` | Vrai seulement si visible |
| `ArmEvents(visitId)`, `StopEvents()` | Animations, sons, temporisations |
| `RestoreProperties()` | Faux bloque présentation et verdict |
| `DestroyTemporaries()` | Retire les acteurs créés |

## ISlotStorage (`save.h`)

Deux emplacements ; lecture faux si absent ; écriture relue et comparée. Format : [ARCHITECTURE](../../../docs/ARCHITECTURE.md#données-persistantes).

## RunDirector (`director.h`)

Seul propriétaire du niveau, de la phase, du tirage et du verdict. `Commit(visitId, route)` refuse : sans partie, mauvaise phase, mauvaise visite, non présentée, issue invalide.
