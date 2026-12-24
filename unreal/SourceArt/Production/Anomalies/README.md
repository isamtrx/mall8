# Catalogue de production de Mall8

Les six fiches version 1 font autorité pour le jeu et les tests autonomes. Le dossier historique coeur/catalogue fournit les valeurs contractuelles V1 utilisées en contre-épreuve. Les modifier en même temps que les fiches masquerait une régression.

Les 31 ancrages sont des tags de la carte Mall8Demo. Le contrôle statique vérifie leurs noms dans la carte enregistrée. Le contrôle éditeur de Tools/Mall8DemoValidation.py vérifie les acteurs lors de la génération. Les 17 rôles du catalogue utilisent soit un acteur de scène, soit un fichier Unreal, soit le sous-titre géré par FMall8DemoStage. Le carillon de l'annonce est déjà inclus dans Announce, Chime est également disponible séparément. Les six comportements restent spécialisés en C++.

Depuis la racine Unreal, lancer la vérification suivante.

    python -B -X utf8 SourceArt/Production/Anomalies/validate_catalogue.py --require-bindings --cahier local/cahier/MALL8_Cahier_de_production.pdf

Après une évolution approuvée, ajouter --generate pour régénérer Source/Mall8Escalator/Mall8DemoCatalog.inl. Une divergence bloque la fabrication. Le modèle de classe .template reste une étude historique. Les preuves de lisibilité, de son, de visibilité en mouvement et de restauration nécessitent les essais en jeu.
