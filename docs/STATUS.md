# Mall8 · référence de jeu

Le bouton [Ouvrir Mall8](<../Ouvrir Mall8.cmd>) ouvre explicitement la démo R7 (`Demo-R7`). L’argument --check indique la cible sans démarrer le moteur. Une version absente est assemblée depuis `installation\`, vérifiée et installée dans `jeu\`.

## Parcours maintenu

Départ et repérage au +8, galerie unique, observation, descente si rien ne change ou retour par le service si une anomalie est visible. Un franchissement orienté valide le choix. Une erreur ramène au +8. Le tirage s’effectue visite par visite, avec au plus trois catégories identiques consécutives et un sac des six identifiants. Le format V2 et la lecture V1 sont conservés.

## Répartition des responsabilités

| Élément | Source active | Vérification |
|---|---|---|
| Règles de partie | [Module métier](../local/mall8/Escalator/Source/Mall8Escalator/mall8/) | [Tests autonomes](../coeur/build.ps1) sur ces mêmes sources |
| Scène et diagnostic | [Module Unreal](../local/mall8/Escalator/Source/Mall8Escalator/) | [Scénarios Windows](../recette/Windows/) |
| Catalogue | [Fiches de production](../local/mall8/Escalator/SourceArt/Production/Anomalies/) | Validation stricte puis tests de contrats |
| Carte | [Mall8Demo](../local/mall8/Escalator/Content/Mall8/Demo/) | Contrôle des acteurs à la génération, empreintes lors de la réutilisation |
| Paquet | [Fabrication](../local/mall8/Escalator/Tools/BuildMall8Demo.ps1) | Copie isolée et manifeste du résultat |

La configuration générale conserve le modèle navigateur et la surcharge Windows locale conserve Lot1. Le profil de fabrication Demo règle la carte dans les quatre fichiers de configuration de sa copie. Pour la démo, utiliser ce profil. Les outils de génération de la galerie et de la travée restent des dépendances de fabrication.

Flux, interfaces et formats : [ARCHITECTURE.md](ARCHITECTURE.md).

## Références historiques

[Classement et politique de conservation](../archives/README.md) · [Matrice du 9 décembre](AUDIT-CAHIER-20261209.md) · [Journal de fabrication](PRODUCTION.md) · [Registre du lot](../local/dossiers/refonte-20261214/missions.md)

Les preuves R3 ne valident pas un nouveau binaire. Les essais de joueurs, le son au casque, la comparaison graphique, les performances sur RTX 3060, la réinstallation sur un second poste et l’acceptation finale restent séparés du contrôle technique local.
