# Écarts entre l'article et notre reproduction (J3)

Article : Perrin et al. (2015), ACM MM. Les chiffres de notre reproduction sont produits par `python -m r7.reproduction` (`results/reproduction_table.csv`, `results/sensitivity_scores.csv`). Les figures sont `figures/j3_confusion.png` et `figures/j3_par_sujet.png`.

Chaque écart est classé selon sa cause : **imposé** (l'article ne donne pas l'information nécessaire), **choisi** (nous avons préféré une autre option, pour une raison donnée), ou **découvert** (les données contredisent ou complètent l'article ou le README du jeu).

| Étape | Article | Notre reproduction | Type | Pourquoi | Effet attendu sur le score |
|---|---|---|---|---|---|
| Features EEG | Causalité de Granger entre 19 voies, puis mesures de réseau (p. 3) | Puissance thêta, alpha, bêta et gamma par voie, en log-rapport à la ligne de base (76 features) | Imposé | Ni l'ordre du modèle autorégressif, ni la fenêtre, ni le seuillage du graphe ne sont donnés. C'est le plan B de la fiche R7. | Inconnu : nos features mesurent l'activité locale, pas les échanges entre régions |
| Choix des 19 voies | « 19 voies 10-20 », sans correspondance (p. 3) | Correspondance du schéma officiel du jeu ; Fz = électrode 21 (non étiqueté) | Imposé | Le bonnet EGI n'a pas d'étiquettes 10-20 | Faible |
| Référence | Non précisée | Référence moyenne sur les électrodes valides (ADR 0003) | Imposé | La référence matérielle (Cz) est nulle dans les fichiers | Faible |
| Artefacts oculaires | ICA, sans critère de rejet (p. 3) | Pas d'ICA ; filtre de 3 à 47 Hz | Choisi | Un rejet manuel n'est pas reproductible en une commande | Peut laisser des clignements dans les voies frontales |
| Électrodes défaillantes | Non mentionnées | Interpolation (splines sphériques) au-dessus de 50 kΩ | Choisi | 2 voies 10-20 concernées (P4 dans SOP03_SC, F8 dans SOP14_SA) | Faible |
| Respiration | Débruitage par ondelettes (p. 3) | Passe-bande de 0,05 à 1 Hz | Choisi | Paramètres des ondelettes non donnés | Faible |
| Polarité de l'ECG | – (le README dit : inversé sauf SOP4) | Polarité déterminée sur les données : SOP4 **et SOP13** non inversés | Découvert | Le README est faux pour SOP13 | Évite une variabilité cardiaque fausse chez un sujet |
| Ligne de base | « Retire les variations sans lien avec le stimulus », sans formule (p. 2) | Log-rapport pour l'EEG ; 60 s de vidéo seulement pour l'ECG et la respiration | Imposé | 10 s sont trop courtes pour la variabilité cardiaque | Inconnu |
| Normalisation | Non décrite | Standardisation apprise sur l'apprentissage seulement | Imposé | Évite une fuite | Faible |
| Réglage du SVM | Gamma « choisi par validation croisée sur un pli » (p. 4) | C et gamma choisis par validation croisée imbriquée | Choisi | La formule de l'article peut cacher un réglage sur le test | Si l'article a réglé sur le test, son score serait optimiste |
| Découpage | Dix plis, regroupement non précisé (p. 4) | Dix plis stratifiés répétés 5 fois (comparaison) + découpage par sujet (conclusion, ADR 0001) | Choisi | La conclusion doit porter sur de nouveaux sujets | Le découpage par sujet est attendu un peu plus bas |
| Séances à marqueurs erronés | Non mentionnées | Vérifiées : découpage correct, aucune exclusion (ADR 0002) ; analyse de sensibilité sans les 7 | Découvert | README du jeu | Voir `results/sensitivity_scores.csv` |
| Ordre de présentation | Décrit (p. 2), mais pas discuté | Identifié comme confondant : niveaux présentés par blocs | Découvert | Fichiers `Permutations` | Testé à J4 (position du bloc) |

## Résultats à reporter dans le rapport

Les valeurs ci-dessous sont celles de `results/reproduction_table.csv`, à recopier après chaque nouvelle exécution :

- accuracy globale du SVM : article 55,4 % ; nous, comme l'article, ___ ; nous, par sujet, ___ ;
- rappel par niveau (bas, moyen, haut) : article 61 / 11 / 94 % ; nous ___ ;
- nombre d'essais prédits « moyen » : article 20 ; nous ___ ;
- sensibilité sans les 7 séances : ___ (p de Wilcoxon = ___).
