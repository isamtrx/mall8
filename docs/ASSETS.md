# Assets de la scène Unreal

Les sources utilisées par la scène se trouvent dans `local\mall8\Escalator\SourceArt`. Les dénominations correspondent aux dossiers d’import. Les cartes de couleur sont lues en sRGB. Les normales DirectX et les cartes de rugosité sont importées en linéaire.

| Asset | Usage dans la scène | Source et licence |
|---|---|---|
| Marble 01, 2K | Pierre beige satinée des galeries et de l’atrium. Couleur, normales et rugosité, avec une trame de joints droits à 74 cm calculée dans le matériau. | [Poly Haven, CC0](https://polyhaven.com/a/marble_01) |
| Square Floor Patern 01, import en 1K | Pavage gris du parvis, du trottoir et de leurs prolongements. Les cartes sources sont en 2K. | [Poly Haven, CC0](https://polyhaven.com/a/square_floor_patern_01) |
| Beige Wall 001, 2K | Enduit des murs et piliers. | [Poly Haven, CC0](https://polyhaven.com/a/beige_wall_001) |
| Metal 011, 1K | Inox brossé de l’escalator et des garde-corps. | [ambientCG, CC0](https://ambientcg.com/a/Metal011) |
| Subway Entrance, HDR 1K | Échantillonnage de l’ambiance dans les reflets du métal et du verre. | [Poly Haven, CC0](https://polyhaven.com/a/subway_entrance) |
| Potted Plant 01, 1K | Plante optimisée à 22 802 triangles, utilisée aux deux paliers. | [Poly Haven, CC0](https://polyhaven.com/a/potted_plant_01) |
| Full Form Mannequin | Coque ivoire transformée en trois mannequins habillés, en volume dans les vitrines. | [3D Assets, CC0](https://3dassets.dev/assets/clothing-rail-and-wardrobe-mannequin-full-form-e937795f) |
| Mannequins R10, trois modèles | Vitrines depuis R10, à la place des précédents. Corps et vêtements entièrement modélisés pour Mall8, tombé du tissu simulé dans Blender. | Création Mall8, aucun maillage tiers |

L’escalator est modélisé pour Mall8. Les maillages du verre, de l’inox et du caoutchouc suivent les volées. Le maillage d’une marche rainurée en volume avec ses liserés jaunes est instancié 19 fois par volée. Les marches défilent à 0,50 m/s puis disparaissent sous les peignes fixes. Sur les mains courantes, le motif du caoutchouc défile à la même vitesse grâce à des UV qui mesurent la distance le long de la courbe. Une pente de collision continue porte le joueur sous les marches mobiles. Des protections latérales épousent le verre jusqu’aux paliers.

Les générateurs Blender de l’escalator, de la plante et des mannequins habillés sont dans `local\mall8\Escalator\Tools`. Les têtes lisses et les vêtements sont modélisés pour Mall8. Le modèle de mannequin d’origine, son empreinte SHA-256 et la provenance des pièces sont sous `SourceArt\Models\Mannequins`.

Le vestibule, ses vantaux vitrés, le tapis de seuil, les vitrines éclairées et les volumes de la rue sont construits dans local\mall8\Escalator\Tools\Mall8Exit.py. Le rendu utilise l’éclairage temps réel WebGPU et des reflets calculés à l’altitude du palier. Le concept visuel de la sortie est référencé dans DISCOVERY.md.

Six maillages de mobilier sont répartis sur dix emplacements. L’étalage habille la boutique ouverte du 8 et deux vitrines d’atrium. Les bancs, les plans, la borne de tri et le chariot d’entretien occupent des retraits. Le comptoir café est éclairé au fond du rez-de-chaussée. Le tissu et le placage de bois ont des textures PBR dédiées. [Sources, licences et fabrication](../local/mall8/Escalator/SourceArt/Models/Decor/PROVENANCE.md)

## Ressources de la travée de production Windows

| Ressource | Provenance, version et conditions | Intégration et preuve |
| --- | --- | --- |
| Dallage `Tiles040` | ambientCG, 2K JPG, CC0 1.0, crédit facultatif. [Source](https://ambientcg.com/view?id=Tiles040) | Cartes couleur, normale DirectX et rugosité dans `SourceArt/PBR/Tiles040`. Reprise à la dalle de 60 cm, couleur ajustée et normales atténuées dans le matériau UE. |
| Enduit, métal, banc, plantes et silhouettes | Ressources du registre ci-dessus. Sources et provenance dans `SourceArt`. | Enduit et inox remis à l’échelle. Le banc et les vêtements ont leur propre matière. Les trois mannequins habillés sont des volumes placés dans la vitrine. |
| Signalétique, cadre de vitrine, balustrades, plafond et bassin | Création Mall8 dans `Tools/CreateMall8Lot1.py`. | Modules éditables dans la carte de la travée. Le vert des caissons et les chiffres servent de repères du parcours. |
| Moteur, ventilation et pas | Synthèse originale, WAV mono 48 kHz, PCM 16 bits. | `SourceArt/Audio/Production`, recettes, empreintes et contrôle des raccords dans `QA_Audio.json`. Moteur et ventilation localisés dans la carte. |

Composition exacte de l’import `Tiles040_2K-JPG` (SHA-256).

```text
E3F383C750A78B2C878AFD3B2D22D9F2743540B1DD473CC5A4DF67A7E182A78B  Tiles040_2K-JPG_Color.jpg
643C8560536F4BB3A29C7BAA83281D3C3191EB7E9D02CEA136119A4A1297969D  Tiles040_2K-JPG_NormalDX.jpg
4A22E3686508356E26F64EE48AC4D1650062FEE26C05279455E2C6135EB790F0  Tiles040_2K-JPG_Roughness.jpg
```

Les packs commerciaux proposés dans le cahier ont été évalués sur leurs fiches publiques. Aucun fichier de ces packs ni des prises Freesound n’entre dans la travée. Les photos du cahier restent des références de direction visuelle.

## Ressources propres à la démo Windows

La galerie reprend les matériaux, les meubles, les mannequins et la volée de Mall8. Le script de scène construit les vitrines supplémentaires, le rideau mobile, les balcons prolongés, la caisse et le maillage du ticket. Il synthétise aussi le carillon, les trois impulsions du rideau et le moteur de l’imprimante. L’annonce emploie la voix française Microsoft Hortense installée sur le poste de fabrication. Ces quatre sources sont placées dans la carte et déclenchées en jeu. La réutilisation de la voix hors de cette démo locale reste à instruire. [Générateur de la scène](../local/mall8/Escalator/Tools/CreateMall8Demo.py)

## Inventaire du contenu cuit dans le paquet (22 décembre)

Relevé dans `Manifest_UFSFiles_Win64.txt` de `Demo-R4`. R5 et R6 gardent la même liste. R7 y ajoute les huit bruits de pas et remplace `M_Mall8Lot1_Terrazzo` et ses trois textures par `M_Mall8Demo_Floor` et ses trois textures 4K. Ce relevé couvre les droits d'usage local ; il ne vaut pas autorisation de diffuser.

| Contenu du paquet | Origine | Conditions |
| --- | --- | --- |
| `Mall8/Demo/Mall8Demo`, `Demo/Geometry/TicketLong`, `Demo/Audio/Chime`, `Curtain`, `Ticket` | Création Mall8, `CreateMall8Demo.py` | Aucune |
| `Demo/Audio/Announce` | Voix Microsoft Hortense du poste de fabrication | **Droits de redistribution non établis.** R7 publiée le 24 décembre par décision de L, averti ([DECISIONS](DECISIONS.md)). À remplacer ou faire autoriser |
| `Production/Audio` (moteur, ventilation), `Demo/Audio/Pas_*` depuis R7 | Synthèse originale | Aucune |
| `Meshes/SM_Mall8Escalator_*`, matériaux `M_Mall8Lot1_*`, `M_*` de la sortie | Création Mall8 | Aucune |
| `Meshes/Mall8_BlouseSkirt`, `ShirtTrousers`, `SleevelessDress` | Coque Full Form Mannequin et vêtements Mall8 | CC0 |
| `Meshes/SM_Mall8Deco_*`, `Textures/T_M_Mall8Deco_*` | Voir la provenance du décor ci-dessus | Selon ce registre |
| `Meshes/SM_Mall8Plant`, `T_FoliageScan` | Poly Haven, Potted Plant 01 | CC0 |
| `T_Mall8Lot1_Tiles040_*` (jusqu'à R6), `T_Mall8Demo_Tiles040_*` (R7), `T_Mall8Lot1_Steel_*` | ambientCG | CC0 |
| `T_CalcaireFinition_*`, `T_Enduit_*`, `T_Mall8Lot1_Plaster_*`, `T_PavesParvis_*`, `T_RefletsInterieurs` | Poly Haven | CC0 |
| `Characters/Mannequins`, `FirstPerson`, `Input` (47 entrées) | Modèle Première personne d'Unreal Engine | Licence Unreal Engine d'Epic. À citer en cas de diffusion |
| Moteur et bibliothèques (`Engine/…`) | Epic Games et tiers, `NOTICES.txt` du paquet | Licence Unreal Engine |

`NOTICES.txt` ne cite que FreeType. Avant une diffusion : remplacer ou faire autoriser la voix, compléter les mentions, vérifier la licence Unreal.

## Densités et signalétique de la démo (relevé du 22 décembre)

Densité = pixels de la source importée ÷ longueur couverte, lue dans `CreateMall8Lot1.py`. Cible du cahier, à ajuster : 512 px/m pour l'architecture, 1 024 px/m pour les objets proches.

| Surface | Source | Longueur couverte | Densité | Cible |
| --- | --- | --- | --- | --- |
| Sol de la galerie, depuis R7 | Tiles040, 4 096 px | 4,80 m | 853 px/m | 512, atteinte (427 px/m jusqu'à R6) |
| Murs et enduit | beige_wall_001, 2 048 px | 2,40 m | 853 px/m | 512, atteinte |
| Chants de dalle | beige_wall_001, 2 048 px | 2,10 m | 975 px/m | 512, atteinte |
| Pilier du 8 | beige_wall_001, 2 048 px | 2,83 × 2,60 m | 724 à 788 px/m | 512, atteinte |
| Inox des garde-corps | Metal011, 1 024 px | 0,65 × 1,45 m | 1 575 × 706 px/m | 1 024, atteinte dans un sens |

Plafond, rideaux, main courante, eau et peintures sont calculés dans le matériau, sans image. La dalle de 60 cm du cahier est obtenue par huit carreaux sur 4,80 m.

**Signalétique.** Les 30 textes de la carte emploient `RobotoDistanceField`, police à champ de distance du moteur. Les panneaux sont des volumes de `CreateMall8Demo.py`. Il n'existe aucun fichier vectoriel (SVG) source ni pictogramme dans `SourceArt` : le texte et sa taille dans le script font foi. Capitale de DESCENTE et SORTIE : environ 18 cm, soit 19 px à 10 m en 1080p.

**Main courante.** Le motif avance à 0,50 m/s dans `Mall8Materials.py`, comme les marches (`BeltSpeed = 50` cm/s dans `Mall8EscalatorBelt.cpp`).

**Sons placés.** Moteur (boucle de 11,5 s), six ventilations (boucle de 16 s), rideau (1,5 s), annonce (7,0 s), ticket (4,0 s), carillon (0,9 s). Sources de production en 48 kHz, 16 bits, mono. Depuis R7, les huit bruits de pas de `SourceArt/Audio/Production` sont joués par `Mall8DemoMode.cpp` : quatre sur dalle, quatre sur l'escalator.
