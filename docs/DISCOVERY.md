# Mall8 · découverte

## Leçon du 30 décembre 2026 · des défauts annoncés trop tard

*Établi.* Avant de fabriquer R10, l'agent avait vu le rez-de-chaussée jaune, la rue noire et la tache sous la fontaine. Il les a jugés mineurs et ne les a dits à L qu'après l'installation. Le panneau sombre n'a été vu que dans le film du jeu fini, car seules des vues choisies étaient contrôlées. Une revue de tout le parcours, quatre regards par point, a montré d'autres défauts dès le premier passage.

**Règle.** Avant toute fabrication : rendre tout le parcours, regarder chaque image, corriger, puis donner à L la liste de ce qui reste. Un défaut connu ne s'annonce jamais après la livraison.

## Reprise du 29 décembre 2026 · L rejette R9

**Fait.** L a ouvert R9 environ 50 secondes, puis : « c'est de pire en pire », « t'as rien fait » au sujet des effets demandés le 26 décembre (instances procédurales, matières PBR, réflexions planes, émissif et halo, lumière volumétrique, dégradé de couleur). Vérification : ces effets avaient été essayés sur une copie, puis laissés hors de R9, sans que ce soit dit clairement. Reproche fondé.

**Fait.** R9 colle deux lieux : un hall neuf, clair, et l'ancienne galerie, sombre et jaune. Les six anomalies et l'essentiel de la marche sont du côté ancien. Une partie en cours y reprend directement : le hall neuf peut ne pas être vu.

**Lectures sur *The Exit 8*.**

| Observé | Comportement recherché | Mall8 R9 |
| --- | --- | --- |
| Un seul couloir, sans menu ni titre au lancement ([Hon](https://adrianhon.substack.com/p/the-exit-8)) | Mémoriser le lieu dès les premières secondes | Deux lieux, plus un aller-retour imposé |
| Carrelage blanc, néons durs, rendu proche de la photo (même source) | Toute ligne déplacée paraît fausse | Pénombre jaune : l'œil ne distingue pas défaut et anomalie |
| Affiches d'un côté, portes de l'autre, un passant qui revient (même source) | Des repères comptables, toujours à la même place | Rideaux presque identiques, vide sombre à droite |
| Surtout des anomalies discrètes, quelques-unes violentes, sans répétition (même source) | Entretenir le doute, puis la peur | Six anomalies, aucune menace |
| Un passage, une règle, un prix ([note.com](https://note.com/bespfjapan/n/na1c701c5b4ab?hl=en)) | Finir un petit jeu très soigné | Beaucoup de versions, un lieu jamais fini |

**Concurrents dans un centre commercial.** [False Mall](https://store.steampowered.com/app/3095550), [Escape: Mall](https://store.steampowered.com/app/3639220) (plus de 40 anomalies, descente d'étage en étage par ascenseur), [Lawncrest Mall](https://store.steampowered.com/app/5376020) (50 annoncées). Le thème seul ne distingue donc pas Mall8. La descente par escalator et l'atrium restent ses signes propres : *hypothèse*.

**Modèle retenu (inférence forte).** Un seul lieu, court, net et uniformément éclairé, au rendu des images du cahier. La beauté sert la règle : sans rendu crédible, une anomalie ressemble à un défaut du jeu.

**Inconnues critiques.** Dimensions du couloir d'*Exit 8* et méthode d'éclairage : aucune page lue ne les donne. Fluidité sur la carte cible. Coût des réflexions planes : Epic conseille de prévoir [la moitié du temps d'image](https://dev.epicgames.com/documentation/en-us/unreal-engine/planar-reflections-in-unreal-engine).

**Ce qui ferait changer d'avis.** L préfère l'ancienne galerie, ou des joueurs trouvent les anomalies aussi bien dans la pénombre.

## Synthèse du modèle causal · 20 décembre 2026

Condensé des sections datées ci-dessous, qui gardent leur portée d'origine. Aucune observation de joueur extérieur n'existe à ce jour.

**Question de départ (inférence forte).** Qu'est-ce qui, dans la traversée d'un centre commercial, se comporte déjà comme un jeu ? Un lieu répétitif qu'on croit connaître, où remarquer un détail changé demande de l'avoir regardé avant.

**Problème réel (inférence forte).** Le joueur accepte de perdre sa montée s'il pense avoir mal regardé, pas si le jeu a compté un seuil à sa place, changé le tirage au rechargement ou laissé traîner une anomalie ([cœur](../coeur/DISCOVERY.md)).

**Public.** Joueur nouveau sur PC Windows. Âge, habitudes de jeu et familiarité avec ce genre : *inconnue critique*.

**Faits établis.** Le cahier de production V1 fixe le parcours. Deux références du genre, *The Exit 8* et *Platform 8*, s'appuient sur un lieu lisible et répété. L a rejeté le rendu Windows dès la première vue le 4 décembre. La version à plusieurs volumes imposait des détours et séparait l'indice de la sortie. Les parcours automatisés prouvent le fonctionnement, pas la compréhension.

**Explications concurrentes du défaut d'orientation.** (a) Une galerie unique aux repères fixes rend le changement attribuable. (b) Le nombre de volumes compte moins que la distance entre l'indice et le chemin ordinaire. Départage : même signalétique et mêmes commandes sur les deux tracés.

**Métriques.** Cahier p. 13 : au moins 7 reformulations correctes sur 8 joueurs, 28 choix normaux sur 32, 24 anomalies sur 32 avec l'indice réel. Partie libre de 10 à 15 minutes : *hypothèse*.

**Ce qui ferait changer de direction.** L'indice exige la première marche ou un détour ; un demi-tour compte comme verdict ; la règle n'est comprise qu'avec aide ; la série de trois est jugée injuste ou devinée.

**Inconnues critiques.** Compréhension à froid. Équité perçue de la règle. Fluidité : les essais locaux sur GPU intégré sont très en dessous d'un jeu confortable. Ce qui distingue Mall8 des autres jeux à anomalies : non examiné, à étudier avant toute diffusion.

## Production Windows · travée étalon

**Établi.** Le cahier de production fixe un parcours en vue subjective, de la galerie du 8 jusqu’à la rue. Le plan de la page 4 donne une galerie droite d’environ 40 m, les commerces à gauche, le vide à droite, le sas de service derrière et l’escalator public au fond. Les quatre vues de la page 2 fixent les repères visuels. Le navigateur a permis de tester l’ancien parcours à plusieurs étages. Le retour sur sa cohérence rend nécessaire un contrôle de l’échelle et des lignes de vue en mouvement dans la build Windows.

**Inférence forte.** Une seule galerie de référence permet au joueur d’apprendre le lieu et d’attribuer un changement à une anomalie. La lecture du numéro du bas depuis la dalle et l’accès au sas pendant le retour permettent de décider après observation. La disposition est falsifiée si le joueur doit toucher le seuil pour voir l’indice ou si une colonne masque le chemin à hauteur d’œil.

**Hypothèse.** Le carrelage scanné, le verre modelé, l’éclairage continu du plafond et les vitrines éclairées après fermeture suffisent à rendre le lieu crédible dans la durée. Trois poses à hauteur d’œil et une marche continue de 45 s doivent révéler les défauts de reflets, de contacts, de stabilité et de visibilité du RDC avant duplication.

**Inconnues critiques.** La comparaison visuelle en mouvement, la lisibilité des six anomalies pour la première découverte, la tenue du profil graphique sur la configuration cible et le temps de 10 à 15 minutes dépendent de la recette en jeu. Le [suivi de production](PRODUCTION.md) donne les preuves recueillies par lot.

### Retour de L sur le départ Windows · 4 décembre 2026

**Établi.** L a ouvert Windows et situe la perte de crédibilité dès la première vue. Il demande de reprendre les seuls dix premiers mètres, avec les images du cahier comme cible en jeu, avant de poursuivre. La V3 cadre les repères principaux. L’atrium opposé est sombre, la galerie paraît courte, les reflets des cassettes sont peu perceptibles et les mannequins ont des volumes simplifiés. Le générateur confirme une verrière plane munie de raidisseurs, un mur d’arrêt dans la perspective et des vitrines distantes surtout composées de fonds et de socles. La passe de 45 s existante est scriptée, hors écran et sans son.

**Inférence forte.** La première impression dépend surtout de la continuité des volumes et de signes d’un lieu exploité. La référence articule la volée, les galeries superposées, les vitrines et la fontaine dès le départ. Une hausse uniforme de luminosité peut rendre les détails existants visibles, sans rétablir les volumes et la profondeur commerciale absents. Les précédentes corrections d’exposition n’ont pas suffi pour L.

**Hypothèse concurrente.** À géométrie identique, la réponse des surfaces en verre, pierre et inox et la répartition des luminaires pourraient expliquer une part importante de l’écart. Une comparaison en deux passes depuis la vraie caméra de départ, d’abord sur les formes et la perspective, puis sur l’éclairage et les matières, permet de vérifier où l’image gagne en crédibilité. Si la géométrie seule ne rend pas les étages lisibles ou si la correction des reflets n’est visible qu’à l’arrêt, le modèle reste insuffisant.

**Inconnues critiques.** Le détail et les reflets doivent tenir pendant un déplacement et un pivot à cadence réelle sur ce poste. La fidélité sera encore soumise à l’essai de L. Les essais fixes sont complémentaires. La traversée reste celle du cahier, du départ à la vitrine, au bassin et au palier, puis retour. L a validé le parcours et les composants de la reprise avant la modification Unreal. [Suivi de la travée](PRODUCTION.md#reprise-visuelle-des-dix-premiers-mètres--4-décembre-2026)

## Essai de l’escalator dans le navigateur

**Faits établis.** La maquette HTML permet de comparer trois vues et de choisir de descendre ou de faire demi-tour. Le visuel de l’escalator montre deux paliers depuis une caméra à hauteur humaine. Unreal 5.9 Preview 2 et Emscripten 6.0.10 sont installés. Turnkey reconnaît le SDK Wasm. Chrome a accès à un adaptateur WebGPU matériel sur ce poste.

**Hypothèse.** Une seule volée avec ses garde-corps et deux paliers suffit pour vérifier que la descente et le retour sont compréhensibles en mouvement, et que Chrome peut exécuter la scène avec les commandes de jeu.

**Inconnues critiques au départ.** Le démarrage de l’export dans Chrome, la capture de la souris et le franchissement des jonctions avec les paliers. La fluidité reste à mesurer sur ce poste.

**Critère de vérification.** Le build Wasm démarre dans Chrome. Depuis le palier haut, on peut s’engager, s’arrêter à mi-volée, se retourner, remonter puis rejoindre le palier bas lors d’une seconde descente. Une collision bloquante, une perte des commandes ou un échec au démarrage invalide l’essai sur ce poste.

**Résultat établi.** Dans Chrome 158 avec WebGPU, l’export Unreal a démarré et capturé la souris. L’essai a couvert la descente depuis le 8, le demi-tour à mi-volée, le retour au palier 8 puis la descente jusqu’au palier 7. Un décalage entre les coordonnées absolues du curseur et le mouvement relatif provoquait un saut de caméra au premier mouvement. La page conserve un point de référence stable pour la souris et transmet les mouvements relatifs au jeu. Les marches sont fixes dans cet essai.

Le projet Unreal se trouve dans `local\mall8\Escalator` et l’export navigateur dans `local\mall8\Navigateur`. Le lanceur `archives\lanceurs\Ouvrir Escalator 3D.cmd` ouvre l’essai depuis le dossier Mall8.

## Rendu de la galerie

**Fait établi.** La variante du visuel avec le 7 en bas fixe le cadrage du passage normal. Les repères sont la colonne 8 au premier plan à gauche, la galerie visible autour de la trémie, le panneau SORTIE au-dessus du 7 et les mains courantes au premier plan.

**Inférence forte.** Reprendre ces volumes et leur position améliore davantage la ressemblance que le seul changement de couleurs. La scène utilise la même caméra de jeu et la même pente de collision. Les garde-corps translucides, le carrelage et les vitrines donnent de la profondeur lorsque la caméra pivote.

**Vérification.** Comparer la première image réelle du jeu à la référence à proportion 16:9. Chercher les repères, leur ordre dans l’image et la visibilité des marches. Rejouer la descente, le demi-tour à mi-volée, le retour au 8 et l’arrivée au 7 dans Chrome sur l’export WebAssembly.

**Résultat établi.** La capture Chrome montre le 8 au premier plan, la vitrine à sa droite, le panneau SORTIE au-dessus du 7 et les mains courantes qui encadrent les marches. Le trajet complet et la sortie de capture par Échap sont vérifiés dans Chrome. Les mannequins sont intégrés aux textures des vitrines. Les reflets des plafonniers sur le carrelage sont simulés par le matériau et suivent le point de vue.

## Finition visuelle

**Fait établi.** Dans la capture précédente, l’éclairage uniforme aplatit les piliers et le mur clair ferme la perspective. Les nervures des marches et des rideaux vibrent à la distance de jeu. Le visuel de référence montre des zones plus sombres, des plafonniers encastrés et des reflets marqués au sol.

**Inférence forte.** Les ombres de contact et les luminaires localisés peuvent rendre la profondeur lisible dès le départ. Séparer la contribution des reflets de la couleur du carrelage permet de conserver visibles ses joints et ses variations. La trame antialiasée des marches et des rideaux doit aussi rester lisible en mouvement.

**Vérification.** Reprendre les captures de départ, mi-volée et arrivée dans le même navigateur et au même format. Vérifier la lisibilité des chiffres et du chemin dans les zones plus sombres, les reflets en déplacement et le franchissement des paliers.

**Résultat établi.** Dans Chrome, le nouveau rendu montre les ombres au pied des piliers et des vitrines, les plafonniers encastrés et leurs reflets sur le carrelage. Les chiffres 8 et 7 sont lisibles sur la vue de départ. Le demi-tour à mi-volée, la remontée et la descente complète au 7 passent sur l’export avec ces matériaux.

## Matériaux et maillages de l’escalator

**Fait établi.** Le visuel cible montre des dalles de pierre claire, un enduit fin, de l’inox brossé et des marches striées. La précédente scène utilisait des surfaces générées et des mannequins intégrés à la texture des vitrines.

**Inférence forte.** Les cartes de relief et de rugosité rendent les matières lisibles pendant la descente. La géométrie des mains courantes, les rainures des marches et les mannequins habillés en volume donnent des repères qui évoluent avec l’angle de vue.

**Résultat établi.** L’export Wasm intègre le calcaire et l’enduit en 2K, l’inox brossé, les cinq maillages de l’escalator et les vitrines en volume. Les captures Chrome de départ et de pied d’escalator permettent de contrôler le rendu. Le calcul des ombres précalculées n’a pas abouti sur ce poste. La version navigateur utilise les ombres temps réel et des reflets calculés par les matériaux. Les [sources et licences](ASSETS.md) sont documentées.

## Parcours du 8 à la sortie

**Fait établi.** La maquette HTML fait jouer huit décisions du 8 au rez-de-chaussée. Chaque étage propose trois vues et conserve son tirage pendant leur inspection. Deux parcours Chrome ont vérifié l’arrivée à la sortie avec les trois types d’anomalies et le retour au 8 après une erreur au 1. Au moment du cadrage, la scène Unreal s’arrêtait au palier 7.

**Inférence forte.** Reprendre les matériaux, les vitrines et les escalators existants permet de conserver les repères visuels pendant la descente. Garder l’observation libre évite de confondre un changement de point de vue avec une décision.

**Hypothèse à valider.** En 3D, deux passages donnent un sens physique aux choix de la maquette. Descendre s’engage en franchissant le seuil bas. Faire demi-tour s’engage par le passage à l’arrière du palier. Une bonne décision ouvre le chemin vers l’étage suivant. Au rez-de-chaussée, la partie se termine en franchissant la porte de sortie.

**Vérification en 3D.** Faire les trois observations à chaque étage, s’arrêter à mi-volée et remonter sans engager un choix, puis tester séparément chaque anomalie. Rejouer une sortie complète et une erreur au 1 pour vérifier que le retour au 8 remet les variantes et la progression à zéro. Un tirage qui change pendant l’inspection, un choix déclenché trop tôt ou une sortie inaccessible invalide le parcours.

**Résultat en 3D.** La scène Unreal relie les étages 8 à 1 à un atrium commun et à une porte de sortie au rez-de-chaussée. Les passages et l’état de partie sont gérés par le module Unreal. Les trois variantes du décor sont appliquées à l’étage actif. Une erreur replace le joueur à son départ au 8. Le premier cadrage et les matériaux réemployés ont été conservés. Les chants des dalles utilisent l’enduit et les balcons ont des sous-faces acoustiques.

**Recette navigateur.** Chrome 158 a parcouru les huit volées lors d’une partie normale. Une partie mixte a couvert les trois anomalies, le franchissement de la porte, le rejeu avec R et le retour au 8 sur une erreur commise au 1. Les entrées de mouvement ont été envoyées au jeu via le clavier sous capture souris. Les traces et captures sont dans local\mall8\Logs\Chrome-Parcours-Finition-Mixte et local\mall8\Logs\Chrome-Parcours-Finition-Normal.

**Fabrication.** Unreal 5.9 Preview 2 utilise Emscripten 6.0.10 pour WebAssembly. Le build du module éditeur utilise les outils Microsoft x64 14.44.35230 et le SDK Windows 10.0.26100.0 sous local\mall8\Fabrication\VC2022\AutoSDK. Le lanceur Windows ouvre l’export sous local\mall8\Navigateur\Wasm.

## Direction visuelle du niveau complet

**Faits établis.** Les références montrent un carrelage satiné et peu contrasté, des plafonniers ancrés dans les dalles, des vitrines chaudes et un fond d’atrium lisible. Dans l’export actuel, le sol des balcons reprend les cartes de texture mais perd une partie des reflets et des ombres de contact calculés au départ du 8. Le vestibule se termine sur des murets avec une plaque lumineuse au-dessus, ce qui explique le fond noir observé au seuil.

**Inférence forte.** Régler ensemble la taille et la variation des dalles, les normales des matériaux, le pied des piliers et la position des spots. Réemployer les cadres, rideaux, plafonniers, bancs, plantes et garde-corps. Donner au rez-de-chaussée un vestibule vitré qui ouvre sur un parvis nocturne en volume, avec un tapis de seuil et du mobilier sur les côtés. La géométrie du passage doit rester praticable jusqu’au seuil de sortie.

**Hypothèse.** Une pierre plus douce et des reflets localisés calculés à l’altitude du palier se rapprocheront des références avec le profil WebGPU Forward déjà utilisé. Les candidats Poly Haven [Marble 01](https://polyhaven.com/a/marble_01), [Interior Tiles](https://polyhaven.com/a/interior_tiles) et [Square Floor Patern 01](https://polyhaven.com/a/square_floor_patern_01) ont chacun leurs cartes de couleur, de normales DirectX et de rugosité en 2K sous local\mall8\Fabrication\DirectionVisuelle\Materials. Les sommes publiées ont été vérifiées. Marble 01 sert de matière de pierre à essayer avec une trame de joints alignée. Square Floor Patern 01 est la proposition pour le parvis.

**Inconnue critique.** La fidélité de la lumière et le coût GPU de ces réglages sur l’ensemble de la scène restent à mesurer. La recette compare les mêmes points de vue dans deux exports Chrome et rejoue les parcours normal et mixte. Un effet débordant d’un étage à l’autre, une anomalie devenue illisible ou une obstruction du seuil invalide le réglage.

**Parcours validé.** La [maquette cliquable](../maquettes/Direction%20visuelle%20Mall8.html) compare les captures en jeu aux images de départ. Le [concept de sortie](../visuels/direction-visuelle/sortie-cible.png) a été généré avec l’outil d’images intégré à partir du cadrage actuel et des références d’atrium et d’escalator.

<details>
<summary>Prompt du concept de sortie</summary>

Create a single 16:9 photorealistic architectural concept image for Mall8, an original French shopping centre game. Input 1 is the existing in-game ground-floor end of the player path. Keep its composition and spatial logic: camera facing straight toward a central through-passage and open glass exit, stout round column on the right, with a large dark petrol green 0, and dark petrol green overhead wayfinding plaque with the exact word SORTIE in off-white. Pull the camera slightly back to include the full lintel and a little more of the walls each side. Inputs 2 and 3 supply the actual material and lighting language: ordinary late-night mall, pale large square honed limestone floor with fine joints and low-contrast natural mottling, warmer cream mineral plaster, brushed stainless, clear subtly tinted glass, recessed rectangular fluorescent ceiling panels. Rework the scene as a recognizable, staffed-in-daytime but now empty ground-floor exit: a closed shop frontage at left with an aluminum roller shutter and a small lit window display, a comfortable realistic mall bench and cylindrical brushed steel planter with a generic indoor tree against the side wall at right, entrance floor mat flush with floor, open framed double glass doors at center with credible hinges/pulls, a small wall-mounted directory beside the door with abstract rows, no legible fake text. Keep the centre of the passage and the silhouette of the 0 unobstructed. Beyond the door, an actual covered exterior at night with dark concrete paving, a low curb, subdued blue-grey outside, a little believable building depth and a faint street light, delicate warm indoor spill on the threshold. Ambience like the input references: calm, vacant, functional mall at closing, soft shadows that anchor objects, warm 3500k interior luminaires, subtly visible light reflections on stone and glass, neutral white tops, quiet dark greens and browns. Eye-level wide angle 24-28mm, professional interior photograph, high detail but grounded, accurate perspective, soft dynamic range. No people, no dramatic horror, no signage except SORTIE and 0, no neon, no lens flare, no UI or overlays, no borders. Only one image.

</details>

**Intégration Unreal.** Le sol intérieur utilise la pierre scannée Marble 01 avec des joints droits de 74 cm. Les balcons, les vitrines et les cages d’escalator ont reçu des éléments de décor et des sources localisées. Les reflets des plafonniers sont calculés par matériau à l’altitude du palier et la lumière du parvis prend une teinte plus froide. Le rez-de-chaussée comprend des vantaux vitrés ouverts, un tapis de seuil, une vitrine, du mobilier et un extérieur nocturne modélisé en volume.

**Résultat établi.** La comparaison dans Chrome couvre sept cadrages du départ au parvis, avec les captures avant dans local\mall8\Logs\Chrome-Direction-Avant et les captures finales dans local\mall8\Logs\Chrome-Direction-Final. La recette a franchi les huit volées puis la porte dans le scénario normal. La partie mixte a couvert les trois anomalies, la sortie, le rejeu et un retour au 8 après une erreur au 1. L’atrium reste plus resserré que l’image de référence.

## Agrandissement de l’atrium

**Fait établi.** Dans l’ancien export, les escalators occupaient presque toute l’ouverture visible du balcon. Le nouveau volume prolonge la traverse qui borde la cage d’escalators et dégage une ouverture de 9 × 26 m, avec 25,6 m entre le balcon du 8 et le rez-de-chaussée. Chaque étage propose un balcon vitré et des coursives bordées de vitrines, de piliers et de plafonniers. Les reflets du carrelage et de l’inox suivent les luminaires de chaque étage.

**Règle de jeu conservée.** Le bassin et le dallage du rez-de-chaussée sont visibles pendant un passage normal. Quand l’atrium présente une anomalie, ils laissent place à six niveaux supplémentaires dans le puits. Observer depuis le balcon ne valide aucun choix. Les volées, les seuils de descente et de demi-tour, les départs et la sortie gardent leurs coordonnées.

**Recette navigateur.** La vue oblique depuis le 8 montre les galeries superposées et la fontaine au fond. Les captures normales et anormales au 5 ont été prises au même endroit à 1,3 cm près et avec un écart de visée de 0,01°. Les deux parties ont franchi la porte de sortie. La partie mixte a montré le chiffre répété, le mannequin dans la galerie et le puits sans fond, puis a vérifié le retour au 8 lors d’une erreur au 1. Les captures et les traces sont dans local\mall8\Logs\Chrome-Grand-Atrium-Normal et local\mall8\Logs\Chrome-Grand-Atrium-Mixte. La version jouable est servie par le lanceur Unreal habituel.

## Vitrines et lumière du grand atrium

**Fait établi.** Dans le premier export du grand atrium, les vues depuis le 8 montrent des murs nus entre les vitrines ponctuelles. Les chants des dalles et les murs du fond ont un éclairage presque uniforme. Le bassin conserve le même motif d’eau à caméra fixe.

**Intégration Unreal.** Le décor reprend la pierre et les rideaux métalliques existants. Des façades continues alternent vitrines éclairées et rideaux fermés sur les deux galeries. Des appliques éclairent le mur du fond et le matériau du sol accentue les ombres de contact au pied des piliers. Les ondulations du bassin et les reflets des jets évoluent avec le temps. Les dimensions du grand atrium et ses passages sont conservés.

**Recette navigateur.** Les captures `local\mall8\Logs\Chrome-Atrium-Lumieres-Avant` et `local\mall8\Logs\Chrome-Atrium-Lumieres-Normal` reprennent deux angles identiques depuis le 8. Trois images à caméra fixe confirment un mouvement localisé dans l’eau du bassin. Les parcours normal et mixte atteignent la sortie. Le reçu mixte dans `local\mall8\Logs\Chrome-Atrium-Lumieres-Mixte` confirme les trois anomalies, le rejeu et le retour au 8 après une erreur au 1.

## Matières des vitrines et reflets du carrelage

**Fait établi.** Dans l’export avec les appliques, les vitrines ponctuent la perspective, mais leurs objets sont encore des volumes simples proches de la façade. Au sol, le reflet des plafonniers domine le reflet des vitrines.

**Intégration Unreal.** Le grand atrium utilise des renfoncements vitrés de 124 cm avec des projecteurs sur rail, des mannequins habillés et des plantes. Les vitrines du premier parcours reçoivent des cadres et des socles en pierre. Le matériau du carrelage estime l’intersection du rayon réfléchi avec le plan des vitrines. Il distingue la lumière des plafonniers de celle des commerces, tient compte de la rugosité locale et atténue le reflet dans les joints. Ce calcul est utilisé par le rendu WebGPU du navigateur.

**Comparaison.** Les témoins dans `local\mall8\Logs\Chrome-Vitrines-Temoin-Lumieres` et les captures dans `local\mall8\Logs\Chrome-Atrium-Vitrines-Normal` reprennent les mêmes angles. L’écart de position est de 2,54 cm pour la vitrine de près et de 0,64 cm pour le sol. Les reflets des vitrines apparaissent le long des façades et la trame des joints reste lisible.

**Recette.** Les parcours normal et mixte atteignent la sortie dans Chrome. La partie mixte vérifie le chiffre répété, le mannequin dans la galerie, le puits sans fond et le retour au 8 après une erreur au 1. Le conteneur de niveau renvoyé par l’adresse de jeu a la même empreinte que celui de l’export vérifié.

## Jonctions, collisions et lisibilité des étages

**Faits établis.** Les huit descentes de l’export vitrines valident le choix avant la fin géométrique de la volée. Dans Chrome, le passage du 8 au 7 survient à X545,92 pour une fin de pente à X560. Remonter ensuite au palier 8 replace la capsule à son altitude d’origine, alors que le jeu conserve l’étage 7. Les piliers des transferts provoquent une déviation d’environ 70 cm sur deux trajectoires proches du mur. La recette précédente empruntait des axes qui les évitaient. Le dossier `local\mall8\Logs\Chrome-Physique-Temoin-20261201-225130` contient les traces et les captures de ces essais.

**Causes.** Le déclencheur s’active au contact de l’avant de la capsule, avant que son centre rejoigne le palier. Certaines collisions de garde-corps s’arrêtent avant le maillage qui les représente. Une descente validée change l’étage de jeu. La montée par la même volée n’est reliée à aucun changement d’étage. Le premier hall demande en outre un virage pour retrouver la volée suivante, tandis que les étages intermédiaires alternent les côtés.

**Correction ciblée.** Placer les déclencheurs de descente sur la dalle et valider la sortie après le vestibule. Ramener les supports vers les rives, suspendre les panneaux et signaler le couloir du 7. Maintenir le numéro inférieur lisible depuis l’axe d’approche. Aligner la collision des garde-corps sur leurs extrémités visibles et reprendre les raccords métalliques des escalators.

**Parcours validé.** Le [schéma](../visuels/parcours-physique-mall8.png) et la [maquette cliquable](../maquettes/Parcours%20physique%20Mall8.html) montrent comment retrouver l’étage physique en remontant une volée déjà validée. Le passage de demi-tour utilise un sas qui masque le raccord quand le joueur poursuit sa marche. La maquette couvre les trois anomalies, le retour au 8 après une erreur et la sortie. Chrome l’a testée sur ordinateur et en largeur mobile. L a validé le parcours et ses composants avant l’intégration des transitions.

**Intégration Unreal.** Le sas a deux ouvertures et un tronçon opaque en retrait. Le passage vers l’étage suivant se fait au milieu de ce tronçon et conserve le cap et le tangage. Les marqueurs de remontée rétablissent l’étage supérieur quand le joueur atteint sa dalle. Les rampes de collision rejoignent les peignes à chaque extrémité et les parois latérales suivent le verre visible. Les pièces métalliques ont été reprises dans le maillage de l’escalator.

**Résultat établi.** Dans Chrome, les huit descentes s’engagent entre 42,79 et 51,33 cm après le pied de la volée. La recette normale vérifie aussi un retour à mi-volée sur chaque escalator et une remontée complète du 7 au 8 après validation. La recette mixte traverse cinq sas, dont celui du 8 et la réception au rez-de-chaussée, montre les trois anomalies et vérifie le retour au 8 sur une erreur au 1. Les deux parties valident la sortie une fois au-delà des vantaux vitrés. Les reçus sont dans `local\mall8\Logs\Chrome-Physique-Paliers-Normal` et `local\mall8\Logs\Chrome-Physique-Paliers-Mixte`.

## Escalator motorisé

**Faits établis.** Les volées actuelles utilisent un maillage de 18 marches et une rampe de collision continue sur 5,60 m de longueur horizontale et 3,20 m de dénivelé. Chaque choix se déclenche sur la dalle. Le code connaît déjà les remontées, le sas, la sortie et les trois anomalies. Le [guide KONE](https://distributors.kone.com/fr/Images/planning-guide-kone-escalators-and-autowalks_tcm131-19920.pdf#page=48) décrit une vitesse nominale courante de 0,50 m/s.

**Inférence forte.** Des marches mobiles visibles et une main courante animée renforcent la cohérence si le personnage immobile avance à leur vitesse. Une bande à 0,50 m/s donnerait environ 43,4 cm/s horizontalement et 24,8 cm/s de descente. Le transport s’arrête au pied et laisse la dernière quarantaine de centimètres à franchir à pied. La marche à contre-sens peut ainsi conserver le contrôle du joueur et la décision sur la dalle.

**Inconnues critiques.** Il faut vérifier dans Unreal que le transport s’applique uniquement au contact de la volée, reste stable à faible fréquence d’images et cesse à la sortie, au saut et à la reprise. La capture depuis la dalle doit montrer le déplacement des marches, des liserés et de la surface des mains courantes avec leur cadence commune. Un seuil engagé sans pas après le transport, un déplacement sur le sol fixe ou une marche amont impossible invalide le mécanisme.

**Parcours proposé.** La [coupe](../visuels/escalator-motorise-mall8.png) et la [maquette cliquable](../maquettes/Escalator%20motoris%C3%A9%20Mall8.html) permettent d’embarquer, de se laisser porter, de remonter et de tester le seuil sur deux passages. Les [dix autres évolutions](EVOLUTIONS.md) reprennent ce travail sur les mouvements visibles, le contact et le son.

**Validation et intégration.** L a validé le mouvement, la remontée à pied et la décision sur la dalle. Le générateur a sauvegardé huit volées avec leur support de collision, leur marche instanciée et leur main courante animée. Le moteur applique la vitesse de la bande au déplacement du joueur quand il est au sol sur la pente. La sortie de la bande attend que la capsule atteigne la dalle après le peigne. Dans l’essai Unreal natif du 8 vers le 7 à 30 images/s, le joueur immobile sur la bande s’arrête à X=576,24 cm et Z=97,99 cm, sans déclencher le seuil. Le journal est disponible sous `local\mall8\Logs\mall8-motorisation-native-game.log`.

**Résultat Chrome.** La recette normale a parcouru les huit volées sans saisie jusqu’aux paliers, vérifié la marche à contre-sens et la reprise de l’entraînement sur deux orientations et rejoint la sortie. La recette mixte a validé le numéro répété, le mannequin dans la galerie, l’atrium sans fond et le retour au 8 provoqué par une erreur au 1. Les captures à caméra fixe montrent le défilement des marches et de la surface des mains courantes. Les deux reçus sont disponibles sous `local\mall8\Logs\Chrome-Motorisation-Normal-Recette` et `local\mall8\Logs\Chrome-Motorisation-Mixte`. L’exécutable WebAssembly et le niveau servis par le lanceur local correspondent aux fichiers testés.

## Caméra et galerie en service

**Faits établis.** Chrome saisit le pointeur après un clic sur le jeu puis le libère avec Échap. Le champ d’aide est vide et la page ne signale pas les refus. La recette moteur enregistre un mouvement réel en lacet et tangage depuis une position fixe. La trace mesure l’orientation commandée et la position de la capsule. Le mouvement visuel de la tête issu du personnage n’a donc pas encore été mesuré. Le comportement précis de la capture dans le navigateur intégré reste à reproduire.

**Faits établis.** Au 8, le pilier repère traverse la lisse sur environ 56 cm et une saillie comble la trémie sous sa plinthe. Les cinq piliers de la galerie droite dérivent de 17,5 à 57,5 cm par rapport aux joints des boutiques. Dans le grand atrium, les piliers sont déjà calés sur les montants, avec environ 2,65 m libres sur la coursive ouest et 2,25 m sur l’est. Au 8, leurs têtes laissent 28 cm jusqu’au plafond périphérique. Le repère 0 chevauche un montant du vestibule. Le joueur peut aussi traverser d’environ 20 cm le plan de plusieurs vitrines fermées avant de toucher leur collision.

**Inférence forte.** Des vitrines garnies et éclairées, quelques façades ouvertes et des objets disposés par usage feront lire le centre comme un lieu en service. Les images de départ utilisent une circulation calme, des boutiques lisibles, des luminaires en service et des premiers plans entretenus. Les visuels actuels accumulent des rideaux fermés et montrent peu de mobilier au-delà du verre. Le critère est de pouvoir distinguer une vitrine de prêt-à-porter, un point de service et la sortie depuis le trajet normal, tout en gardant visibles les trois indices.

**Proposition.** Afficher la demande de capture et le résultat. Prévoir le regard par glisser quand le navigateur refuse la capture. Tester un mouvement vertical de 0,7 à 1,2 cm calé sur les pas, désactivable, qui s’atténue au repos et sur la bande passive. Mesurer la vue finale et vérifier le pivot horizontal, la vue vers le fond, Échap et la reprise du regard sans saut.

**Proposition.** Reculer le repère du 8 sur la dalle vers X248,33 et Y−286. Réorienter sa plaque vers l’approche et réaligner les piliers de la rangée droite sur les joints de travée. Prolonger les têtes de l’atrium, adosser les pilastres des petits paliers et reprendre le repère du 0 en pilastre avec un corps de 30 cm entre huisserie et banc. Vérifier la lisibilité du 8 et du chiffre inférieur depuis l’axe, aligner la collision sur les vitrines fermées et éviter les entrées factices. Tester les deux coursives à pied puis rejouer les parcours normal et mixte jusqu’au parvis.

**Hypothèse.** Les stocks, bancs, bacs plantés, plan et tri peuvent rendre le lieu vivant avec une circulation calme. Le café peut servir de point de repère en retrait au rez-de-chaussée. Ajouter des visiteurs changerait la lecture du mannequin anormal et demande une décision sur leur rôle. Les modèles légers des vitrines nécessitent des matériaux de tissu, bois et acier plus détaillés aux premiers plans.

**Parcours validé.** L a autorisé l’intégration de la caméra, des raccords et du mobilier sur cette direction. [Vues de la galerie à la sortie](../visuels/galerie-en-service-mall8.png) et [maquette cliquable](../maquettes/Mall8%20-%20Galerie%20en%20service.html). Les modèles 3D d’étude, leurs dimensions et leurs licences sont sous `local\mall8\Etude-Actifs\provenance.json`.

**Essai de capture.** Sur le niveau Unreal précédent et la nouvelle commande navigateur, Chrome a essayé la prise du pointeur, Échap, le regard par glisser et un refus simulé de la capture. Les deux modes déplacent l’image du moteur. Relâcher le bouton en mode glisser stabilise le regard. Le reçu est disponible sous `local\mall8\Logs\Chrome-Galerie-Camera-Preflight`.

**Résultat en jeu.** La caméra suit le cap et le tangage du regard. Après un refus simulé de la capture sur le nouvel export, le glisser a produit 42,88° de rotation horizontale et 11,90° de rotation verticale sans déplacement du joueur. Le mouvement des pas a atteint 0,93 cm. La touche B l’a désactivé et mémorisé le réglage. La visée à l’arrêt et les trajets passifs de la bande restent stables.

**Résultat structurel.** Les deux coursives de l’atrium ont été traversées sur les axes X435 et X1715. Les vitrines et les rideaux fermés donnent la même butée physique par côté, à environ 1 mm de la limite attendue. La boutique haute a été franchie au clavier avec une montée de 19,87 cm. Le retour sur la galerie rend la hauteur initiale sans changer d’étage. Les chiffres 8, 7 et 0 sont lisibles sur les captures d’approche.

**Recette publiée.** Les parties normale et mixte atteignent le parvis. La partie mixte vérifie les trois anomalies, les demi-tours et le retour au 8 provoqué par une erreur au 1. Les quatre reçus sont sous `local\mall8\Logs\Chrome-Galerie-Service-Normal-Recette`, `Chrome-Galerie-Service-Mixte`, `Chrome-Galerie-Service-Structure` et `Chrome-Galerie-Service-Boutique-Capture`. Le moteur et la carte contrôlés sont servis sur le lien de jeu. Le lanceur Mall8 ouvre la 3D.

## Continuité du bâtiment et qualité visuelle

**Faits établis.** La version jouable comporte les étages 8 à 0, huit descentes possibles, trois anomalies, une sortie sur le parvis et une reprise au 8 après une erreur. La première volée, le noyau des volées suivantes et la grande cour sont des volumes distincts reliés par des coursives. La recette normale marche environ 16 m et négocie quatre virages entre le pied du 8 et le nez de la volée du 7. Le joueur arrive face à une vitrine et à un rideau. Après les volées suivantes, le prochain escalator est à environ 94° du regard initial. La recette atteint la sortie sans rejoindre la zone du grand atrium, situé au-delà de Y2110. À l’inverse, la vérification de son anomalie fait un détour d’environ 36 m depuis le départ du 8. Dans le parcours mixte, les premiers raccords de sas conservent le regard et avancent d’un étage. Ils déplacent aussi le joueur d’environ 15 à 17 m latéralement.

**Inférence forte.** Le problème est d’abord la lecture du bâtiment. *The Exit 8* s’appuie sur un passage souterrain identifiable. *Platform 8* utilise la répétition de l’intérieur d’un train. Dans ces deux cadres, la routine expose les repères avant que le joueur interprète un écart. Dans Mall8, l’indice d’atrium et la sortie appartiennent visuellement à des zones différentes, et les transitions demandent des virages que la géométrie annonce mal. Des textures plus fines amélioreraient la matière sans rendre ces itinéraires intuitifs. [The Exit 8 sur Steam](https://store.steampowered.com/app/2653790/The_Exit_8/) · [Platform 8 sur Steam](https://store.steampowered.com/app/2903560/Platform_8/)

**Hypothèse à vérifier.** Réunir les boutiques, les deux volées publiques et le balcon autour du même atrium. Décaler les volées de 3,80 m dans leur axe pour que l’entrée de la suivante soit à environ 39° du cap de descente, depuis la dalle d’arrivée du schéma. Les simples volées côte à côte plaçaient cette entrée en arrière du regard et ont été écartées. Un escalier de service continu, emprunté en descente après un demi-tour, rejoint la même galerie inférieure. Le parcours ordinaire conserve les règles de choix. Le rez-de-chaussée relie la galerie du bassin au vestibule et au parvis. Une correction limitée des ouvertures et de la signalétique est moins coûteuse. Elle laisse les trois volumes distincts et les détours nécessaires pour voir l’atrium.

**Inconnues critiques.** Tester d’abord 8→7→6 avec les yeux du joueur. Les deux volées doivent se comprendre en arrivant, la vitrine et le balcon doivent s’inspecter sans quitter ce palier, et les deux choix doivent déboucher au bon étage par une circulation explicable. Faire essayer le tracé à un joueur sans itinéraire dicté. Pour le rendu, comparer départ, mi-volée, arrivée et vestibule à caméra et preset WebGPU identiques. Les spots locaux actuels éclairent sans ombre et une partie des reflets et du fond est ajoutée en émissif. Vérifier de petits groupes de luminaires, des ombres de contact cohérentes et des reflets qui suivent les sources avant d’étendre le traitement.

**Parcours à valider.** [Plan comparatif](../visuels/plan-mall8-continuite.png) et [maquette cliquable du 8 à la sortie](../maquettes/Mall8%20-%20Un%20seul%20atrium.html). La refonte change les emplacements des volées et du vestibule. L’escalier de service continu remplace le raccord qui déplaçait le joueur entre deux sas.

## Étage maître · découverte pour la maquette du 10 décembre 2026

**Besoin.** Lors de sa première partie, le joueur apprend ce que la galerie présente normalement, inspecte le même lieu dans les deux sens et choisit une issue sans engager son verdict par inadvertance. La maquette doit permettre à L d’essayer et de valider ce parcours et ses composants avant la construction de l’étage maître. L’audit du 9 décembre a distingué le parcours Web déjà jouable, la travée Windows V9 et les preuves de logique séparées. [Audit, critères L2-01 à L2-04](AUDIT-CAHIER-20261209.md)

**Faits établis.** Le cahier V1 p. 3–4, 7–8 et 14 et le prompt de réalisation fixent un repérage normal au +8, une galerie d’environ 40 m sur 5 m et six repères. Les commerces sont à gauche à l’aller, l’atrium à droite, le sas derrière et la volée au fond. Les départs, retours et demi-tours restent libres avant engagement. Au +8 le petit panneau du bas indique 7 en normal et 8 dans A01. Le grand pilier indique toujours le niveau courant. Une erreur ramène au +8 évalué et le bon choix au +1 ouvre le parcours du RDC à la rue. La décision du 3 décembre retient un tirage sans paquet, une série de trois identiques au plus et un sac des six identifiants. Le 4 décembre, L a validé le parcours et les composants de la reprise des dix premiers mètres. La V9 établit la lisibilité du 8, du plan et du 7 avant la volée, avec retour sur la dalle. L’étage maître fait l’objet du présent G2. Le test du cœur dans une copie Unreal couvre le verdict et la reprise jusqu’au RDC logique. [Cahier V1](../local/cahier/MALL8_Cahier_de_production.pdf) · [Plan source](../visuels/production-plan-maitre.png) · [Décision](../coeur/DISCOVERY.md) · [Mandat de la travée](../local/mall8/Logs/Production-Lot1-v9/Controle/mandat-travee.md) · [Revue V9](../local/mall8/Logs/Production-Lot1-v9/Controle/revue.md) · [Test du cœur](../local/dossiers/audit-cahier-20261209/integration-resultat.md)

**Inférence forte.** Répéter une galerie avec des repères aux mêmes positions réduit l’effort d’orientation et rend un changement attribuable à l’indice. Des zones d’observation avant les seuils laissent décider après avoir regardé. Le résultat attendu est que le joueur décrive l’indice et retrouve l’issue correcte en parcourant la galerie à l’aller ou au retour. Comparer les visites avec une caméra, des libellés, des indices et des commandes identiques pour isoler l’effet du tracé.

**Hypothèse concurrente étayée par le Web.** Le nombre de volumes explique peut-être moins les erreurs que la distance entre l’indice et l’itinéraire ordinaire, et la difficulté à anticiper le prochain repère. Le Web atteint le parvis en parties normale et mixte malgré plusieurs volumes. La recette relève environ 16 m et quatre virages entre les deux premières volées, puis une prochaine volée à environ 94° du regard initial. Elle peut réussir sans voir le grand atrium, alors que son anomalie demande un détour d’environ 36 m. Le raccord de sas conserve le regard mais déplace la capsule d’environ 15 à 17 m latéralement. Une circulation autour d’un atrium continu, avec l’indice visible sur le chemin et l’arrivée orientée vers le repère suivant, pourrait restaurer la lecture tout en gardant des volumes différents. À distinguer d’un simple défaut de libellés ou de contraste en conservant la même signalétique dans l’essai. [Constats du parcours Web](#continuité-du-bâtiment-et-qualité-visuelle) · [Parcours Web normal](../local/mall8/Logs/Chrome-Galerie-Service-Normal-Recette/run.json) · [Parcours Web mixte](../local/mall8/Logs/Chrome-Galerie-Service-Mixte/run.json)

**Hypothèses de tracé à valider.** La plaque de fin de repérage et le petit numéro sont visibles depuis le haut, avant la première marche. Au retour, le sas est identifiable depuis l’axe et s’arme quand le joueur a quitté sa zone d’arrivée. La galerie garde la même orientation apparente jusqu’à ce qu’un virage opaque de service ou le passage sous la dalle masque le changement d’instance. Les distances exactes et les lignes de vue se vérifient en volume à hauteur d’œil. La maquette peut faire essayer les choix et les retours avec des changements de vue simulés.

**Critères de réouverture et inconnues critiques.** Dans un essai à froid, partir du +8 témoin, rejouer +8 normal et +8 A01, trouver la fontaine sur le trajet et repérer le petit numéro depuis la dalle. Si l’indice exige la première marche ou un détour, si un demi-tour en galerie compte comme un verdict, si une issue ne se retrouve qu’avec l’aide du testeur ou si un regard en arrière dévoile le raccord, rouvrir le point de tracé ou d’interaction concerné. Sur les deux tracés à commandes et vues comparables, relever la reformulation de la règle, l’indice cité, les hésitations, les détours et les engagements involontaires. Si un atrium continu avec indice sur le trajet donne autant de décisions justifiées avec aussi peu de détours et sans engagement involontaire, l’avantage causal attribué à la galerie unique est à revoir avec L. L’étage réel garde à éprouver collisions, ligne de vue, continuité du son et restitution des acteurs. [Transmission du parcours](../local/dossiers/travee-v9-et-maquette-20261210/parcours.md)

## Transitions entre les visites · retour sur R1

**Établi.** L indique qu’il manque une transition qui mène au nouveau couloir. Le déclencheur du verdict R1 arrête la capsule, applique un fondu et replace le joueur à l’entrée. La contre-revue du visuel montre aussi une paroi implantée dans la volée. La capsule peut la traverser, alors que le joueur ne voit ni la descente ni le petit numéro depuis la dalle. [Capture R1](../local/mall8/Cache/ProductionDemo/QA/Jeu-Walk-20261210-110757720/03-visite-evaluee.png)

**Inférence forte.** Le fondu et le replacement suppriment la marche intermédiaire dans les deux issues. L’occultation du petit panneau est un défaut distinct de géométrie. Le périmètre approuvé prévoit un virage opaque du sas et un passage sous dalle pour prolonger la marche et masquer le raccord. [Parcours validé](../local/dossiers/travee-v9-et-maquette-20261210/parcours.md)

**Hypothèse à éprouver.** Le joueur comprend la liaison s’il peut sortir du virage à pied, garder ses commandes et repérer l’ouverture de la galerie suivante. Rejouer les deux passages en vue subjective, puis comparer une capture à hauteur d’œil depuis la dalle au témoin V9. Le raccord reste une hypothèse tant qu’on n’a pas éprouvé l’arrêt, la marche arrière et le regard décentré, ainsi que l’arrivée au RDC. [Périmètre et critères R2](../local/dossiers/transitions-r2-20261210/contrat.md)

## Volée · retour visuel sur R2

**Établi.** La capture de L correspond à la vue R2 avant la première marche. Le pignon déporté libère le `7`. Le plafond et les bords de galerie s’arrêtent au nez, de sorte que le joueur voit le dessus du couloir inférieur et le fond noir de la scène. L’éclairage et l’exposition reprennent les réglages V9. [Vue R2](../local/mall8/Cache/ProductionDemo/QA-R2/Jeu-Walk-20261210-135437121/02-petit-numero.png) · [Vue V9](../local/mall8/Logs/Production-Lot1-v9/Recette/v9-entrees-20261204-205620476/02-palier.png)

**Inférence forte.** Le problème est l’enveloppe manquante dans la zone visible. Fermer le volume au-dessus et autour de la trémie avec les composants existants, en conservant la vue vers le petit numéro. Vérifier la dalle, la volée et le palier bas sur les mêmes poses. Une nouvelle occultation du panneau, une limite du monde exposée ou une collision sur l’itinéraire réfute la correction. [Périmètre R3](../local/dossiers/enveloppe-r3-20261210/contrat.md)
