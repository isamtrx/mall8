---
name: speckit-asef-trace
description: Vérifier la traçabilité SCOPE, spécification, tâches et preuves
compatibility: Requires spec-kit project structure with .specify/ directory
metadata:
  author: mall8
  source: asef:commands/speckit.asef.trace.md
  version: 1.0.0
user-invocable: true
disable-model-invocation: false
---

# Traçabilité ASEF

Depuis la racine du projet, exécuter :

```powershell
python -B outils/verifier_speckit_asef.py
```

Code 0 : continuer. Sinon, rapporter chaque écart tel quel et corriger la source en cause
(`SCOPE.md`, `spec.md`, `tasks.md` ou la preuve). Ne jamais cocher une tâche, inventer une preuve
ou retirer une exigence pour faire passer le contrôle.