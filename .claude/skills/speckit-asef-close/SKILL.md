---
name: speckit-asef-close
description: Reporter les preuves dans ASEF après réalisation
compatibility: Requires spec-kit project structure with .specify/ directory
metadata:
  author: mall8
  source: asef:commands/speckit.asef.close.md
  version: 1.0.0
user-invocable: true
disable-model-invocation: false
---

# Clôture vers ASEF

1. Ne cocher dans `tasks.md` que les tâches exécutées et prouvées, avec `Preuve : [nom](chemin)`
   et la version essayée.
2. Ajouter la preuve et ses limites dans `VALIDATION.md`, l'état de l'exigence dans `SCOPE.md`, la
   version dans `CHANGELOG.md` s'il y en a une nouvelle, la prochaine action dans `SUIVI.md`.
3. Préparer le dossier de contrôle selon `local/referentiel/CONTROLE.md`. Laisser G2 et G7 en
   attente sans accord explicite de L.
4. Exécuter `python -B outils/verifier_speckit_asef.py` et rapporter le résultat.