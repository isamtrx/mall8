<!--
Sync Impact Report
Version : 1.0.0 → 1.1.0 (2026-12-20). Principe I : specs/ rédige désormais les exigences du cahier.
Flux de travail : crochets de l'extension asef. Première rédaction : gabarit vide → 1.0.0.
Principes : I à VI, tirés d'AGENTS.md, de SCOPE.md et des règles communes. Aucune règle nouvelle.
Sections ajoutées : Contraintes du projet ; Flux de travail et portes.
Sections supprimées : aucune.
Gabarits de .specify/templates : non modifiés.
En attente : rien. Ratifiée 1.1.0 par L le 2026-12-20 (1.0.0 le même jour).
-->

# Mall8 Constitution

Cette constitution résume pour Spec Kit les règles déjà en vigueur. Elle n'en crée pas. En cas
d'écart, les consignes de L, les règles communes et `AGENTS.md` l'emportent.

## Core Principles

### I. Une seule source par information

`SCOPE.md` porte les identifiants et l'état des exigences, `specs/<lot>/spec.md` leur rédaction
détaillée, `tasks.md` le découpage, `SUIVI.md` le lot actif et la prochaine action, `VALIDATION.md` les preuves, `docs/DECISIONS.md` les décisions, `docs/ARCHITECTURE.md` la
structure, `docs/DISCOVERY.md` le modèle causal. Chaque exigence sous `specs/` MUST citer un
identifiant de `SCOPE.md` et MUST NOT en recopier l'état.

### II. Découverte et accord avant le développement

Toute nouvelle conception MUST partir de `docs/DISCOVERY.md`. Un parcours ou un composant qui sort
de l'accord du 10 décembre MUST être montré à L (image, puis maquette navigable) et accepté avant
tout code. Une spécification, un plan ou une liste de tâches ne vaut jamais accord.

### III. Invariants du jeu

- Tirage : sans paquet, trois visites identiques au plus de suite, sac des six anomalies sans
  répétition (décision de L du 3 décembre, qui remplace la règle 4/4 du cahier).
- Sauvegarde : format V2, lecture V1 conservée. Changer le format MUST préciser la migration et le
  retour arrière.
- Un verdict au plus par visite, jugé sur ce que la scène a réellement présenté.

### IV. Source unique et vérifiable du cœur

Le C++ commun vit sous `local\mall8\Escalator\Source\Mall8Escalator\mall8`, sans dépendance Unreal.
Toute évolution MUST passer `coeur\build.ps1`. Un défaut reproductible MUST être montré avant sa
correction, puis rejoué.

### V. Preuves honnêtes

Une preuve vaut pour la version qu'elle a essayée. Prêt à essayer, accepté par L et publié MUST
rester distincts. Un test réussi ne vaut ni accord ni acceptation. Une vérification absente reste
ouverte.

### VI. Données, paquets et droits préservés

Les paquets historiques, profils de joueurs, preuves et licences MUST être conservés. La recette
MUST employer un profil isolé. Aucun paquet de secours n'est choisi en silence. Aucune
publication ni dépense sans accord de L.

## Contraintes du projet

- Unreal 5.9, MSVC 14.44.35230, SDK Windows 10.0.26100.0, x64. Démo Windows lancée en un clic.
- Le projet Unreal n'est pas sous Git : copier les fichiers concernés avant de les modifier.
- Fabrication : 0,9 Gio physique et 4 Gio engageables pour la démo, 6 Go pour `brancher.ps1`. Un
  seul outil lourd à la fois.

## Flux de travail et portes

1. Vérifier les processus actifs et les derniers fichiers modifiés. Un auteur par chemin.
2. Ne jamais fermer un jeu ou une fabrication lancés par quelqu'un d'autre.
3. Suivre les portes G0 à G7 de `local\referentiel\PROCEDURE.md`.
4. À la clôture d'un lot, actualiser `SUIVI.md` et `VALIDATION.md` avec la preuve et ses limites.

`$speckit-implement` MUST s'arrêter si l'accord requis au principe II manque ou si une fabrication
est en cours sur les chemins visés. Les crochets de l'extension `asef` exécutent
`outils/verifier_speckit_asef.py` ; un code différent de 0 ferme la porte.

## Governance

Amender ce fichier demande de modifier d'abord la source de la règle (`AGENTS.md`, décision de L
ou règle commune), puis de reporter ici. Version : MAJOR si un principe est retiré ou redéfini,
MINOR s'il est ajouté ou élargi, PATCH pour une précision. Chaque `$speckit-plan` MUST vérifier les
principes I à VI et consigner tout écart avec son motif.

**Version**: 1.1.0 | **Ratified**: 2026-12-20 | **Last Amended**: 2026-12-20
