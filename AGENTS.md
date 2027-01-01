# Mall8 · règles locales (Codex et Claude)

Rédigé le 20 décembre 2026. Complète les règles communes sans les remplacer. Présentation : [README.md](README.md). État et reprise : [SUIVI.md](SUIVI.md).

## Bases actives

| Base | Contenu |
|---|---|
| Ce dépôt | Découverte, documentation, lanceurs, fiches et maquettes, recette, tests du cœur |
| `local\mall8\Escalator` | Projet Unreal 5.9 éditable. Source unique du cœur C++ : `Source\Mall8Escalator\mall8` |
| `jeu\Demo-R12` | Démo active sur le poste de L depuis le 1er janvier 2027, pas encore acceptée, ouverte par `Ouvrir Mall8.cmd` si elle est présente, avec la partie de L. Hors Git, non publiée |
| `local\mall8\Windows\Demo-R12` | Paquet d'origine de R12, conservé |
| `jeu\Demo-R11` | Version précédente, sans avis de L, avec sa partie. Hors Git, non publiée |
| `local\mall8\Windows\Demo-R11` | Paquet d'origine de R11, conservé |
| `jeu\Demo-R10` | Version précédente, acceptée par L le 30 décembre, avec sa partie. Hors Git, non publiée |
| `local\mall8\Windows\Demo-R10` | Paquet d'origine de R10, conservé |
| `jeu\Demo-R9` | Version rejetée par L le 29 décembre, avec sa partie. Hors Git, non publiée |
| `local\mall8\Windows\Demo-R9` | Paquet d'origine de R9, conservé |
| `jeu\Demo-R7` | Version précédente, acceptée par L, avec sa partie d'origine. Hors Git. Chez un joueur, le bouton l'installe depuis `installation\` et l'ouvre |
| `local\mall8\Windows\Demo-R7` | Paquet d'origine de R7, conservé |
| `local\mall8\Windows\Demo-R6` | Version précédente, acceptée par L |
| `local\mall8\Windows\Demo-R5` | Version antérieure, acceptée par L |
| `local\mall8\Windows\Demo-R4` | Version antérieure, avec la partie de L d'origine |
| `local\mall8\Windows\Demo-R3` | Référence, lanceur rangé dans `archives\lanceurs\Ouvrir Mall8 - Reference R3.cmd` |

Ce dépôt est public (`isamtrx/mall8`, branche `main`) ; `unreal/` y est une copie de `local\mall8\Escalator`, à ne pas modifier. `local\` contient des raccourcis vers les dossiers du poste, hors Git : ne jamais écrire un chemin de disque, une donnée personnelle ou un détail du poste dans un fichier suivi (demande de L, 24 décembre). `outils\neutraliser.py` convertit et contrôle ; `Pousser.ps1` l'appelle. L demande un push à chaque lot terminé : `pwsh -NoProfile -File outils\Pousser.ps1 -Message "…"`. Rien sous `local\` n'est sous Git. Copier les fichiers concernés avant de les modifier.

## Avant d'écrire ou de fabriquer

- Plusieurs agents travaillent sur ce projet. Vérifier les processus actifs (`UnrealEditor`, `cl`, `dotnet`, `UnrealPak`, `Mall8Escalator`, `codex`) et la date des derniers fichiers modifiés. Un auteur par chemin.
- Ne pas fermer un jeu ou une fabrication lancés par quelqu'un d'autre.
- Avant de fabriquer : `pwsh -NoProfile -File outils\Controler-Moteur.ps1` (lecture seule, environ 8 minutes) vérifie que les plug-ins du moteur portent son BuildId. Un écart fait échouer le cook (cas de `Fab`, 10 décembre).
- Mémoire engageable requise : 4 Gio pour fabriquer la démo (et 0,9 Gio physique), 6 Go pour `brancher.ps1`.

## Spec Kit et ASEF

ASEF autorise et prouve ; Spec Kit détaille et découpe. Skills Codex dans `.agents/skills` (`$speckit-…`), Claude dans `.claude/skills` (`/speckit-…`), Codex par défaut ; [constitution](.specify/memory/constitution.md), fonctionnalité active dans `.specify/feature.json` : [001-demo-huitieme-etage](specs/001-demo-huitieme-etage/spec.md).

| Information | Source |
|---|---|
| Exigences du cahier rédigées (FR, SC) | `specs/<lot>/spec.md`, chacune citant un identifiant de `SCOPE.md` |
| État de chaque exigence | `SCOPE.md` |
| Découpage et avancement fin | `specs/<lot>/tasks.md`, tâche cochée seulement avec `Preuve : [..](..)` |
| Lot actif, responsable, forks, prochaine action | `SUIVI.md` |
| Preuves, limites, livraison | `VALIDATION.md` |
| Accords G2 et G7 | `docs/DECISIONS.md` |

Raccord : extension locale [asef](outils/speckit-asef/extension.yml) (contrôle après les tâches, porte avant réalisation, report des preuves après). Vérification manuelle, valable aussi pour Claude : `python -B outils/verifier_speckit_asef.py` (`--porte-implement --tache T000` avant de réaliser). Après un changement du raccord : `specify extension add outils/speckit-asef --dev --force`, puis `specify integration use claude` et `specify integration use codex` pour reporter le changement chez Claude.

## Invariants

- Tirage décidé par L le 3 décembre : sans paquet, série de trois au plus, sac des six anomalies sans répétition. Il remplace la règle 4/4 du cahier et du prompt.
- Format de sauvegarde V2, lecture V1 conservée.
- Parcours et composants de la démo acceptés au titre de G2 le 10 décembre. En sortir renvoie à L.
- Conserver les paquets historiques, les profils de joueurs, les preuves et les licences. Ne jamais choisir un paquet de secours sans le dire.
- Aucune publication et aucune dépense sans accord de L. L'accord du 23 décembre couvre le dépôt GitHub, sans paquets, sons, modèles ni voix ; celui du 24 ajoute le seul paquet `Demo-R7`, dans `installation\` et en version GitHub `demo-r7`.

## Commandes

| Usage | Commande |
|---|---|
| Jouer | `Ouvrir Mall8.cmd` (`--check` donne la cible sans lancer) |
| Tester le cœur et les six fiches | `pwsh -NoProfile -File coeur\build.ps1` (écrit dans `coeur\build`) |
| Rejouer les parcours sur un paquet | `recette\Windows\Verifier-Demo.ps1`, voir [son guide](recette/Windows/README.md) |
| Vérifier le module dans Unreal | `coeur\unreal\brancher.ps1` (`-CheckOnly` en lecture seule) |

La recette emploie un profil isolé, jamais celui d'un joueur. Cahier de production : `local\cahier\MALL8_Cahier_de_production.pdf`.
