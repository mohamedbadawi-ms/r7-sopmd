# Règle d'exclusion des séances à marqueurs erronés, fixée avant de voir les données

Le README du jeu signale des marqueurs FING erronés dans 7 séances (SOP1_SA, SOP1_SC, SOP2_SA, SOP2_SC, SOP4_SB, SOP17_SC, SOP18_SB). Comme les fichiers ne contiennent que les essais déjà découpés, on ne peut pas redécouper. Règle fixée avant toute mesure : une séance est exclue si le décalage entre son découpage et les marqueurs corrects (`Tech_Markup`) dépasse **1 seconde**. L'analyse de sensibilité relance l'évaluation principale sans aucune des 7 séances.

## Options écartées

- **Exclure les 7 d'office** : on perdrait 63 essais (12 %), on ne reproduirait plus les 540 essais de l'article, SOP1 et SOP2 seraient réduits à 9 essais, et on jetterait peut-être des données correctes. Cette option est conservée comme analyse de sensibilité.
- **Tout garder sans vérifier** : l'article ne mentionne pas le problème, mais ignorer une erreur documentée n'est pas défendable.
