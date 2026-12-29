# Recette Windows de la démo Mall8

Le banc rejoue les parcours de `Verifier-JeuDemo.ps1` et de la recette R3 sur un paquet donné. Les exécutions créent un profil neuf par scénario, redirigent les répertoires temporaires et applicatifs vers le dossier de l’exécution, et déposent les traces, captures et empreintes sous `-ProofRoot`. Le verrou éventuel est local à ce dossier QA.

## Exécution

Exemple R3 de référence :

```powershell
$qa = 'local/dossiers/refonte-20261214/qa/R3'
& 'recette/Windows/Verifier-Demo.ps1' `
  -Package 'local/mall8/Windows/Demo-R3' -ProofRoot $qa -Scenario Eight
```

Pour R4, remplacer `-Package` par le chemin du paquet candidat et créer un sous-dossier distinct sous le dossier QA autorisé. Le reçu consigne le binaire, les conteneurs, leurs empreintes, la graine, les tirages attendus, les paramètres, le profil isolé et le journal. R4 peut fournir son tirage de référence avec `-ExpectedDraws`; le scénario Eight vérifie les huit visites, leur ordre, les six anomalies sans répétition, au moins une visite normale, la limite de trois catégories identiques, les trois joints concernés, les issues, les sauvegardes et la sortie.

```powershell
& 'recette/Windows/Verifier-Demo.ps1' `
  -Package '<paquet R4>' -ProofRoot '<dossier QA R4>' -Scenario Eight `
  -Seed 16 -ExpectedDraws A03,A04,Normal,A02,Normal,A06,Normal,A05
```

La valeur `ExpectedDraws` de l’exemple reprend la référence historique de seed 0 de la recette du 10/12. Elle ne s’applique à R4 que si le candidat garde ce contrat. Le seed 16 de R3 a un tirage distinct, consigné dans le script. Ne pas réutiliser un profil de jeu réel.

Autres scénarios : `Boot`, `Reperage`, `Fresh`, `Errors`, `Eight`, `Resume`, `Anomaly`, `Walk`, `WalkReturn`, `Panneau`. `-Render` active les captures D3D11 hors écran; `Panneau` l’exige. `-Audio` laisse le son actif, mais ne mesure pas sa qualité. Sans `-Render`, le scénario logique utilise NullRHI, pas une mesure de fluidité. Les vérifications de confort, d’écoute et de comparaison visuelle restent des tâches humaines décrites dans la matrice QA.

La commande `-DryRun` valide les calendriers et l’oracle synthétique sans démarrer le jeu. Le banc refuse l’exécution quand Unreal Editor, le compilateur ou le jeu est déjà actif. Cette protection évite de concurrencer une construction en cours.

Le contrôle des limites et des dépendances se rejoue sans démarrer le jeu :

```powershell
& 'recette/Windows/Verifier-Banc.ps1' `
  -Package 'local/mall8/Windows/Demo-R3' `
  -ProofRoot 'local/dossiers/refonte-20261214/qa'
```

Il vérifie la syntaxe, les calendriers et l’oracle, l’absence des anciennes dépendances de sortie, le confinement des profils, et le rejet d’une séquence au-delà de trois de même catégorie, d’un paquet absent et du scénario Panneau sans rendu. Le reçu va dans `verifier-banc.json` sous le dossier QA demandé.

`Panneau -Render` produit six captures en paires normal/A01 aux étages +8, +4 et +1. Les poses doivent correspondre sur position et orientation; l’image permet de vérifier que seul le chiffre bas varie. Exécuté sur R4 à R7.

## Contrôles complémentaires (22 décembre)

`Verifier-Livraison.py` ajoute ce que `Verifier-Demo.ps1` ne couvre pas. Profils isolés, bilan JSON sous le dossier de preuves, code 1 en cas d'échec.

| Lot | Contrôle |
| --- | --- |
| `seuils` | Recul avant le seuil, rebond, marche arrière, sortie du sas ; cadences fixes de 20 à 120 images/s ; cadence variable en temps réel (`variable-Down`, `variable-Return`) |
| `interruptions` | Douze arrêts brutaux autour des enregistrements (aucun n'a coupé une écriture en cours), emplacement tronqué, altéré, vide ou en lecture seule |
| `tirages` | Parties complètes en jeu comparées au tirage du cœur (`coeur/tests/tirages.cpp`) |
| `joueur` | Aides de recette sans effet en l'absence de `-Mall8DemoQA` |
| `paires` | Témoin, anomalie, visite suivante pour A02 à A06, même caméra. Rendu D3D11 |
| `restauration` | Remise en état empêchée : message affiché, joueur retenu, reprise après relance |
| `muette` | Volume nul : sous-titres présents, puis absents une fois l'événement passé ou l'option coupée. Rendu D3D11 |
| `obstacles` | Marche libre dans le hall de départ : ni chute, ni traversée du banc, du pilier, des vitrines ou du garde-corps |
| `moire` | Huit vues rapprochées de la galerie, à regarder : le lot ne juge rien lui-même |

```powershell
python -B recette/Windows/Verifier-Livraison.py --package local/mall8/Windows/Demo-R7 --proof <dossier> --jobs 2 seuils
python -B recette/Windows/Verifier-Livraison.py --package local/mall8/Windows/Demo-R7 --proof <dossier> pas
```

`Verifier-Reglages.py` ouvre la vraie fenêtre environ une minute, change les réglages au clavier, ferme, relance et relit. Ne pas utiliser le clavier pendant ce temps. `--lot touches` réaffecte les quatre commandes avec la rangée du haut puis le pavé numérique. `--lot archive` abîme l'enregistrement le plus récent, l'archive avec A, puis reprend sur l'autre.

`Filmer-Descente.py` enregistre un plan continu au clavier, du +1 à la rue ; `--reglage` contrôle le trajet sans rendu. Regarder le film : c'est lui qui a montré le corps du joueur sur l'escalator, que les captures fixes n'avaient pas fait voir.

`outils/exporter_journal.py` tire d'un journal la liste des visites en CSV. `outils/releve_carte.py` tire du relevé de `MeasureMall8Demo.py` les mesures et le plan des ancrages.

Deux jeux à la fois au plus sur ce poste : à quatre, la mémoire sature et des lancements restent bloqués. Les deux outils refusent de démarrer si un jeu ou une fabrication est déjà ouvert. Les vues libres emploient `BugItGo`, commande du moteur : elles prouvent l'image, pas le trajet.

## Depuis R9

À la première visite, la plaque n'accepte la fin du repérage qu'après un passage à la porte de service. Tous les essais font donc d'abord ce passage ; `Reperage`, `Walk` et `WalkReturn` le font à pied. `Reperage` vérifie aussi qu'une descente trop tôt ramène au départ. Les vues de `paires` pour A03 et A06, et le champ de vision attendu par `reglages`, sont ceux de R9 : ces lots échouent sur un paquet plus ancien.

## Provenance

`Verifier-Demo.ps1` dérive de `Verifier-VolumeR3.ps1`; `Essayer-DemoWindows.ps1` et `Verifier-DemoWindowsTrace.py` dérivent du banc du 10/12. Les copies adaptent les chemins de sortie et les profils au dossier QA choisi, exposent le paquet et la séquence de référence comme paramètres, et ajoutent les paires A01/normal aux étages +8, +4 et +1. Les recettes originales restent inchangées. Les scénarios R3 existants, leurs graines et seuils demeurent la base de comparaison; les résultats doivent être rattachés au SHA du candidat effectivement essayé.
