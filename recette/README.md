> [État courant de Mall8](../docs/STATUS.md) · Les constats datés ci-dessous conservent leur périmètre historique.

# Recette de la progression

Le cahier de production V1 (p. 8) fixe la règle d’origine, par paquets de quatre visites normales et quatre anormales, avec deux identiques au plus de suite. Le 3 décembre 2026, L a retenu un tirage sans paquet, avec trois visites identiques au plus de suite et un sac des six anomalies sans répétition avant épuisement. Le [cœur C++ autonome](../coeur/README.md) applique cette décision. Voir la [découverte du cœur](../coeur/DISCOVERY.md).

## Contrat retenu · cœur C++ autonome

Sous Windows, depuis la racine de Mall8, utiliser PowerShell 7 et Python 3 dans le PATH. Le script attend MSVC 14.44.35230 et le SDK Windows 10.0.26100.0 dans l’arborescence AutoSDK de `local/mall8/Fabrication/VC2022`. Pour une autre installation possédant la même structure, renseigner ses paramètres `-Toolchain`, `-Msvc` et `-WindowsSdk`.

```powershell
$mall8Recette = Join-Path ([System.IO.Path]::GetTempPath()) "Mall8-coeur-$([guid]::NewGuid())"
New-Item -ItemType Directory -Path $mall8Recette | Out-Null
foreach ($entree in @('build.ps1', 'catalogue', 'include', 'src', 'tests', 'tools')) {
    Copy-Item -LiteralPath (Join-Path 'coeur' $entree) -Destination $mall8Recette -Recurse -ErrorAction Stop
}
pwsh -NoProfile -File (Join-Path $mall8Recette 'build.ps1')
```

Le script contrôle les six fiches, compile le cœur avec et sans outils de diagnostic, puis teste le repérage normal, les verdicts, la série maximale et le sac, les seuils simulés, le retour au +8 et la sortie après huit bons choix. Il vérifie aussi la reprise de la visite, l’ordre de restauration sur un décor simulé et la lecture du dernier enregistrement valide après troncature d’un fichier local. Les interruptions d’écriture sont simulées dans les tests. Les sorties et sauvegardes d’essai se trouvent dans `build` de la copie.

Le 9 décembre, le rejeu avant correction donne **567 439 assertions, 0 échec**. Le rejeu après correction en donne **567 643, 0 échec**. Les cas ajoutés vérifient la reprise des sauvegardes V1, l’écriture V2, la provenance des visites forcées après rechargement et le refus des états que le stockage ne pourrait pas relire. [Rejeu du candidat corrigé](../local/dossiers/audit-cahier-20261209/rejeu-coeur-pilote.txt)

## Référence historique · cahier V1

Rejouer les paquets 4/4 depuis ce dossier avec Node.js, sans dépendance à installer. La commande affiche un résultat JSON et conserve le [reçu historique](../archives/tirage-4-4/resultat-1000-graines.json).

```powershell
node ../archives/tirage-4-4/verifier-tirages.mjs
```

Pour enregistrer un nouvel essai, passer `--output` suivi d’un nouveau chemin hors du projet. Le contrôle vérifie la graine 0, l’équilibre des paquets, la limite de deux aux jonctions, le sac des identifiants et les écritures simulées dans deux emplacements en mémoire. Le rejeu du 9 décembre retrouve **1 000 graines, 128 000 visites et 4 000 interruptions simulées**, avec une empreinte de distribution identique à celle du reçu historique.

## Recette à mener dans Unreal

Le [bouton principal](../Ouvrir%20Mall8.cmd), seul lanceur à la racine, lance la démo Windows explicitement identifiée. Le [navigateur historique](../archives/lanceurs/Ouvrir%20Escalator%203D.cmd) et la [travée Windows V9](../archives/lanceurs/Ouvrir%20Mall8%20-%20Windows.cmd) restent accessibles séparément. Rejouer le [banc Windows](Windows/README.md) sur chaque nouveau paquet. La marche physique, les six anomalies, la fermeture complète et la reprise requièrent leurs reçus distincts. Les captures doivent être examinées en complément du journal.

Pour l’essai de compréhension et d’équité à huit personnes (cahier, p. 13), préparer un ordre contrebalancé de quatre cas normaux et quatre cas anormaux par personne. Cet ordre fait partie du protocole d’essai. Le tirage en partie libre ne garantit plus cet équilibre. Vérifier la traçabilité du forçage dans le journal après rechargement avant d’exploiter ses résultats.

