# Implementation Plan: MALL8, le huitième étage

**Branch**: `001-demo-huitieme-etage` | **Date**: 2026-12-20 | **Spec**: [spec.md](./spec.md)

## Summary

La démo existe (`Demo-R3`). Le plan ne reconstruit rien : il fixe l'architecture en place, termine la refactorisation R4 et ordonne les preuves manquantes. Structure détaillée : [docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md).

## Technical Context

**Language/Version**: C++17 (cœur), Unreal Engine 5.9.0, Python (génération de scène et contrôles), PowerShell 7

**Primary Dependencies**: modules Unreal Core, CoreUObject, Engine, InputCore ; aucune dépendance Unreal dans le cœur

**Storage**: deux fichiers binaires alternés, schéma V2 ([contrats](./contracts/interfaces.md))

**Testing**: `coeur\build.ps1`, test `Mall8.Core.Run`, `recette\Windows`, essais humains

**Target Platform**: Windows 11 x64 ; cible de performance RTX 3060 ; poste local sur Radeon intégrée

**Project Type**: jeu de bureau en vue subjective

**Performance Goals**: SC-005. Non mesuré sur la cible ; les essais locaux hors écran sont très en dessous.

**Constraints**: 0,9 Gio physique et 4 Gio engageables pour fabriquer ; un seul outil lourd ; aucune base sous Git

**Scale/Scope**: un étage maître, six anomalies, huit niveaux logiques

## Constitution Check

| Principe | État | Constat |
| --- | --- | --- |
| I. Une seule source | Respecté | La spécification cite `SCOPE.md` pour l'état et renvoie à `ARCHITECTURE.md` |
| II. Découverte et accord | Respecté pour l'existant | G2 du 10 décembre. Toute correction qui change parcours ou composants repasse par L |
| III. Invariants | Respecté | FR-014, FR-015 |
| IV. Source unique du cœur | Respecté | Sous `Source\Mall8Escalator\mall8` du projet Unreal |
| V. Preuves honnêtes | Respecté | Une tâche n'est cochée qu'avec sa preuve |
| VI. Préservation | Respecté | Paquets R1 à R3 conservés |

## Project Structure

### Documentation (this feature)

```text
specs/001-demo-huitieme-etage/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/interfaces.md
├── checklists/requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
local\mall8\Escalator\
├── Source\Mall8Escalator\        # modes, scène, sauvegarde, HUD, recette
│   └── mall8\                    # cœur commun
├── SourceArt\                    # fiches d'anomalies, audio, matières
├── Tools\                        # génération de carte et fabrication
└── Content\Mall8\Demo\           # carte

.\
├── coeur\                        # tests autonomes
├── recette\Windows\              # parcours sur paquet
└── outils\                       # raccord Spec Kit et ASEF
```

**Structure Decision**: arborescence existante, inchangée.

## Complexity Tracking

Aucun écart à justifier.
