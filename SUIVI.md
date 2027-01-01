# Mall8 · suivi et reprise

Dernière mise à jour : 1er janvier 2027. Périmètre : [SCOPE.md](SCOPE.md). Preuves : [VALIDATION.md](VALIDATION.md).

## Lot actif · R12, installée le 1er janvier 2027, en attente de l'avis de L (G7)

Mandat de L : « Oui, sans l'écho », « Fabrique R12 », « Installe R12 » ([décisions](docs/DECISIONS.md)). Responsable : session Claude du 31 décembre. Aucun fork.

| Élément | État |
| --- | --- |
| Contenu | Usure des sols et des murs, ombres posées, vêtements remodelés, lampadaire reposé, rue prolongée, brume et reflet allégés. Même parcours, mêmes anomalies, même code |
| Preuve à l'image | [Avant et après](local/dossiers/r12-20261230/R12-0-avant-apres.jpg), tout le parcours dans le même dossier |
| Recette | 23 étapes réussies au dernier passage, dont sept reprises expliquées : [recette R12](local/dossiers/r12-20261230/fabrication/recette-r12.md) |
| Version active | `Demo-R12` sur le poste de L ; partie et réglages copiés depuis R11, originaux gardés |
| Reste visible | Défauts annoncés à L avant la fabrication : [essais](local/dossiers/r12-20261230/LISEZMOI.md) |
| Fluidité | 34 à 42 images/s contre 28 à 37 pour R11, passages alternés avec les réglages de L |
| Dépôt public | Code et documents ; le jeu installable y reste R7 |

**Prochaine action.** Essai et avis de L sur R12. Aucune autre version sans demande de L.

## Lot précédent · R11, installée le 31 décembre, sans avis de L

Mandat de L : « Fabrique et installe R11 » ([décisions](docs/DECISIONS.md)). Responsable : session Claude du 30 décembre. Aucun fork.

| Élément | État |
| --- | --- |
| Contenu | Panneau sombre, rez-de-chaussée jaune, rue noire, tache sous la fontaine et défauts trouvés par la revue du parcours corrigés. Même parcours, mêmes anomalies |
| Preuve à l'image | [Comparaison R10 et R11](local/dossiers/r11-20261230/R10-et-R11.jpg) |
| Recette | 23 étapes réussies au dernier passage, 1 000 tirages dont 7 parties rejouées après un dépassement de délai : [recette R11](local/dossiers/r11-20261230/fabrication/recette-r11.md) |
| Version active | `Demo-R11` sur le poste de L ; partie et réglages copiés depuis R10, originaux gardés |
| Reste visible | Liseré noir à la jonction des deux salles ; noir sur les côtés de la rue ; sol plus clair à la place de la fontaine ; vêtement du mannequin A02 noirci au bord ; comptoir A06 sans ombre au sol |
| Fluidité | Égale à R10 à 1 ms près (médianes de quatre passages alternés), 20 à 26 images/s sur le poste |
| Dépôt public | Code et documents ; le jeu installable y reste R7 |

## Lot précédent · R10, acceptée par L le 30 décembre (G7)

Mandat de L : « Oui, continue » sur l'essai aux six effets, puis « installe R10 dès que la recette passe et push » ([décisions](docs/DECISIONS.md)).

| Élément | État |
| --- | --- |
| Contenu | Galerie refaite et éclaircie, atrium visible sur toute la marche, réflexion plane au sol, halo des lampes, trois mannequins habillés, réglage d'image plus fluide. Même parcours, mêmes anomalies |
| Fabrication | Session `r10`, script [Fabriquer-R10.ps1](local/dossiers/r10-lumiere-20261229/fabrication/Fabriquer-R10.ps1) ; scène : [r10-lumiere](local/dossiers/r10-lumiere-20261229/LISEZMOI.md) |
| Recette | 23 étapes réussies au dernier passage, 1 000 tirages ; trois étapes rejouées : [recette R10](local/dossiers/r10-lumiere-20261229/fabrication/recette-r10.md) |
| Version | `Demo-R10`, active du 29 au 31 décembre ; partie et réglages copiés depuis R9, originaux gardés |
| Dépôt public | Code et documents de R10 ; le jeu installable y reste R7 |

Ses défauts connus sont traités par R11.

## Lot antérieur · R9, installée puis rejetée par L le 29 décembre

Hall de départ du cahier, aller-retour obligatoire, regard à 1,30 m. L : « c'est de pire en pire ». [Recette](local/dossiers/r9-20261229/recette-r9.md). Paquet et partie conservés.

## Lot antérieur · R7, acceptée par L le 23 décembre (G7)

Mandat de L : « corrige les vitrines, le sol et les bruits de pas », puis « installe R7 dès que la recette passe et push ».

| Élément | État |
| --- | --- |
| Responsable | Session Claude du 23 décembre |
| Contenu | T1 vitrines de 2,19 m, T2 sol en 4K, T3 bruits de pas. Même parcours, mêmes anomalies |
| Fabrication | `local\mall8\Cache\ProductionDemo\r7`, script [Fabriquer-R7.ps1](local/dossiers/r7-20261223/Fabriquer-R7.ps1) |
| Recette | Passée, 1 000 tirages ; un lancement trop lent rejoué : [recette R7](local/dossiers/r7-20261223/recette-r7.md). [contre-revue](local/dossiers/r7-20261223/contre-revue-r7.md) : conforme avec réserves |
| Version | `Demo-R7` ; partie et réglages de R6 copiés, originaux gardés dans `Demo-R6` |
| Dépôt | [isamtrx/mall8](https://github.com/isamtrx/mall8), public ; `outils\Pousser.ps1` à chaque fin de lot |

**Restes.** R8 fabriquée mais jamais installée, sa recette ayant échoué ; sa correction des premiers pas est reprise dans R9. Aucun avis de L sur le volume et le rythme des pas n'est consigné ; les réserves de la [contre-revue](local/dossiers/r7-20261223/contre-revue-r7.md) restent ouverts. La fiche d'essai n'a pas été remplie : T010, T012 et T015 restent ouvertes. Côté agent, si L le demande : affichage des ancrages et export du journal dans la démo (T024), ombre du joueur à contrôler à l'image. Dossier ASEF : [qualification-r7-g7.json](local/dossiers/r7-20261223/qualification-r7-g7.json).

## Lot antérieur · R6, acceptée par L le 23 décembre (G7)

Corps du joueur retiré de l'image pendant la descente. [Recette](local/dossiers/livraison-20261222/recette-r6.md), [contre-revue](local/dossiers/livraison-20261222/contre-revue-r6.md). Mall8 reste un POC (décision de L du 23 décembre).

## Lot antérieur · R5, acceptée par L le 22 décembre (G7)

Touches 1 à 4 sur AZERTY et ruban du ticket A06. [Recette](local/dossiers/livraison-20261222/recette-r5.md), [suite R5](local/dossiers/livraison-20261222/recette-r5-suite.md). La fiche d'essai n'a pas été remplie : T010, T012 et T015 restent ouvertes.

## Lot antérieur · R4

Refactorisation sans changement de parcours, fabriquée le 20 décembre, ouverte par le bouton du 21 au 22 décembre. Reprise d'une partie R3 vérifiée, contre-revue faite le 21 décembre, réserves dans [VALIDATION.md](VALIDATION.md). [Registre du lot](local/dossiers/refonte-20261214/missions.md). Une fabrication de contrôle `r4d`, sans désactiver `Fab`, donne les mêmes 14 captures.

## Obstacles

- Mémoire du poste : 0,9 Gio physique et 4 Gio engageables pour fabriquer.
- Aucun équipement cible (RTX 3060), aucun second PC et aucun panel disponibles.
- Le projet Unreal n'est pas sous Git : copier avant de modifier.
- Espace libre très faible sur le poste de fabrication.

## File de travail · cahier des charges (G1)

Fonctionnalité Spec Kit : [001-demo-huitieme-etage](specs/001-demo-huitieme-etage/tasks.md). Chaque exigence y est reliée à ses tâches ; `python -B outils/verifier_speckit_asef.py` contrôle la couverture.

| Mission | Tâches | Porteur | Dépend de | Chemins réservés | État | Preuve attendue | Validation humaine |
| --- | --- | --- | --- | --- | --- | --- | --- |
| M1 Terminer R4 | T004 | Session qui a lancé R4 | Mémoire | `local\mall8\Cache\ProductionDemo\r4c`, `local\mall8\Windows\Demo-R4` | Terminé, remplacé par R5 | Manifeste, scénarios, captures | Non |
| M2 Essai et écoute | T010, T012, T015 | L | M1 | Aucun | À faire | Fiche d'essai | Oui |
| M3 Recette des règles et réglages | T008, T009, T024, T026 | Pilote | M1 | `recette/Windows` | Partiel : T008, T009 et T026 faits, T024 incomplet | Reçus par scénario | Non |
| M4 Paires des anomalies | T018 à T023 | Pilote | M1 | `recette/Windows`, dossier de preuves | Fait sur R5 et R6 | Captures appariées | Non |
| M5 Mesures et ressources | T013, T014, T028 | Pilote | M1 | `docs/ASSETS.md` | Partiel : T013 et T014 faits, droits de la voix ouverts (T028) | Relevé, registre | Non |
| M6 Panel et comparaison | T029, T030 | L et participants | M2 | Aucun | Bloquée | Feuilles, notes | Oui |
| M7 Cible et second PC | T031, T032 | L | M2, matériel | Aucun | Bloquée | Traces, reçus | Oui |
| M8 Dossier de livraison | T033 | Pilote | M3 à M7 | `VALIDATION.md` | À faire | Dossier complet | Oui (G7) |

**Estimation des forks.** Zéro fork d'écriture : M3, M4 et M5 utilisent un même jeu et un même poste, qui n'admet qu'un outil lourd. Un fork au plus, en lecture seule, pour la contre-revue avant de désigner R4 puis avant M8 : deux forks distincts au total, un actif par vague, sans sous-agent. Chemin critique : M1 → M2 → corrections éventuelles → M3 et M4 → M8. M6 et M7 dépendent de moyens absents. Coût non mesuré. Au réalisé à ce jour : aucun fork ouvert pour cette fonctionnalité.

## Lot secondaire · raccord Spec Kit et ASEF (20 décembre)

Spécification, plan et tâches tirés du cahier, extension `asef`, contrôle `outils/verifier_speckit_asef.py`. Dossier : [qualification-claude.json](local/dossiers/speckit-20261220/qualification-claude.json) (constitution 1.1.0 ratifiée, Codex et Claude), G2, G3 et G7 en attente ; le dossier courant du portefeuille reste celui de R4. Reste à essayer : un premier passage des skills et des crochets dans Codex ou Claude. Originaux : `local\dossiers\documentation-20261220\avant-alimentation`.

## Décisions attendues de L

Accepter ou non R12 après essai ; publier ou non un paquet plus récent que R7. R7 publiée le 24 décembre sur décision de L ; dépense jamais décidée ([DECISIONS](docs/DECISIONS.md)).
