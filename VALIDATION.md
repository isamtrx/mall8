# Mall8 · recette et livraison

État au 31 décembre 2026. Critères : [SCOPE.md](SCOPE.md).

## État de livraison

| Question | Réponse |
| --- | --- |
| Prêt à essayer | Oui, `Demo-R12` par `Ouvrir Mall8.cmd` sur le poste de L depuis le 1er janvier 2027, [recette R12](local/dossiers/r12-20261230/fabrication/recette-r12.md) passée ; `Demo-R11`, `Demo-R10`, `Demo-R9`, `Demo-R7`, `Demo-R6`, `Demo-R5`, `Demo-R4` et `Demo-R3` conservées |
| Accepté par L | R12 : pas encore. R11 : aucun avis donné. R10 : oui, le 30 décembre : « J'accepte R10 ». R9 : non, rejetée le 29 décembre. R7 : oui, le 23 décembre : « J'accepte R7 ». R6, le 23 décembre : « J'accepte R6 ». R5, le 22 décembre : « J'accepte R5 » ([DECISIONS](docs/DECISIONS.md)). Fiche d'essai non remplie ; limites de la recette toujours ouvertes |
| Publié | Jeu : R7, le 24 décembre, dans [installation/](installation) et en [version demo-r7](https://github.com/isamtrx/mall8/releases/tag/demo-r7), sur décision de L ([DECISIONS](docs/DECISIONS.md)). Droits de la voix et licence Unreal non établis. Code et documents : dépôt public [isamtrx/mall8](https://github.com/isamtrx/mall8) depuis le 23 décembre |
| Dossier de contrôle R7 | [qualification-r7-g7.json](local/dossiers/r7-20261223/qualification-r7-g7.json) : G3 et G7 enregistrés, [contre-revue](local/dossiers/r7-20261223/contre-revue-r7.md) conforme avec réserves |
| Dossier de contrôle R6 | [qualification-r6-poc.json](local/dossiers/livraison-20261222/qualification-r6-poc.json) : G7 enregistré |
| Dossier de contrôle R3 | [qualification-r3.json](local/dossiers/enveloppe-r3-20261210/qualification-r3.json) : G4 et G7 en attente |
| Dossier de contrôle R4 | [qualification-d.json](local/dossiers/refonte-20261214/qualification-d.json) : G2 à G7 en attente ; à refaire sur le candidat fabriqué |

## Rejouer les contrôles

| Objet | Commande ou guide |
| --- | --- |
| Lanceur, sans ouvrir le jeu | `Ouvrir Mall8.cmd --check` |
| Cœur et six fiches | `pwsh -NoProfile -File coeur\build.ps1` |
| Paquet de démo | [recette/Windows](recette/Windows/README.md) |
| Travée V9 et campagne sur la cible | [recette/README-WINDOWS.md](recette/README-WINDOWS.md) |

## Preuves par version

| Version | Contrôlé | Non couvert | Pièce |
| --- | --- | --- | --- |
| R1 | Démarrage, repérage, erreurs, ronde de huit, reprise, six anomalies | Écoute, cible, panel | [Recette](local/dossiers/demo-complete-20261210/recette-r1-corrigee.md) |
| R2 | Les deux raccords parcourus, lecture du 7, huit décisions, reprise en cours de passage | Continuité perçue, écoute | [Recette](local/dossiers/transitions-r2-20261210/recette-r2-final.md) |
| R3 | Enveloppe de la volée, paire 7/8, retour, ronde, reprise, bouton | Appréciation en jeu, cible | [Recette](local/dossiers/enveloppe-r3-20261210/recette-r3-final.md) |
| R4 | Manifeste (49 fichiers), six scénarios, marche, retour et paires du panneau ; vues identiques à R3 à l’œil | Reprise de votre propre `run.a` dans R4, voie d’échec de restauration en jeu, appréciation en jeu, écoute, cible | [Captures et reçus](local/dossiers/refonte-20261214/qa/R4) |
| R5 | Recette de R4 rejouée, plus réglages au clavier, paires A02 à A06, seuils de 20 à 120 i/s, 16 interruptions, 30 graines | Écoute, essai humain, cible. Corps du joueur visible dans la descente, corrigé en R6 | [recette R5](local/dossiers/livraison-20261222/recette-r5.md), [suite R5](local/dossiers/livraison-20261222/recette-r5-suite.md) |
| R6 | Recette de R5 rejouée, film continu jusqu'à la rue, visite muette sous-titrée, échec de restauration, 16 interruptions, 1 000 graines, contre-revue | Ombre du joueur à l'image, arrêt pendant une écriture, écoute, essai humain, cible | [recette R6](local/dossiers/livraison-20261222/recette-r6.md) |
| R7 | Recette de R6 rejouée, plus bruits de pas, moiré du sol, images avant et après, niveau sonore des pas et contre-revue | Volume et rythme des pas à l'oreille, ombre du joueur, essai humain, cible | [recette R7](local/dossiers/r7-20261223/recette-r7.md) |
| R9 | Recette de R7 rejouée et adaptée au nouveau départ, plus aller-retour obligatoire, obstacles en marche libre, fluidité comparée à R7 | Contre-revue, écoute, essai humain, cible | [recette R9](local/dossiers/r9-20261229/recette-r9.md) |
| R10 | Recette de R9 rejouée. Comparaison d'images des anomalies adaptée au lissage temporel, avec contre-épreuves. Fluidité comparée à R9 | Contre-revue, écoute, netteté en mouvement à l'œil, essai humain, cible | [recette R10](local/dossiers/r10-lumiere-20261229/fabrication/recette-r10.md) |
| R11 | Recette de R10 rejouée, sept parties relancées après dépassement de délai. Fluidité comparée à R10 | Contre-revue, écoute, essai humain, cible | [recette R11](local/dossiers/r11-20261230/fabrication/recette-r11.md) |
| R12 | Recette de R11 rejouée, sept étapes reprises. Fluidité comparée à R11 | Contre-revue, écoute, essai humain, cible | [recette R12](local/dossiers/r12-20261230/fabrication/recette-r12.md) |

### Contre-revue de R4 (21 décembre)

Faite par un sous-agent `asef-reviewer` en lecture seule, qui n’a pas participé à la fabrication. Elle ne vaut pas acceptation (G7). Les empreintes ont été recalculées ensuite par le pilote.

| Point | Résultat |
| --- | --- |
| Paquet et manifeste | Conforme : 49 fichiers, tailles et SHA-256 égaux à `candidat.json`, 0 écart (recalcul du 21 décembre) ; seul fichier en plus, `run.a` copié |
| Tirage, sac, sauvegarde V2 lisant V1 | Conforme : `draw` et `save` ont les mêmes empreintes qu’en R3 ; carte et conteneur cuit identiques à R3 |
| Confirmation réutilisable après restauration ratée | Corrigée dans le cœur et couverte par les tests (567 689 assertions) ; voie d’échec jamais exercée en jeu (E1) |
| Lanceur | Conforme : `Ouvrir Mall8.cmd`, `--check` code 0 |
| `run.a` copié | SHA-256 identique à R3 ; c’est un début de partie (74 octets), peu probant pour une reprise (E5) |
| Reprise d’une partie R3 par R4 (21 décembre) | Réussie : R3 écrit une sauvegarde en cours de passage (visite 3, +7, tirée A01, deux emplacements), R4 la rouvre sur une copie et reprend la même destination ([reçus](local/dossiers/refonte-20261214/qa/R4-reprise-partie-R3)). Profil isolé, profil du joueur non touché. Contrôle du banc `-NullRHI`, sans rendu ni son |

Réserves ouvertes : **E1** voie d’échec de `RestoreProperties` non exercée en jeu, test Unreal `Mall8.Core.Run` non rejoué ; **E2** le plug-in Fab était désactivé à la fabrication par `Reprendre-R4.ps1` ; le 21 décembre le BuildId de `Fab` et de `Bridge` a été remis à celui du moteur dans leur `UnrealEditor.modules` (copies et retour arrière dans `avant-correctif-fab-20261221`), correction éprouvée le 22 décembre par une fabrication sans contournement (session `r4d`, non essayée en jeu) : `global.ucas` et `global.utoc` y sont identiques à R3, l’écart de `Demo-R4` venait donc de `Fab` désactivé ; `Demo-R4` n’est pas remplacée ; la recette complète rejouée le 22 décembre sur ce paquet `r4d` (six scénarios, `Walk`, `WalkReturn`, `Panneau` rendus) passe et ses 14 captures sont identiques pixel à pixel à celles de `Demo-R4` ([reçus](local/dossiers/refonte-20261214/qa/R4d)), `global.ucas` fait 3 768 704 octets contre 3 774 960 en R3, cause non élucidée (le jeu monte toujours Fab) ; **E5** options de R3 non reportées, R4 démarre avec les valeurs par défaut ; **E6** paquet en configuration Development, `-Mall8DemoQA` atteignable par le lanceur. Non couvert : comparaison complète de `Mall8DemoMode.cpp` avec ses cinq fichiers, écoute, cible, G7.

Les essais de choix utilisent des poses placées de part et d'autre des seuils, à pas fixe. Seuls `Walk` et `WalkReturn` parcourent sans placement.

## Limites connues

- Environ 7 à 10 images par seconde dans les essais hors écran sur la Radeon intégrée du poste. La fluidité en jeu sur ce poste et sur la cible n'est pas établie.
- Coupures audio brèves mesurées sur la V9 ; l'écoute humaine reste à faire.
- Haut de l'atrium sombre en vue reculée.
- La voix de l'annonce vient du poste de fabrication ; ses droits de redistribution ne sont pas établis.
- Deux messages Enhanced Input au démarrage, à examiner au rendu.

- Tickets ouverts, détail dans la [suite R5](local/dossiers/livraison-20261222/recette-r5-suite.md) : **T4** droits de la voix, **T5** premiers pas en retard de 0,1 à 0,2 s dans R7, corrigé dans R9 à la mesure, écoute à faire ([cause](local/dossiers/r8-20261223/cause-t5.md), [contre-revue](local/dossiers/r7-20261223/contre-revue-r7.md)). Clos dans R7 : **T1** profondeur des vitrines, **T2** densité du sol, **T3** bruits de pas ([recette R7](local/dossiers/r7-20261223/recette-r7.md)).

## Fiche d'essai pour L

Une session d'environ 20 minutes, au casque, sans aide. Noter pour chaque ligne : bon, gênant, bloquant, avec le moment.

| # | À faire | À observer |
| --- | --- | --- |
| 1 | Lancer par `Ouvrir Mall8.cmd`, Entrée, puis N pour une nouvelle partie si une partie existe | Première impression du lieu |
| 2 | Repérage au +8 | Comprend-on quoi retenir et les deux issues ? |
| 3 | Plusieurs visites : descendre, ou revenir par le service | Chaque verdict était-il voulu ? L'indice cité était-il réel ? |
| 4 | Passer les deux raccords | Voit-on la couture ? |
| 5 | Faire une erreur | Le retour au +8 est-il compris ? |
| 6 | Fermer pendant une visite, rouvrir | Même étage, même visite ? |
| 7 | F2 : FOV, sensibilité, volume ; relancer | Réglages conservés ? |
| 8 | Atteindre la rue si possible | Fin lisible ? Durée ? |

Verdict à consigner dans [docs/DECISIONS.md](docs/DECISIONS.md) : accepté, accepté avec réserves ou refusé, avec la version essayée.

## Retour arrière

`jeu\Demo-R11` garde la version précédente et la partie de L d'avant R12 : `jeu\Demo-R11\Mall8Escalator.exe`. `jeu\Demo-R10` garde la version acceptée le 30 décembre et la partie de L d'avant R11 : `jeu\Demo-R10\Mall8Escalator.exe`. `jeu\Demo-R9` garde la version rejetée et la partie de L d'avant R10. `jeu\Demo-R7` garde la version acceptée et la partie de L d'avant R9 : `jeu\Demo-R7\Mall8Escalator.exe`. `local\mall8\Windows\Demo-R6` garde la version acceptée le 23 décembre, et sa partie ; `Demo-R5` garde celle acceptée le 22 décembre ; `Demo-R4` garde votre partie d'origine ; `archives\lanceurs\Ouvrir Mall8 - Reference R3.cmd` garde R3. Les paquets précédents restent sous `local\mall8\Windows`. Un profil V2 est refusé par un exécutable V1 : garder une copie de `run.a` et `run.b` avant de revenir à une version d'avant le format V2 ([détail](coeur/README.md#sauvegardes-v1-et-v2)).
