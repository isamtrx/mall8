# Mall8

Jeu d'observation en vue subjective. Du +8 à la rue, le joueur parcourt la même galerie, descend si rien ne change et fait demi-tour par le service s'il voit une anomalie. Une erreur ramène au +8.

## Installer et jouer

1. Sur la page du dépôt : `Code` > `Download ZIP` (tout le dépôt, aucun dossier à choisir).
2. Clic droit sur le ZIP > `Extraire tout`.
3. Double-clic sur [Ouvrir Mall8.cmd](<Ouvrir Mall8.cmd>), le seul bouton à la racine.

Tout est dans le dépôt : le jeu est découpé en cinq morceaux dans [installation/](installation), car GitHub limite la taille des fichiers. La première fois, le bouton les assemble, vérifie leur empreinte et installe la démo R7 dans `jeu\`, sans connexion. Ensuite, il lance directement le jeu. Il faut Windows 10 (1803) ou plus récent, 1,2 Go libres en plus du dossier extrait et DirectX 11. Unreal n'est pas nécessaire.

Dans les documents, `local/…` désigne des dossiers de fabrication et de preuves propres au poste de développement, absents du dépôt. Jouer n'en demande aucun.

**Voir l'état :** [archives/lanceurs/Controler Mall8.cmd](<archives/lanceurs/Controler Mall8.cmd>), à lancer au besoin. Il contrôle Spec Kit et ASEF, affiche la version que le jeu ouvrira, sans rien lancer ni modifier.

## Commandes

| Touche | Effet |
| --- | --- |
| ZQSD ou WASD, souris | Se déplacer, regarder |
| Entrée | Commencer ou reprendre |
| N | Nouvelle partie (confirmée s'il en existe une) |
| E | Terminer le repérage, devant la plaque |
| Échap | Menu |
| F1 | Aide |
| F2 | Réglages : ← → champ de vision, Page préc./suiv. sensibilité, F7/F8 volume, B balancement, M flou, T sous-titres, 1 à 4 remapper, F5 touches par défaut |
| R, A | Sur un écran de sauvegarde en défaut : réessayer, archiver le fichier endommagé |

**Sauvegarde :** deux emplacements alternés `run.a` et `run.b`, sous `Saved\SaveGames\Mall8` du paquet. La partie reprend à la visite en cours.

**État :** ce dépôt installe et ouvre `Demo-R7`, acceptée par L le 23 décembre et publiée le 24. Sur le poste de L, le bouton ouvre `Demo-R12` depuis le 1er janvier 2027 (usure, ombres posées, meilleure fluidité) ; elle attend l'avis de L et n'est pas publiée. `Demo-R11` est conservée. `Demo-R10`, acceptée par L le 30 décembre, est conservée ; le code de `unreal/` sert aux deux. `Demo-R9`, rejetée par L, est conservée. `Demo-R6` est la version antérieure à R7 ; le code et les documents sont dans un dépôt public. `Demo-R3` reste la référence (`archives\lanceurs\Ouvrir Mall8 - Reference R3.cmd`). Mall8 reste un POC, par décision de L du 23 décembre.

## Où chercher

| Sujet | Source unique |
|---|---|
| Reprendre le travail, lot actif, prochaine action | [SUIVI.md](SUIVI.md) |
| Périmètre et état de chaque exigence | [SCOPE.md](SCOPE.md) |
| Spécification, plan et tâches tirés du cahier | [specs/001-demo-huitieme-etage](specs/001-demo-huitieme-etage/spec.md), [tâches](specs/001-demo-huitieme-etage/tasks.md) |
| Recette, livraison, fiche d'essai | [VALIDATION.md](VALIDATION.md), [recette/](recette/README.md) |
| Besoin, hypothèses, réfutations | [docs/DISCOVERY.md](docs/DISCOVERY.md), [cœur](coeur/DISCOVERY.md) |
| Décisions | [docs/DECISIONS.md](docs/DECISIONS.md) |
| Architecture et données | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [sources actives](docs/STATUS.md) |
| Versions | [CHANGELOG.md](CHANGELOG.md) |
| Critères détaillés du cahier | [Audit du 9 décembre](docs/AUDIT-CAHIER-20261209.md) |
| Journal de fabrication | [docs/PRODUCTION.md](docs/PRODUCTION.md) |
| Ressources et licences | [docs/ASSETS.md](docs/ASSETS.md) |
| Maquettes HTML | [maquettes/](maquettes/README.md) |
| Références abandonnées | [archives/](archives/README.md) |
| Règles de travail | [AGENTS.md](AGENTS.md), [constitution Spec Kit](.specify/memory/constitution.md) |
