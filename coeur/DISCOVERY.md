# MALL8 · cœur de partie — découverte

Ce document couvre uniquement la logique écrite dans `coeur/`. La découverte du jeu reste dans
`../docs/DISCOVERY.md`, que ce lot ne modifie pas.

## Problème réel

Le joueur accepte de perdre sa montée de huit étages s'il pense avoir mal regardé. Il ne
l'accepte pas si le jeu a compté un seuil à sa place, rejoué un verdict, changé le tirage au
rechargement ou laissé traîner l'anomalie précédente. Le cœur existe pour rendre ces quatre
fautes impossibles et vérifiables sans ouvrir l'éditeur.

## Faits établis (3 décembre 2026)

- Cahier : `local\cahier\MALL8_Cahier_de_production.pdf`, 14 pages, et le prompt de réalisation.
- Le projet `local\mall8\Escalator` (UE 5.9) a sa propre logique dans `Mall8GameMode` : un tirage
  par étage fait au début de partie avec `FRandomStream`, quatre issues, dont trois anomalies.
- Codex compilait ce projet pendant l'écriture de ce lot. L a choisi : le cœur se construit à part.
- Le poste de développement n'a qu'une carte graphique intégrée. La machine de recette du cahier a une RTX 3060.

## Hypothèses

- Un module C++17 sans dépendance Unreal se recopie dans le module de jeu sans réécriture.
  Non vérifié tant qu'aucune compilation UBT ne l'a inclus.
- Un seuil testé sur le centre de la capsule, avec armement par distance, suffit à protéger le sas.
  À confirmer sur la géométrie réelle du passage.

## Inconnues critiques

- Le plan retenu par la travée en cours : un étage maître de 40 m (cahier) ou les volumes du niveau
  actuel. Il décide de la place des ancrages et des seuils.
- La restauration réelle des acteurs, lumières et sons dans Unreal. Un décor simulé ne la prouve pas.

## Élément falsifiant examiné

Le cahier demandait des paquets de quatre visites normales et quatre anormales, avec au plus deux
visites identiques de suite. Un joueur qui connaît cette règle déduit une partie des réponses sans
regarder : 6,5 % de sorties par tentative contre 0,39 % à pile ou face, réponse certaine sur 39 %
des visites.

**Décision de L (3 décembre 2026) : sans paquet, série de trois au plus.** Elle remplace la règle
du cahier. Le sac des anomalies est conservé.

## Critère de vérification

`build.ps1` valide les six fiches, compile en `/W4 /WX`, puis joue 1 000 graines : victoire,
erreur à chaque niveau, double franchissement, rechargement, écriture interrompue, ordre de
restauration après A01 à A06.

## Résultat établi (3 décembre 2026)

567 439 assertions, aucun échec, sur un décor simulé, avec la règle retenue. Un joueur aveugle qui
la connaît sort 1,0 % des tentatives et connaît la réponse sur 14 % des visites. Tableau des
variantes dans `README.md`.
**Inconnue critique** : des joueurs réels remarquent-ils la série maximale pendant une partie de 10
à 15 minutes, et une partie déséquilibrée (par exemple six normales sur huit) leur paraît-elle
juste ?
