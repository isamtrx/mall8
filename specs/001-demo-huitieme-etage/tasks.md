# Tasks: MALL8, le huitième étage

**Input**: [spec.md](./spec.md), [plan.md](./plan.md)

Une tâche cochée porte sa preuve et vaut pour la version nommée. Les marques `(L)`, `(personnes)` et `(matériel)` désignent ce qu'un agent ne peut pas faire seul. `(G2)` : accord de L requis avant de commencer.

## Phase 1: Setup

- [x] T001 Projet Unreal 5.9, outils C++ et fabrication isolée dans `local\mall8\Escalator\Tools\BuildMall8Demo.ps1` (FR-027). Preuve : [recette R3](../../local/dossiers/enveloppe-r3-20261210/recette-r3-final.md)

## Phase 2: Foundational

- [x] T002 Cœur de partie, tirage et sauvegarde V2 dans `local\mall8\Escalator\Source\Mall8Escalator\mall8` (FR-014, FR-015). Preuve : [tests du cœur](../../coeur/build/tests.txt)
- [x] T003 Six fiches et liaisons dans `local\mall8\Escalator\SourceArt\Production\Anomalies` (FR-016). Preuve : [journal du 20 décembre](../../local/dossiers/refonte-20261214/reprise-r4-20261220-141200.log)
- [x] T004 Terminer et contrôler R4 sans changement de parcours, `local\mall8\Cache\ProductionDemo\r4c` (FR-012, FR-015, FR-017). Preuve : [reçus R4](../../local/dossiers/refonte-20261214/qa/R4)

## Phase 3: User Story 1 - Partie complète (P1)

- [x] T005 [US1] Repérage, consigne, chiffres et fin à la rue dans `Mall8DemoMode.cpp`, sur R1 (FR-009, FR-010, FR-011). Preuve : [recette R1](../../local/dossiers/demo-complete-20261210/recette-r1-corrigee.md)
- [x] T006 [US1] Seuils, huit décisions, erreurs et reprise, sur R2 (FR-012, FR-015). Preuve : [recette R2](../../local/dossiers/transitions-r2-20261210/recette-r2-final.md)
- [x] T007 [US1] Raccords parcourus à pied, sur R2 (FR-013). Preuve : [recette R2](../../local/dossiers/transitions-r2-20261210/recette-r2-final.md)
- [x] T008 [US1] Rebond, marche arrière et cadence variable aux seuils, `recette\Windows\Verifier-Demo.ps1` (FR-012), sur R5, cadences de 20 à 120 i/s à pas fixe. Preuve : [recette R5](../../local/dossiers/livraison-20261222/recette-r5.md)
- [x] T009 [US1] Comparer 1 000 graines aux journaux de partie et interrompre une écriture en jeu (FR-014, FR-015, SC-006). Sur R6 : 1 000 graines sans écart, 12 arrêts brutaux et 4 fichiers défectueux ; aucun arrêt n'est tombé pendant une écriture, état couvert par les fichiers tronqués et vides. Preuve : [recette R6](../../local/dossiers/livraison-20261222/recette-r6.md)
- [ ] T010 [US1] (L) Essai non guidé des deux issues et perception des raccords, `VALIDATION.md` (FR-008, FR-013)

## Phase 4: User Story 2 - Lieu crédible (P1)

- [x] T011 [US2] Étage maître et volée fermée, carte `Content\Mall8\Demo`, sur R3 (FR-003, FR-008). Preuve : [recette R3](../../local/dossiers/enveloppe-r3-20261210/recette-r3-final.md)
- [ ] T012 [US2] (L) Comparer départ, vitrine et pivot aux images du cahier, `VALIDATION.md` (FR-001, FR-006)
- [x] T013 [US2] Mesurer gabarits, profondeur et raccords, contrôler moiré et main courante sur la carte (FR-002, FR-003, FR-004), mesures faites, écarts T1 et T2 corrigés dans R7. Preuve : [suite R5](../../local/dossiers/livraison-20261222/recette-r5-suite.md)
- [x] T014 [US2] Rapprocher signalétique et textures de leurs sources vectorielles et densités, `docs\ASSETS.md` (FR-004, FR-005), densité du sol atteinte depuis R7 (T2). Preuve : [registre](../../docs/ASSETS.md)
- [ ] T015 [US2] (L) Écoute 60 s au casque, petites enceintes et mono ; inventaire des sons réellement placés (FR-007)

## Phase 5: User Story 3 - Anomalies (P2)

- [x] T016 [US3] Six mises en scène et restaurations, trois déclencheurs au joint, sur R1 et R2 (FR-017, FR-019, FR-020, FR-021, FR-022, FR-023). Preuve : [recette R1](../../local/dossiers/demo-complete-20261210/recette-r1-corrigee.md)
- [x] T017 [US3] Paire 7 et 8 de A01 au +8, sur R3 (FR-018). Preuve : [recette R3](../../local/dossiers/enveloppe-r3-20261210/recette-r3-final.md)
- [x] T018 [US3] Paires A01 au +4 et au +1, scénario `Panneau` (FR-018), sur R5. Preuve : [recette R5](../../local/dossiers/livraison-20261222/recette-r5.md)
- [x] T019 [P] [US3] Paire témoin, anomalie, visite suivante pour A02 (FR-019), sur R5. Preuve : [recette R5](../../local/dossiers/livraison-20261222/recette-r5.md)
- [x] T020 [P] [US3] Idem A03 depuis deux angles (FR-020), sur R5. Preuve : [recette R5](../../local/dossiers/livraison-20261222/recette-r5.md)
- [x] T021 [P] [US3] Idem A04 en marche arrière et après 10 s (FR-021), sur R5. Preuve : [recette R5](../../local/dossiers/livraison-20261222/recette-r5.md)
- [x] T022 [P] [US3] Idem A05 à volume nul (FR-022), sur R5, son coupé. Preuve : [recette R5](../../local/dossiers/livraison-20261222/recette-r5.md)
- [x] T023 [P] [US3] Idem A06 à deux distances, 30 et 60 i/s (FR-023), sur R5. Preuve : [recette R5](../../local/dossiers/livraison-20261222/recette-r5.md)
- [ ] T024 [US3] Essayer forçage, graine, ancrages, export et masquage en mode joueur (FR-024). Partiel : forçage, graine et masquage en jeu ; relevé des ancrages et export du journal par outils externes seulement

## Phase 6: User Story 4 - Réglages (P2)

- [x] T025 [US4] Commandes, réglages et sous-titres dans `Mall8DemoOptions.cpp` et `Mall8DemoMode.cpp`, présence dans le code, comportement non vérifié (FR-025). Preuve : [source](../../local/mall8/Escalator/Source/Mall8Escalator/Mall8DemoOptions.cpp)
- [x] T026 [US4] Vérifier chaque réglage après relance et une visite muette sous-titrée (FR-025). Sur R5 et R6. Preuve : [recette R6](../../local/dossiers/livraison-20261222/recette-r6.md)

## Phase 7: User Story 5 - Qualité et livraison (P3)

- [x] T027 [US5] Captures natives, plan de 45 s et lanceur en un clic, travée V9 (FR-027). Preuve : [journal de fabrication](../../docs/PRODUCTION.md)
- [ ] T028 [US5] Inventaire du paquet, crédits et droits de la voix, `docs\ASSETS.md` (FR-026). Partiel : inventaire fait ; droits de la voix non établis
- [ ] T029 [US5] (personnes) Panel de huit joueurs (SC-001, SC-002, SC-003)
- [ ] T030 [US5] (personnes) Comparaison aux deux références (SC-004)
- [ ] T031 [US5] (matériel) Trois parcours de 90 s sur RTX 3060 (SC-005)
- [ ] T032 [US5] (matériel) Second PC, du menu à la rue (FR-028)
- [ ] T033 [US5] Dossier de livraison : paires, capture continue, tickets d'écart, `VALIDATION.md` (FR-028, SC-007). Partiel : paires, film continu et tickets T1 à T4 réunis ; dépend de T028 à T032

## Dependencies & Execution Order

T004 précède T008, T009, T018 à T024 et T026. T010, T012 et T015 se font dans le même essai de L, sur la version désignée. T029 à T032 attendent cet essai et des moyens absents du poste. T033 clôt.

## Parallel

T019 à T023 sont indépendantes par leurs preuves, mais partagent un seul jeu à la fois sur ce poste : les exécuter en série.
