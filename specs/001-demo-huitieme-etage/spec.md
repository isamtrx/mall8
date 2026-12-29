# Feature Specification: MALL8, le huitième étage (démo Windows)

**Feature Branch**: `001-demo-huitieme-etage`

**Created**: 2026-12-20

**Status**: Draft. Décrit un travail en grande partie réalisé ; ne vaut ni accord ni acceptation.

**Input**: Cahier de production V1 `local\cahier\MALL8_Cahier_de_production.pdf` (14 pages, SHA-256 `33a7226755cadf61bfc459c0b639eb04171bd7ada779435a25019516d3e7b979`), [prompt de réalisation](../../local/dossiers/audit-cahier-20261209/prompt-realisation-original.txt) et décisions de L ([registre](../../docs/DECISIONS.md)). Une décision postérieure au cahier l'emporte.

Chaque exigence cite entre crochets les identifiants de [SCOPE.md](../../SCOPE.md), qui porte leur état. L'état n'est pas répété ici.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Faire une partie complète du +8 à la rue (Priority: P1)

Le joueur découvre la galerie lors d'une visite témoin, puis enchaîne des visites où il descend si tout est normal ou revient par le service si quelque chose a changé, jusqu'à la rue.

**Why this priority**: c'est la boucle du jeu ; sans elle rien d'autre ne s'éprouve.

**Independent Test**: depuis le lanceur, faire le repérage, prendre huit bonnes décisions, atteindre la rue ; fermer et rouvrir en cours de route.

**Acceptance Scenarios**:

1. **Given** la première arrivée au +8, **When** le joueur franchit la plaque « Fin du repérage », **Then** le fondu « Début de la ronde · étage 8 » lance la première visite évaluée.
2. **Given** une visite normale, **When** il franchit le seuil de descente, **Then** il gagne un étage.
3. **Given** une visite avec anomalie, **When** il franchit le seuil de retour, **Then** il gagne un étage.
4. **Given** n'importe quelle visite évaluée, **When** il prend l'autre issue, **Then** il revient au +8 évalué, avec grand 8 et carillon.
5. **Given** le +1, **When** le choix est juste, **Then** il entre au RDC, les portes s'ouvrent sur la rue, générique.

### User Story 2 - Apprendre un lieu crédible (Priority: P1)

Le joueur croit que le centre pourrait rouvrir demain matin, mémorise six repères et les retrouve à l'aller comme au retour.

**Why this priority**: un écart ne se remarque que dans un lieu appris et stable ; L a rejeté un rendu dès la première vue.

**Independent Test**: comparer le départ à l'image de référence, puis marcher le long de la vitrine, se retourner, revenir.

**Acceptance Scenarios**:

1. **Given** le départ, **When** le joueur regarde devant lui, **Then** il voit le grand 8, le banc, SORTIE ↓, les boutiques à gauche, l'escalator devant, le garde-corps et l'atrium à droite.
2. **Given** le trajet du sas à l'escalator, **When** il le parcourt, **Then** pilier, banc, vitrine, rideau, fontaine et palier inférieur sont lisibles.
3. **Given** un demi-tour, **When** il regarde en arrière, **Then** aucun reflet, fantôme ou changement de décor ne ressemble à un indice.

### User Story 3 - Juger des anomalies observables (Priority: P2)

Chaque anomalie se comprend depuis le trajet habituel et laisse une preuve durable avant le dernier point de décision.

**Why this priority**: une anomalie invisible ou fugace rend le verdict injuste.

**Independent Test**: forcer chaque anomalie, la filmer depuis la même caméra qu'une visite normale, puis refaire une visite normale.

**Acceptance Scenarios**:

1. **Given** A01 à A06, **When** le joueur était tourné ailleurs ou joue en muet, **Then** l'indice reste observable.
2. **Given** la visite qui suit une anomalie, **When** elle est présentée, **Then** objets, lumières, sons, collisions et temporisations sont rétablis.
3. **Given** une ressource absente avant présentation, **When** la visite s'ouvre, **Then** elle est normale, journalisée et jugée comme telle.

### User Story 4 - Jouer à sa façon (Priority: P2)

Le joueur règle commandes, vue, son, confort et sous-titres, et les retrouve.

**Why this priority**: sans réglages, l'inconfort fausse le jugement du jeu.

**Independent Test**: changer chaque réglage, relancer, comparer.

**Acceptance Scenarios**:

1. **Given** les réglages modifiés, **When** le jeu est relancé, **Then** ils sont conservés, indépendamment de la partie.
2. **Given** le volume nul et les sous-titres actifs, **When** une visite est jouée, **Then** les sons porteurs de sens sont décrits et le verdict reste décidable.

### User Story 5 - Recevoir une démo dont la qualité est prouvée (Priority: P3)

L reçoit un paquet autonome, ses sources, ses preuves et la liste des écarts.

**Why this priority**: la parité visée avec les références se juge sur un exécutable, des images en mouvement et des joueurs.

**Independent Test**: installer le paquet sur un second PC, jouer du menu à la rue, rapprocher chaque critère d'une preuve.

**Acceptance Scenarios**:

1. **Given** le paquet, **When** il est ouvert sur un second PC, **Then** la partie va du menu à la rue.
2. **Given** un critère sans preuve, **When** le bilan est remis, **Then** il est marqué « à vérifier » avec la manipulation et le matériel nécessaires.

### Edge Cases

- Sortir du sas ou y apparaître ne valide rien.
- Marche arrière, rebond de collision ou double événement : un seul verdict par visite.
- Regarder derrière soi à la descente ne valide rien ni ne révèle le raccord.
- Fermeture après le verdict et avant le raccord : reprise sur la destination confirmée.
- Écriture interrompue : le dernier enregistrement intègre reste lisible.
- Sauvegarde d'une version plus récente : refusée sans être écrasée.
- Au +1, le témoin annonce RDC et A01 annonce 1.
- Erreur depuis le +8 : visible et audible même si le chiffre ne change pas.

## Requirements *(mandatory)*

### Functional Requirements

**Lieu et rendu**

- **FR-001** [L1-01]: Le départ DOIT reprendre l'implantation de l'image de départ (pilier clair au grand 8 vert sombre, banc à lattes, panneau suspendu SORTIE ↓, boutiques fermées à gauche, escalator devant, garde-corps vitré et atrium à droite, fontaine au fond), dans un centre entretenu juste après la fermeture, hors fêtes.
- **FR-002** [L1-02]: La travée de référence DOIT respecter environ 10 m, module de 4 m, largeur utile 5 m, hauteur libre 3,2 m, caméra à 1,65 m (1,30 m dans le jeu à partir de R9, décision de L du 29 décembre), 2 à 3 m de profondeur derrière la vitre, garde-corps épais et fixé, quatre travées jointes sans jour.
- **FR-003** [L1-02]: L'escalator DOIT avoir marches, main courante synchronisée, peigne et joues ; le joueur DOIT se déplacer sur une rampe continue ; la silhouette lointaine ne DOIT pas produire de moiré.
- **FR-004** [L1-03]: Le sol (dalle de départ de 60 × 60 cm), les pivots (grille de 10 cm), les cartes de texture et les densités (512 px/m architecture, 1 024 px/m objets proches, à ajuster) DOIVENT suivre la chaîne source, export, matériau.
- **FR-005** [L1-03]: Chiffres, SORTIE ↓, pictogrammes et enseignes fictives DOIVENT être vectoriels à la source ; la flèche DOIT se lire à 10 m et le palier bas depuis le haut.
- **FR-006** [L1-04]: L'éclairage DOIT distinguer galerie neutre, boutiques plus chaudes, atrium plus froid avec fontaine visible ; l'exposition réglée au départ DOIT rester bornée aux demi-tours ; le marquage d'usure reste constant d'une visite à l'autre.
- **FR-007** [L1-05]: Le son DOIT comporter ventilation continue sans raccord audible sur 60 s, moteur localisé perçu avant d'être vu et permuté au demi-tour, atténuation par la porte du sas, pas différenciés dalle et peigne sans répétition immédiate, réverbérations galerie, vide et sas.

**Parcours et règles**

- **FR-008** [L2-01]: Un seul étage maître d'environ 40 m DOIT réunir sas et pilier (0 à 8 m), vitrine aux trois silhouettes et rideau, point de lecture de l'atrium et palier d'observation avant la première marche (jusqu'à 40 m), avec les mêmes axes à l'aller et au retour.
- **FR-009** [L2-02]: La consigne DOIT être affichée dans le monde (« Mémorisez cette galerie. Si tout est normal, descendez. Si quelque chose a changé, revenez par la porte de service. »), avec pictogramme de descente à l'escalator et aucun compteur permanent.
- **FR-010** [L2-02]: La visite témoin DOIT être garantie normale et s'achever à la plaque « Fin du repérage » avant la première marche. À partir de R9, la partie s'ouvre à 8 m de l'escalator et la plaque ne s'active qu'après un passage à la porte de service (décision de L du 28 décembre).
- **FR-011** [L2-02]: Le grand chiffre du pilier DOIT toujours indiquer le niveau réel ; le panneau du palier inférieur a sa propre donnée ; au +1 la destination normale est RDC.
- **FR-012** [L2-03]: Seul un franchissement orienté d'un seuil matérialisé engage la décision ; le seuil de descente est au-delà du peigne ; le sas s'arme quand le joueur a quitté la zone d'arrivée.
- **FR-013** [L2-03]: Le changement d'étage DOIT être masqué (passage sous la dalle, coude de service), en conservant direction, allure et son, sans dépendre d'une durée sonore ni de la cadence d'image.
- **FR-014** [L2-04]: Le tirage DOIT être rejouable par graine, sans paquet, avec au plus trois visites de même catégorie de suite et un sac des six identifiants sans répétition avant épuisement. *Remplace les paquets 4/4 du cahier p. 8 (décision du 3 décembre).*
- **FR-015** [L2-04]: Une erreur DOIT faire avancer le tirage ; un rechargement ne le change jamais ; la destination et le tirage DOIVENT s'écrire en une seule opération, avec schéma versionné et dernier enregistrement intègre conservé.

**Anomalies**

- **FR-016** [L3-01]: Chaque anomalie DOIT être une fiche (identifiant, version, famille, ancrages, état normal, activation, écart, indice durable, responsable, positionnement, ressources, test de restauration) ; une au plus par visite.
- **FR-017** [L3-01]: Le cycle DOIT réserver la visite, résoudre les ancrages, rétablir le normal, appliquer la variante, armer les événements, laisser explorer, enregistrer un verdict, désactiver ; le verdict se juge sur l'état présenté.
- **FR-018** [A01]: Descente impossible : le palier inférieur répète l'étage courant, lisible avant la première marche, en 1080p ; seul ce panneau est modifié. Cas 8, 4 et 1.
- **FR-019** [A02]: Mannequin dans l'allée : une des trois silhouettes, même tenue, debout dans l'axe, socle vide en vitrine, pieds et ombre au sol, passage libre, présente dès l'arrivée.
- **FR-020** [A03]: Atrium sans fond : fontaine et sol du RDC disparaissent, les balcons continuent ; garde-corps et boutiques proches identiques ; parallaxe tenue depuis deux angles.
- **FR-021** [A04]: Rideau qui suit les pas : au premier joint devant la boutique, trois impulsions puis arrêt à mi-hauteur en travers de l'enseigne, son localisé ; vérifié en marche arrière et après dix secondes.
- **FR-022** [A05]: Annonce de fermeture : à mi-galerie, carillon et voix originale ; le panneau double face passe de « Service de nuit » à « Étage vide · 0 personne » jusqu'au choix, lisible à l'aller et au retour, volume nul compris.
- **FR-023** [A06]: Ticket de caisse : à l'approche, une bande descend jusqu'au sol derrière la vitre et reste visible ; caisse et lampes identiques ; contrôle à 30 et 60 images/s et à deux distances.
- **FR-024** [L3-02]: La version de développement DOIT forcer normal, A01 à A06 et l'étage, rejouer une graine, afficher ancrages et seuils, comparer avant et après, exporter visite, décision, anomalie active, durée, étage et résultat ; ces aides sont absentes du mode joueur.

**Confort, preuves et livraison**

- **FR-025** [L4-01]: ZQSD et WASD reconfigurables, sensibilité, champ de vision et volumes réglables, balancement et flou désactivables, sous-titres descriptifs, indices sans clignotement rapide.
- **FR-026** [L4-02]: Chaque ressource DOIT avoir auteur, adresse, licence, version, preuve d'acquisition, modifications et crédit ; sons originaux en 48 kHz avec boucles et variantes ; aucune dépense sans accord.
- **FR-027** [L1-06]: La travée DOIT être prouvée par trois captures natives et un plan continu de 45 s (approche, rotation à 180°, retour), et le jeu DOIT se lancer en un clic.
- **FR-028** [L4-06]: La livraison DOIT contenir le paquet autonome, les sources éditables autorisées, le registre des ressources, la fiche de lancement, une capture continue, les six paires, les résultats de tests, les mesures et un ticket par écart ; installation vérifiée sur un second PC.

### Key Entities

- **Partie** : graine, phase (repérage, visite évaluée, RDC, terminée), visite active, dernier engagement, état du tirage.
- **Visite** : identifiant, niveau de 8 à 1, anomalie tirée ou aucune, repli, forçage.
- **Engagement** : visite, issue (descente ou retour), justesse, destination.
- **Fiche d'anomalie** : voir FR-016.
- **Réglages du joueur** : enregistrés à part de la partie.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001** [L4-03]: Au moins 7 joueurs sur 8 reformulent la règle après le témoin.
- **SC-002** [L4-03]: Au moins 28 décisions normales sur 32 et 24 anomalies sur 32 signalées avec leur indice réel.
- **SC-003** [L4-03]: Une première découverte libre dure de 10 à 15 minutes (objectif de conception à confronter au ressenti).
- **SC-004** [L4-04]: Sur crédibilité, stabilité, lisibilité et son, médiane d'au moins 4 sur 5 et au plus 0,5 point sous la meilleure de *The Exit 8* et *Platform 8*, par huit évaluateurs.
- **SC-005** [L4-05]: Sur Windows 11, Ryzen 5 5600, RTX 3060 12 Go, 16 Go, SSD, en 1080p (interne 1440 × 810), trois parcours de 90 s : médiane et p95 ≤ 16,7 ms, p99 ≤ 25 ms, aucune trame > 50 ms.
- **SC-006** [L2-04]: Au moins 1 000 graines sans verdict double ni écart de règle.
- **SC-007** [L4-06]: Aucun défaut bloquant : silhouette disparue, numéro illisible avant engagement, rambarde qui clignote, objet traversé, changement visible en se retournant.

## Assumptions

- Joueur sur PC Windows, clavier et souris. Profil du public non établi.
- Unreal Engine 5.9, déjà retenu ; les packs commerciaux du cahier ont été remplacés par des ressources libres ou originales.
- Le panel d'essai force un ordre 4 normales et 4 anomalies par personne ; ce protocole est distinct du tirage de jeu.
- Personnes, RTX 3060 et second PC indisponibles sur ce poste.
- Hors périmètre : publication, achats, Noël, navigateur historique, [évolutions proposées](../../docs/EVOLUTIONS.md).
