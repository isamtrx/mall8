---
name: speckit-asef-gate
description: Porte ASEF avant toute réalisation
compatibility: Requires spec-kit project structure with .specify/ directory
metadata:
  author: mall8
  source: asef:commands/speckit.asef.gate.md
  version: 1.0.0
user-invocable: true
disable-model-invocation: false
---

# Porte avant réalisation

1. Lire `AGENTS.md` et `SUIVI.md`, puis exécuter
   `python -B local/referentiel/reprise.py "."`.
2. Pour chaque tâche visée, exécuter depuis la racine :

```powershell
python -B outils/verifier_speckit_asef.py --porte-implement --tache T000
```

3. Code différent de 0 : **arrêter la réalisation**, citer les écarts et ce qui les lèverait. Aucune
   réponse de l'utilisateur à une liste de contrôle Spec Kit ne remplace un accord G2 absent.
4. Code 0 : limiter les changements aux chemins de la tâche, copier les fichiers avant de les
   modifier et noter le lot actif dans `SUIVI.md`.