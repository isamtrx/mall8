# Quickstart : vérifier la fonctionnalité

Ne rien lancer pendant une fabrication ([SUIVI](../../SUIVI.md)).

| Scénario | Commande ou geste | Attendu |
| --- | --- | --- |
| Cœur et fiches | `pwsh -NoProfile -File coeur\build.ps1` | 6 fiches, 0 échec |
| Cible du lanceur | `Ouvrir Mall8.cmd --check` | Version désignée, sans lancement |
| US1 | `Verifier-Demo.ps1 -Scenario Eight`, puis `Errors`, `Resume` | [Guide](../../recette/Windows/README.md) |
| US2 | `-Scenario Walk -Render`, puis essai humain | Trajet sans placement, repères lisibles |
| US3 | `-Scenario Anomaly`, `-Scenario Panneau -Render` | Apparition, restauration, paires |
| US4 | F2 en jeu, relance | Réglages conservés |
| US5 | [Fiche d'essai](../../VALIDATION.md#fiche-dessai-pour-l), puis second PC | Écarts consignés |
