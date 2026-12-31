# Mall8 · périmètre

Établi le 20 décembre 2026 à partir des sources citées. La rédaction détaillée tirée du cahier est dans la [spécification](specs/001-demo-huitieme-etage/spec.md), la [matrice d'audit](docs/AUDIT-CAHIER-20261209.md) garde les critères datés. Ce fichier donne le périmètre du lot et l'état de chaque critère. Ses états remplacent ceux de la matrice, arrêtés au 9 décembre, avant les démos R1 à R3.

## Besoin

Un joueur apprend une galerie de centre commercial, repère ce qui y a changé et choisit une issue sans valider par inadvertance. Découverte : [docs/DISCOVERY.md](docs/DISCOVERY.md).

- **Acteur :** joueur nouveau, sur PC Windows.
- **Première exigence vérifiable :** depuis `Ouvrir Mall8.cmd`, faire le repérage au +8, prendre huit bonnes décisions et atteindre la rue. Fermé puis rouvert, le jeu reprend la même visite.
- **Cas limite :** fermeture entre le verdict et le virage du passage. La reprise se fait au niveau confirmé.
- **Sources de conception :** cahier `local\cahier\MALL8_Cahier_de_production.pdf` (V1, 14 pages) et décisions datées de L ([docs/DECISIONS.md](docs/DECISIONS.md)). Une décision postérieure au cahier l'emporte.

## Inclus

Démo Windows jouable : galerie unique d'environ 40 m, repérage, six anomalies, progression du +8 à la rue, retour au +8 sur erreur, sauvegarde et reprise, commandes et confort, paquet autonome lancé en un clic. Accord G2 du 10 décembre.

## Exclus

- Achat de ressources, et publication d'une autre version que R7 (publiée le 24 décembre sur décision de L).
- Navigateur historique, travée V9 et anciens paquets : conservés, sans évolution.
- Les [dix évolutions](docs/EVOLUTIONS.md) proposées : backlog, sans accord.
- Passage en produit : L a décidé le 23 décembre que Mall8 reste un POC.

## État des exigences au 23 décembre

« Vérifié » désigne un contrôle automatisé sur le paquet ou le cœur. Il ne vaut pas acceptation. Les preuves portent sur R1 à R3 et, depuis le 20 décembre, sur R4 : six scénarios et trois parcours rendus, contre-revue du 21 décembre ([suivi](SUIVI.md), [validation](VALIDATION.md)). R5 a passé la recette élargie du 22 décembre ([recette R5](local/dossiers/livraison-20261222/recette-r5.md)). R6 est active depuis le 23 décembre ([recette R6](local/dossiers/livraison-20261222/recette-r6.md)).

| ID | Sujet | État | Preuve acquise | Reste à obtenir |
| --- | --- | --- | --- | --- |
| L1-01 | Départ au +8 conforme à la référence | À juger | Cadrages V9 et démo | Comparaison en mouvement et avis de L |
| L1-02 | Gabarits, modules, rampe, raccords | Partiel | Traversées instrumentées ; mesures de la carte ([suite R5](local/dossiers/livraison-20261222/recette-r5-suite.md)) | T1 corrigé dans R7 : vitrines de 2,19 m |
| L1-03 | Grille, densités, signalétique | Partiel | [Registre des ressources](docs/ASSETS.md) | T2 corrigé dans R7 : sol à 853 px/m ; lecture à distance par un joueur |
| L1-04 | Lumière et reflets | Partiel | Enveloppe de la volée fermée en R3 | Haut de l'atrium encore sombre ; comparaison sur cible |
| L1-05 | Son | Partiel | Sources placées, sortie audio démarrée | Écoute au casque, enceintes et mono |
| L1-06 | Captures, plan de 45 s, un clic | Vérifié | Film V9, bouton R3 | Reprendre sur le paquet accepté |
| L2-01 | Galerie unique et six repères | Partiel | Marche R1 à R3 sans placement | Essai non guidé des deux issues |
| L2-02 | Repérage, verdict, erreur, sortie | Vérifié | `Fresh`, `Errors`, `Eight` | Essai humain |
| L2-03 | Seuils orientés et transitions | Partiel | `Walk`, `WalkReturn`, raccords R2 ; rebond, marche arrière, 20 à 120 i/s et cadence variable sur R5 | Continuité perçue |
| L2-04 | Tirage et sauvegarde | Vérifié pour l'essentiel | Tests du cœur, `Eight`, reprise en deux processus ; 1 000 graines en jeu, 12 arrêts brutaux, 4 fichiers défectueux sur R6 | Arrêt pendant une écriture |
| L3-01 | Une anomalie au plus, restauration | Vérifié | Six apparitions et restaurations ; témoin, anomalie, visite suivante de A02 à A06 sur R5 | Touche R après un échec de restauration ; l'échec lui-même est exercé sur R5 et R6 |
| L3-02 | Outils de développement | Partiel | Forçage et reçus en mode recette, sans effet en mode joueur sur R5 | Affichage des ancrages et export du journal dans la démo (outils externes seulement), flux d'édition |
| A01 | Descente impossible | Vérifié | `Panneau` sur R4 et R5 : normal 7/3/RDC, A01 8/4/1 aux étages +8, +4, +1 | Essai humain |
| A02 à A06 | Silhouette, puits, rideau, annonce, ticket | Partiel | Paires visuelles sur R5 ; ruban du ticket A06 corrigé | Paires sonores du cahier p. 9 et 10 |
| L4-01 | Commandes et confort | Partiel | Réglages changés au clavier et relus sur R5 ; touches 1 à 4 corrigées sur AZERTY ; visite muette sous-titrée sur R5 et R6 | Essai humain |
| L4-02 | Droits et crédits | Partiel | [docs/ASSETS.md](docs/ASSETS.md) | Droits de la voix locale avant toute diffusion |
| L4-03 | Panel de huit joueurs | Ouvert | Aucune | Recrutement et session |
| L4-04 | Comparaison à deux références | Ouvert | Aucune | Clips, huit évaluateurs |
| L4-05 | Performance sur RTX 3060 | Ouvert | Diagnostic local seul, environ 7 à 10 i/s sur Radeon intégrée, hors écran | Machine cible |
| L4-06 | Paquet, second PC, dossier | Ouvert | Paquet autonome local | Second PC, paires et tickets ; R5, R6 et R7 acceptées par L |

## Critère d'acceptation du lot

L'essai de L sur le paquet désigné, selon la [fiche d'essai](VALIDATION.md#fiche-dessai-pour-l). Les critères L4-03 à L4-05 demandent des personnes ou un matériel absents de ce poste.

## Retour arrière

Les paquets `Demo-R1` à `Demo-R7`, `Demo-R9` à `Demo-R11` et `Lot1-Development*` restent sous `local\mall8\Windows`. Le bouton désigne explicitement sa version.
