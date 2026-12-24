> [État courant de Mall8](../docs/STATUS.md) · Les constats datés ci-dessous conservent leur périmètre historique.

# Mall8 · production Windows

Source de conception `local\cahier\MALL8_Cahier_de_production.pdf`. Les vues de la page 2 guident les matières et les points d’observation. Le plan de la page 4 fixe le trajet et les seules décisions de progression. Le lieu représente un centre entretenu juste après la fermeture, hors période des fêtes.

La [matrice d’audit du 9 décembre 2026](AUDIT-CAHIER-20261209.md) relie le cahier, le prompt de réalisation et les décisions de L aux preuves par lot. Le paquet Windows V9 ouvre la travée Lot1. Le [lanceur navigateur](../Ouvrir%20Mall8.cmd) ouvre le parcours WebAssembly historique à plusieurs étages et trois anomalies. Le cœur C++ et la référence JavaScript ont chacun leur recette autonome. Le [guide de recette Windows](../recette/README-WINDOWS.md) décrit les manipulations et les seuils à contrôler. La [qualification du paquet V9](../local/mall8/Logs/Production-Lot1-v9/Controle/qualification-paquet.json) conserve G4 et G7 en attente.

## Projet et fabrication

| Élément | Emplacement ou version |
| --- | --- |
| Projet éditable | `local\mall8\Escalator\Mall8Escalator.uproject` |
| Unreal Engine | 5.9.0, CL 60738873, `++UE5+Release-5.9` |
| Outils C++ | MSVC 14.44.35230, Windows SDK 10.0.26100.0, x64 |
| Carte de la travée | `/Game/Mall8/Production/Lot1` |
| Source de la carte | `local\mall8\Escalator\Tools\CreateMall8Lot1.py` |
| Fabrique de la build | `local\mall8\Escalator\Tools\BuildMall8Lot1.ps1` |
| Journaux | `local\mall8\Logs\Production-Lot1` |
| Poste local | Windows 11, processeur et carte graphique intégrée de portable |

Le script génère la carte avec l’éditeur, compile la cible Win64 et prépare un paquet autonome. Les paquets de révision ont chacun leur dossier sous `local\mall8\Windows`. Le profil Windows de la travée utilise des reflets écran pour l’essai sur le poste local. Le profil Lumen est à éprouver sur la configuration de recette.

```powershell
& 'local\mall8\Escalator\Tools\BuildMall8Lot1.ps1' -Step All -Configuration Development
```

La fabrication incrémentale de la troisième révision peut reprendre les binaires déjà compilés. Le script contrôle leurs reçus et l’ancienneté des entrées natives avant la réutilisation.

```powershell
& 'local\mall8\Escalator\Tools\BuildMall8Lot1.ps1' -Step All -Configuration Development -Iterate -Revision v3 -ReuseBinaries
```

Le [lanceur Windows](../archives/lanceurs/Ouvrir%20Mall8%20-%20Windows.cmd) ouvre la travée. Il utilise le paquet autonome lorsqu’il est présent. Sur le poste de développement il peut aussi lancer le projet en mode jeu via l’éditeur installé.

La commande suivante reproduit la prise depuis le paquet Development. Elle enregistre les poses, les 1 350 images et un MP4 de 45 s à 30 images/s. Le profil de prise utilise Direct3D 11 à 1 280 × 720 et coupe le son. FFmpeg et FFprobe servent à encoder et à contrôler le fichier.

```powershell
& 'local\mall8\Escalator\Tools\CaptureMall8Lot1.ps1' -Revision v3 -Full45Seconds
```

## Parcours et état des lots

La travée-test fait 10 × 5 m, avec 3,2 m de hauteur libre et une caméra de preuve à 1,65 m. Les trois poses principales sont le départ à 0 s, la vitrine à 15 s et le palier à 29 s. La prise de 45 s prévoit la marche le long de la façade, une observation vers le vide, le pivot de 180° et le retour. Le trajet et les poses se consultent dans [la maquette cliquable](../maquettes/Mall8%20-%20Travee%20de%20production.html).

| Lot | Critère de passage | État |
| --- | --- | --- |
| 1 · Travée | Démarrage Windows, trois cadrages reproductibles, marche de 45 s, lecture des matières et du volume en mouvement | Démarrage et séquences observés localement en Direct3D 11. Appréciation des références en jouant, écoute et performance sur la cible restent ouvertes. |
| 2 · Étage maître | Visite témoin garantie normale, sas et descente orientés, huit bonnes décisions jusqu’à la rue, toute erreur au 8 évalué, sauvegarde cohérente | À réaliser après la recette de la travée. |
| 3 · Anomalies | Six variantes persistantes et restaurables, une au plus par visite, preuves appariées et tests de régression | Six contrats versionnés validés. Ancres, ressources et mutations à relier dans l’étage maître. |
| 4 · Démo | Exécutable Windows jouable du menu à la rue, appareil cible et deuxième PC, découverte de 10 à 15 min à mesurer | À recetter après intégration du parcours. |

Le [registre des ressources](ASSETS.md) donne les licences et les fichiers sources. Les mesures de la Radeon intégrée documenteront le poste de développement. La recette de performance demande le Ryzen 5 5600, la RTX 3060 12 Go, le profil 1080p indiqué au cahier et trois parcours de 90 s après chauffe.

## Première prise du paquet Windows

`BuildCookRun` a terminé avec le code 0 après la fabrication de 652 paquets de contenu. L’archive compte 49 fichiers et 645,6 Mio. Le cook a signalé un Blueprint de contrôleur hérité sans numéro de version d’éditeur. Le paquet a chargé la carte et produit la pose du départ sur la Radeon intégrée en Direct3D 11. [Journal de fabrication](../local/mall8/Logs/Production-Lot1/Development-package.log) · [Capture du départ](../local/mall8/Logs/Production-Lot1/Capture-D3D11-20261203-005008002/Images/01-depart.png)

Le quartier de plafond échantillonné `(390, 8)–(508, 75)` a une luminance médiane de 0 sur 255. Le carré de dallage `(340, 555)–(726, 690)` est à 247, avec 96 % des pixels à 240 ou plus. La face verte du panneau est délavée. Deux visages de mannequin sont saturés. Le bassin est visible en regardant à travers le verre. Le repère 7 est masqué depuis la pose du palier haut.

La seconde passe réduit les sources directes et refroidit leur dominante. Les joints du plafond, les devantures du fond et le contraste du panneau sont retravaillés. La plaque du palier inférieur est déplacée dans l’axe de visée depuis la dalle haute. Les mêmes poses servent à contrôler la correction.

La prise a produit 1 350 images vérifiées, assemblées en un MP4 de 45,000 s à 30 images/s et 1 280 × 720, avec décodage complet réussi. [Première prise](<../local/mall8/Logs/Production-Lot1/Capture-D3D11-20261203-005008002/Travée Mall8 - 45 s.mp4>) · [Vitrine](../local/mall8/Logs/Production-Lot1/Capture-D3D11-20261203-005008002/Images/02-vitrine.png) · [Palier](../local/mall8/Logs/Production-Lot1/Capture-D3D11-20261203-005008002/Images/03-palier.png) · [Atrium](../local/mall8/Logs/Production-Lot1/Capture-D3D11-20261203-005008002/Images/04-atrium.png)

## Deuxième build Windows

L’archive `local\mall8\Windows\Lot1-Development-v2` a été exécutée sur le même poste. La part du sol analysé à Y ≥ 240 passe de 96,2 % à 20,6 %. La luminance médiane du plafond passe de 0 à 35 sur 255. Le 7 se lit depuis la dalle haute et la fontaine reste visible depuis le garde-corps. La photo de référence reste plus sombre au sol et plus claire au plafond. Le visage des mannequins extérieurs reste saturé. [Départ](../local/mall8/Logs/Production-Lot1-v2/Capture-D3D11-20261203-011619394/Images/01-depart.png) · [Vitrine](../local/mall8/Logs/Production-Lot1-v2/Capture-D3D11-20261203-011619394/Images/02-vitrine.png) · [Palier](../local/mall8/Logs/Production-Lot1-v2/Capture-D3D11-20261203-011619394/Images/03-palier.png) · [Atrium](../local/mall8/Logs/Production-Lot1-v2/Capture-D3D11-20261203-011619394/Images/04-atrium.png)

Le cook incrémental a recompilé 22 packages et conservé 625 packages. La troisième passe fixe l’exposition et reprend le rebond des plafonds, l’enduit des chants de dalle et l’éclairage de vitrine. Elle est fabriquée dans une archive dédiée après contrôle des binaires natifs existants.

La deuxième prise a produit 1 350 images vérifiées et un MP4 de 45,000 s à 30 images/s et 1 280 × 720, avec décodage complet réussi. [Deuxième prise](<../local/mall8/Logs/Production-Lot1-v2/Capture-D3D11-20261203-011619394/Travée Mall8 - 45 s.mp4>)

## Troisième build Windows

Le lanceur de l’archive `local\mall8\Windows\Lot1-Development-v3` charge la carte de production et le mode `Mall8Lot1Mode` par défaut. Le paquet a été fabriqué avec le code de sortie 0. Le cook a recompilé 24 packages et en a réutilisé 625. Le pilote Direct3D 11 local est AMD 27.20.11032.1001. [Fabrication](../local/mall8/Logs/Production-Lot1-v3/Development-package.log) · [Chargement par le lanceur](../local/mall8/Logs/Production-Lot1-v3/Lancement/Windows.log)

Au départ, la luminance médiane du plafond atteint 108 et celle du dallage 210 sur 255. La zone de dallage mesurée passe à 0 % de pixels à Y ≥ 240. Les dalles du plafond, les joints du sol, le grand 8 et le panneau ressortent sur le même cadrage. La dominante et les contrastes locaux sont encore à comparer aux références en mouvement sur la cible. [Départ révisé](../local/mall8/Logs/Production-Lot1-v3/Capture-D3D11-20261203-012959489/Images/01-depart.png)

En vitrine, la proportion de pixels à Y ≥ 245 sur l’épaule droite passe de 85,5 % à 7,6 %. Les deux visages mesurés restent plus clairs que l’environnement. Le 7 se lit avant la volée, le parement de chant est mat et la fontaine reste visible sous les balcons. [Vitrine](../local/mall8/Logs/Production-Lot1-v3/Capture-D3D11-20261203-012959489/Images/02-vitrine.png) · [Palier](../local/mall8/Logs/Production-Lot1-v3/Capture-D3D11-20261203-012959489/Images/03-palier.png) · [Atrium](../local/mall8/Logs/Production-Lot1-v3/Capture-D3D11-20261203-012959489/Images/04-atrium.png)

La troisième prise, réalisée dans l’exécutable archivé, est vérifiée à 45,000 s, 30 images/s et 1 280 × 720. Les 1 350 images ont été enregistrées et le MP4 a été décodé intégralement. Les poses principales à 0, 15 et 29 s sont complétées par l’observation vers la fontaine à 25 s. [Film de la troisième build](<../local/mall8/Logs/Production-Lot1-v3/Capture-D3D11-20261203-012959489/Travée Mall8 - 45 s.mp4>) · [Journal de capture](../local/mall8/Logs/Production-Lot1-v3/Capture-D3D11-20261203-012959489/Windows.log)

| Critère | Observé | Écart |
| --- | --- | --- |
| Échelle et observation | Travée de 10 × 5 × 3,2 m, prises à 1,65 m, 7 lisible depuis la dalle, bassin visible depuis une pose latérale | La lecture des indices sur 40 m et lors des retours devra être vérifiée dans l’étage maître. |
| Sol, verre et éclairage | Variation de lumière mesurée sur les trois builds, textures de pierre et de tissu visibles, façade en profondeur, exposition fixe | Les reflets restent discrets et les silhouettes stylisées. La comparaison artistique avec les références reste à mener. |
| Manipulation et audio | Mode première personne et moteur des marches repris. Deux boucles originales spatialisées et contrôle numérique du raccord réussis. | Le transport dans les deux sens et l’écoute spatiale de 60 s restent à éprouver manette ou clavier en main sous Windows. |
| Boucle et anomalies | Vérifications isolées des contrats et du tirage, avec reçus ci-dessous | Témoin, seuils, verdicts, sauvegardes et six mutations à relier dans la scène. Les six paires de séquences restent à produire. |
| Performance et découverte | Chargement local sur Radeon intégrée et lancement depuis l’archive vérifiés | Mesures RTX 3060, deuxième PC, panel de huit personnes et temps médian de découverte encore ouverts. |

## Reprise visuelle des dix premiers mètres · 4 décembre 2026

L a ouvert le lanceur Windows. Il situe son rejet visuel dès le départ et demande de retrouver l’aspect des références en jeu avant de poursuivre. L a répondu « Je valide la reprise » à la présentation du parcours et des composants. L’accord porte sur la travée Windows, du 8 jusqu’à l’observation du palier 7 et au retour, avec galerie et signalétique, atrium et bassin, vitrines, matières et éclairage, caméra, volée et son. [Comparaison et parcours cliquable](../maquettes/Mall8%20-%20Reprise%20de%20la%20trav%C3%A9e%20Windows.html) · [Image du parcours](../visuels/reprise-travee-windows.png)

La V3 reste le témoin. Une prise a été refaite au démarrage depuis la caméra du joueur, sans le mode de prise scriptée, à 1 280 × 720 sous D3D11. La prise a été réalisée hors écran et sans son. La voûte est sombre, la galerie opposée et ses façades se confondent et les joints du sol sont encore peu visibles sur la première image. [Départ dans la V3](../local/mall8/Logs/Production-Lot1-v3/Depart-Joueur-Visuel-20261204-173958573/Depart00000.png)

La comparaison de la nouvelle travée suit le profil du lanceur. Au départ, relever la profondeur de la galerie, les étages opposés, la verrière et les repères 8 et SORTIE. En longeant la vitrine, contrôler le verre et la lecture des vêtements. Pendant le pivot, rechercher des reflets qui suivent les luminaires, puis lire le 7 depuis la dalle et faire demi-tour. La prise à poses fixes documente le rendu. Le contrôle des déplacements et l’écoute demandent une exécution avec les commandes du joueur.

La première correction V4 a généré la carte et produit un paquet Development autonome. Sur cette build en D3D11, l’injection des commandes du joueur a fait avancer le personnage de 213,45 cm, revenir à son point de départ et pivoter de 16,41°. Le son était coupé. La verrière et les étages se détachent davantage sur la vue de départ. Le pignon présente encore des marches à la jonction des vitres, le sol renvoie peu la lumière et le premier plan à gauche est occupé par un rideau fermé. Ces constats ont déclenché une deuxième passe, avec assemblage du pignon, cadre de verrière, étalage visible au départ, éclairage, reflets et plan des étages. [Départ V4](../local/mall8/Logs/Production-Lot1-v4/Recette/v4-entrees-20261204-175805827/01-depart.png) · [Recette des commandes](../local/mall8/Logs/Production-Lot1-v4/Recette/v4-entrees-20261204-175805827/resultat.json)

### Candidat Windows V7

La travée reprend la façade commerciale au départ, la voûte cintrée, les étalages et la lumière des balcons, le plan 8 à 0 et les reflets du dallage placés en fonction des plafonniers. Les cartes de texture du sol sont disponibles dès la première vue. Le premier essai V5 a montré que 54 images de marche faisaient franchir le nez. La recette finale utilise la caméra et les entrées du joueur et s’arrête sur la dalle haute.

Dans la V7, la recette D3D11 a parcouru 7,99 m, s’est arrêtée à 1,28 m de la volée, a pivoté sur place de 179,53° et a rejoint une position à 19,92 cm du départ. Le 7 se lit avant la première marche. La prise de démarrage et la prise après chauffe montrent le plan et les joints. [Départ en jeu](../local/mall8/Logs/Production-Lot1-v7/Recette/v7-entrees-20261204-181600568/00-premiere-seconde.png) · [Palier en jeu](../local/mall8/Logs/Production-Lot1-v7/Recette/v7-entrees-20261204-181600568/02-palier.png) · [Reçu du parcours](../local/mall8/Logs/Production-Lot1-v7/Recette/v7-entrees-20261204-181600568/resultat.json)

Les façades opposées restent plus répétitives et les reflets plus diffus que dans le cahier. Le bassin est hors du premier cadrage et le joueur doit regarder vers le bas pour l’observer. Au point de retour, la caméra peut se retrouver face au mur qui borne l’essai. Le trait du niveau 0 dépasse légèrement de la plaque du totem. La recette de mouvement tourne avec le son coupé et un pas de simulation fixe. Elle laisse ouvertes l’écoute, la mesure en temps réel et l’appréciation de L sur le rendu en jouant. [Référence du cahier](../visuels/production/depart.jpeg)

La marche scriptée de 45 s a produit 1 350 images et un MP4 1 280 × 720 à 30 images/s, décodé intégralement. Elle montre la vue de départ, la profondeur des vitrines, le regard vers le bassin, la lecture du 7 et le retour. Elle complète la preuve obtenue avec les commandes du joueur. [Marche de 45 s](<../local/mall8/Logs/Production-Lot1-v7/Capture-D3D11-20261204-181714398/Travée Mall8 - 45 s.mp4>) · [Vérification du fichier](../local/mall8/Logs/Production-Lot1-v7/Capture-D3D11-20261204-181714398/decodage.txt)

À cette étape, le [lanceur Windows](../archives/lanceurs/Ouvrir%20Mall8%20-%20Windows.cmd) sélectionnait la V7 et se repliait sur la V3. La commande et le repli ont été vérifiés sur une copie du CMD. L’archive V3 est restée en place et ses données de jeu n’ont pas été utilisées pour les essais. [Fabrication V7](../local/mall8/Logs/Production-Lot1-v7/Development-package.log) · [Vérification du lanceur](../local/mall8/Logs/Production-Lot1-v7/Controle/lanceur.txt) · [Dossier de contrôle](../local/mall8/Logs/Production-Lot1-v7/Controle/qualification.json)

La recette V7 rejouée le 4 décembre confirme les empreintes des conteneurs et retrouve 7,99 m de marche, 179,53° de pivot et un retour à 19,92 cm du départ. Le relevé à l’horloge du moteur sur Radeon intégrée donne 8,68 i/s, avec une médiane de 114,64 ms et un p95 de 122,03 ms, à 1 280 × 720, sous D3D11 et hors écran. Le calcul porte sur 74,79 s après chauffe, avant le démarrage de la fabrication suivante. Trois relevés espacés de 70,72 s montrent que les deux boucles sont actives au départ. Le niveau du moteur calculé par Unreal passe de 0,158 au départ à 0,346 près du palier. Le raccord audible et l’inversion stéréo au demi-tour restent à éprouver au casque. [Recette des commandes](../local/mall8/Logs/Production-Lot1-v7/Recette/v7-entrees-20261204-202743453/resultat.json) · [Mesures locales](../local/mall8/Logs/Production-Lot1-v7/Recette/v7-temps-reel-20261204-202916883/mesures.json)

La V8 a rétabli le plan entier et les neuf repères sur leur plaque. La recette de marche, de pivot et de retour passe. La vue de départ révèle un défaut supplémentaire. Le plan masque la partie gauche du grand 8 et seuls 64 % des pixels sombres du chiffre correspondent encore à ceux de la V7 sur la même vue. Le seuil avant de retenir la correction suivante est de retrouver les deux contours du 8 et le plan complet dans la même image, avec le 7 lisible au palier. [Contre-exemple V8](../local/mall8/Logs/Production-Lot1-v8/Recette/v8-entrees-20261204-204543571/00-premiere-seconde.png)

### Candidat Windows V9

Le plan et le grand 8 sont entièrement visibles dès la première seconde et après stabilisation. Les chiffres 8 à 0 et leurs repères sont dans la plaque. Sur la même pose qu’en V7, les pixels sélectionnés du grand 8 correspondent tous dans la tolérance de la comparaison. Le 7 se lit avant la première marche. La recette des commandes retrouve 7,99 m de marche sur la dalle, un pivot de 179,53° et un retour à 19,92 cm du départ. Le [lanceur Windows](../archives/lanceurs/Ouvrir%20Mall8%20-%20Windows.cmd) ouvre la V9 avec repli vers V7, puis V3. Les branches ont été vérifiées sur copie du CMD. [Départ V9](../local/mall8/Logs/Production-Lot1-v9/Recette/v9-entrees-20261204-205620476/00-premiere-seconde.png) · [Palier V9](../local/mall8/Logs/Production-Lot1-v9/Recette/v9-entrees-20261204-205620476/02-palier.png) · [Reçu du parcours](../local/mall8/Logs/Production-Lot1-v9/Recette/v9-entrees-20261204-205620476/resultat.json) · [Comparaison du 8](../local/mall8/Logs/Production-Lot1-v9/Controle/cadrage.json)

Par rapport aux références, les reflets restent plus diffus, les galeries opposées plus répétitives et le bassin hors de la vue initiale. La vue de retour donne sur la limite physique de la travée. L’écoute au casque, le test sur la RTX 3060 et le retour de L sur la travée restent ouverts avant de passer à l’étage maître.

La première capture continue V9 s’est interrompue en 720p après 1 286 images. La reprise en 960 × 540 compte 1 350 images à 30 i/s. FFmpeg a décodé intégralement le film de 45,000 s. Depuis l’audit du 9 décembre, le script de recette exige le nom exact de la carte Lot1, associe le mode au même chargement et permet de rejouer le journal sans ouvrir le jeu. L’exécution directe du script corrigé a reproduit la marche, le pivot et le retour de la V9 à pas fixe, audio désactivé. [Script corrigé](../recette/VerifierEntreesTravee.ps1) · [Nouvel essai V9](../local/dossiers/audit-cahier-20261209/windows-execution-v9-resultat.md) · [Film V9](<../local/mall8/Logs/Production-Lot1-v9/Capture-D3D11-20261204-210717498/Travée Mall8 - 45 s.mp4>)

## Recette préparatoire de la progression

La référence JavaScript conserve le contrat historique du cahier et du prompt (paquets 4/4, séries de deux au plus). Le rejeu du 9 décembre retrouve le reçu sur 1 000 graines, 128 000 visites, 15 000 jonctions de paquets et 4 000 interruptions simulées en mémoire. Il sert à comparer les deux règles. [Commande et périmètre](../recette/README.md) · [Reçu historique](../archives/tirage-4-4/resultat-1000-graines.json)

Le 3 décembre, L a choisi « Sans paquet, série de 3 ». Le cœur C++ autonome applique cette décision pour les visites évaluées, avec une catégorie forcée après trois identiques et un sac des six anomalies sans remise. L’ordre 4/4 par personne reste un protocole de recette contrôlé en développement. Le 9 décembre, deux défauts du diagnostic ont été corrigés. Le marqueur d’une visite forcée survit au rechargement en schéma V2, qui relit les sauvegardes V1. Le stockage refuse les états qu’il ne pourrait pas relire. Le nouveau candidat autonome passe **567 643 assertions, zéro échec**, sur copie avec MSVC. [Décision](../coeur/DISCOVERY.md#élément-falsifiant-examiné) · [Guide du cœur](../coeur/README.md) · [Rejeu du candidat](../local/dossiers/audit-cahier-20261209/rejeu-coeur-pilote.txt) · [Contrôle du correctif autonome](../local/dossiers/audit-cahier-20261209/controle-coeur-correctif-final.json)

La compilation de l’hôte et le test `Mall8.Core.Run` ont réussi dans une copie Unreal distincte. L’utilisation par le mode de jeu, les seuils physiques, les anomalies en scène et la reprise après interruption du jeu restent à recetter. [Résultat Unreal et journaux](../local/dossiers/audit-cahier-20261209/integration-resultat.md)

Les six contrats sont validés contre le cahier. Le contrôle strict du 9 décembre échoue sur la première ressource d’A01, `lower_sign_text`. L’inventaire contient 31 ancres à poser et 17 ressources à relier, dont une facultative. Après l’accord couvrant l’étage maître, relier les fiches à la carte, puis filmer les variantes et la restauration du témoin. [Fiches et commande de validation](../local/mall8/Escalator/SourceArt/Production/Anomalies/README.md)

## Recette locale de la travée V9 · 10 décembre 2026

Trois exécutions du paquet V9 ont mesuré les trames en temps réel sur la Radeon intégrée, en D3D11 hors écran à 1 280 × 720, avec audio actif et profils d’essai distincts. La troisième a réussi l’aller-retour sur la dalle haute. Le mouvement instrumenté donne 8,14 m à l’aller, un pivot de 179,53° et un arrêt à 45,70 cm du départ. Le segment de marche, pivot et retour contient 225 trames à 7,33 i/s en moyenne, avec un p95 à 162,13 ms. Le résultat est un diagnostic local. [Rapport Windows](../local/dossiers/travee-v9-et-maquette-20261210/windows.md) · [Rejeu du journal](../local/dossiers/travee-v9-et-maquette-20261210/rejeu-v9-pilote.json)

La capture audio isolée du premier passage dure 91,97 s en stéréo. Les sources de moteur et de ventilation apparaissent dans le journal. Sept coupures presque muettes de 21 à 469 ms ont été mesurées pendant la capture active. Deux coïncident approximativement avec des sous-alimentations audio signalées par Unreal. L’écoute au casque, la recette sur RTX 3060 et l’acceptation de L restent ouvertes. [Contre-revue du signal](../local/dossiers/travee-v9-et-maquette-20261210/revue-audio.md) · [Contrôle du paquet après les essais](../local/dossiers/travee-v9-et-maquette-20261210/windows-controle-final.txt)

## Étage maître · parcours de la démo Windows

L’image du parcours place les six repères de la galerie d’environ 40 m et ses deux seuils. La maquette HTML fait essayer le repérage au +8, l’exploration libre, les issues, l’erreur qui renvoie au +8, la reprise simulée et la sortie qui suit le RDC. Le retour vers le sas est schématisé et les cas sont scénarisés. [Image du parcours](../visuels/parcours-etage-maitre.png) · [Maquette cliquable](<../maquettes/Mall8 - Étage maître.html>) · [Composants et cas d’essai](../local/dossiers/travee-v9-et-maquette-20261210/parcours.md) · [Recette finale de la maquette](../local/dossiers/travee-v9-et-maquette-20261210/progression-finale.md)

Le 10 décembre 2026, L a répondu « c'est ok pour le moment fini la démo complete » après avoir reçu l’image, la maquette et les composants. Cet accord G2 couvre le parcours proposé et sa mise en œuvre dans la démo. Le premier candidat Windows doit être éprouvé du repérage au +8 jusqu’au seuil de rue, avec les deux issues, la reprise et la restauration des six anomalies. L’essai Windows sur l’équipement cible et l’acceptation du résultat restent distincts. [Périmètre et preuves attendues](../local/dossiers/demo-complete-20261210/plan-g1.md)

## Démo Windows R1 prête à essayer · 10 décembre 2026

Le [bouton Démo Windows](<../archives/lanceurs/Ouvrir Mall8 - Demo.cmd>) a été éprouvé avec le paquet local `local\mall8\Windows\Demo-R1`. Entrée commence le repérage ou reprend la visite. La souris oriente la vue. ZQSD et WASD déplacent le joueur. F1 affiche l’aide et F2 ouvre les commandes et le confort. Le menu de gauche a été capturé par le bouton sous Direct3D 11. [Accueil en jeu](../local/mall8/Cache/ProductionDemo/QA/Lanceur-20261210-110721284/Accueil.png)

La recette locale a rejoué le repérage, deux mauvaises issues, les huit bons verdicts consécutifs, le RDC et la rue. Elle a contrôlé la reprise de la même visite après fermeture et les six anomalies. Une seconde recette avec le rendu actif a marché du sas à la plaque puis dans une visite normale jusqu’au-delà du peigne de l’escalator, sans placement de la capsule. [Recette du paquet exact](../local/dossiers/demo-complete-20261210/recette-r1-corrigee.md) · [Trajet en Direct3D 11](../local/mall8/Cache/ProductionDemo/QA/Jeu-Walk-20261210-110757720/execution.json)

La galerie éclairée, les vitrines et les repères sont lisibles sur les captures locales. L’atrium est plus sombre que la maquette et les façades opposées se répètent. La validation visuelle en jeu, l’écoute au casque, le débit d’images sur la RTX 3060 et le panel du cahier restent ouverts. Le candidat est installé pour l’essai de L. [Qualification](../local/dossiers/demo-complete-20261210/qualification-r1.json) · [Ressources et crédits](ASSETS.md)

L a relevé que la R1 coupe le trajet entre le verdict et le couloir suivant. La contre-revue du rendu a également constaté que le pignon de l’atrium masque le petit numéro. La R2 corrige les passages sous dalle et de service dans le parcours approuvé, ainsi que l’implantation du pignon et la ligne de vue du panneau. [Périmètre et critères R2](../local/dossiers/transitions-r2-20261210/contrat.md)

## Démo Windows R2 · passages à pied

Le [bouton Démo Windows](<../archives/lanceurs/Ouvrir Mall8 - Demo.cmd>) a été vérifié avec `local\mall8\Windows\Demo-R2`. Après le verdict, le joueur poursuit sous la dalle ou dans le couloir de service. Le virage masque le raccord vers le nouveau couloir. L’allure et le regard sont conservés dans le passage. Si la partie est fermée entre le verdict et le virage, la sauvegarde reprend au niveau confirmé. [Lancement R2](../local/mall8/Cache/ProductionDemo/QA-R2/Lanceur-20261210-135903514/execution.json)

Les deux parcours vers le +7 passent en Direct3D 11 sans placement, avec une pause volontaire avant le virage. Le petit 7 est lisible avant la première marche. La ronde, les erreurs, les six anomalies et la reprise ont été rejouées sur le paquet exact. Le service reste de plain-pied et certaines flèches des panneaux apparaissent comme des carrés. L’essai par L et l’appréciation de la fluidité sur la cible restent ouverts. [Recette R2](../local/dossiers/transitions-r2-20261210/recette-r2-final.md) · [Qualification R2](../local/dossiers/transitions-r2-20261210/qualification-r2.json)

## Démo Windows R3 · enveloppe autour de l’escalator

Sur la capture de L, le fond noir apparaît là où le volume supérieur autour de la volée reste ouvert. La R3 raccorde le plafond, les murs, l’éclairage et les rives vitrées à l’étage maître. Dans les deux prises D3D11 avant la première marche, la proportion de pixels presque noirs dans la moitié haute passe de 97,75 % à 0,66 %. [Vue R2](../local/mall8/Cache/ProductionDemo/QA-R2/Jeu-Walk-20261210-135437121/02-petit-numero.png) · [Vue R3](../local/mall8/Cache/ProductionDemo/QA-R3/Jeu-Walk-20261210-142707696/01-petit-numero.png)

Le [bouton Démo Windows](<../archives/lanceurs/Ouvrir Mall8 - Demo.cmd>) sélectionne R3 depuis `local\mall8\Windows\Demo-R3`. Le 7 normal et le 8 d’A01 sont lisibles à pose identique. Les deux trajets jusqu’à la nouvelle galerie passent sur ce paquet et les panneaux de direction emploient des mots lisibles. Dans les vues reculées, le haut de l’atrium reste sombre. [Recette R3](../local/dossiers/enveloppe-r3-20261210/recette-r3-final.md) · [Qualification R3](../local/dossiers/enveloppe-r3-20261210/qualification-r3.json)


## 14 décembre 2026 · Refactorisation R4

Les [sources de référence](STATUS.md) réutilisent le parcours de R3. Les commandes de démarrage identifient la version demandée et s’arrêtent si elle manque. La travée V9 et la branche navigateur sont conservées.

Les sources du directeur, du tirage, du cycle de visite, des seuils et du format de sauvegarde sont désormais communes à Unreal et aux tests autonomes. La nouvelle validation d’A02 porte sur la pose atteinte et les collisions. Le démontage invalide la présentation précédente, y compris si la restauration échoue.

La fabrication r4c a vérifié la copie de 515 entrées, la configuration de la démo et les six fichiers de scène R3. Voir le [suivi de la recette](../local/dossiers/refonte-20261214/qa/qualification.md) et le [registre du lot](../local/dossiers/refonte-20261214/missions.md). Seuls les contrôles exécutés sur le candidat visé font foi.
