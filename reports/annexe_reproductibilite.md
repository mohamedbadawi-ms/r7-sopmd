# Annexe de reproductibilité

Générée le 05/12/2026 par `python -m r7.annexe`. Les temps proviennent de `results/timings.csv`, écrit par `python -m r7.run_all`.

## Environnement

- Système : Windows 11 (AMD64)
- Processeur : AMD64 Family 26 Model 96 Stepping 0, AuthenticAMD
- Python : 3.14.3
- Versions exactes de toutes les dépendances : `requirements-lock.txt`

| Bibliothèque | Version |
|---|---|
| numpy | 2.5.5 |
| scipy | 1.18.1 |
| pandas | 3.1.1 |
| scikit-learn | 1.9.1 |
| mne | 1.13.2 |
| matplotlib | 3.11.2 |
| openpyxl | 3.1.5 |
| pytest | 9.2.0 |

## Données

- SoPMD Dataset1 (EPFL MMSPG, Perrin et al. 2015), copie fournie par l'enseignant. Non redistribuée (licence recherche).
- 20 sujets × 3 séances × 9 essais = 540 essais ; aucune exclusion (ADR 0002, `results/marker_offsets.csv`).
- Chemin local à indiquer dans `configs/local.yaml` (voir `data/README.md`).

## Graines et sources d'aléa

| Étape | Réglage |
|---|---|
| Découpage par sujet | GroupKFold(10), sans tirage aléatoire : 2 sujets par pli, plis déterministes |
| Découpage comme l'article | StratifiedKFold(10, shuffle=True), graines 0, 1, 2, 3, 4 |
| Validation croisée interne | GroupKFold(5) (par sujet) ou StratifiedKFold(5) avec la graine du pli externe |
| Arbre à un seuil | DecisionTreeClassifier(max_depth=1, random_state=0) |
| SVM, régression logistique, ridge | déterministes (pas d'aléa) |
| Intervalles de confiance | bootstrap sur les sujets, 10 000 tirages, graine 0 |

## Commandes et temps de calcul

| Commande | Étape | Temps mesuré |
|---|---|---|
| `python -m r7.check_markers` | Vérification des marqueurs (ADR 0002) | 1 s |
| `python -m r7.eda` | Qualité des séances et spectres descriptifs | 83 s |
| `python -m r7.features` | Features des 540 essais | 128 s |
| `python -m r7.baseline` | Première baseline : 4 modèles x 2 découpages | 54 s |
| `python -m r7.reproduction` | J3 : comparaison à l'article, sensibilité | 14 s |
| `python -m r7.j4` | J4 : les 3 expériences pré-enregistrées | 4 s |
| `python -m r7.figures prepare` | Résumés d'exploration pour les figures | 1 s |
| `python -m r7.figures all` | Toutes les figures, sans réentraînement | 2 s |
| `python -m r7.run_all` | Total | 288 s |

## Régénérer une figure sans réentraîner (soutenance)

`python -m r7.figures list` affiche les figures ; `python -m r7.figures <nom>` en redessine une à partir des résultats sauvegardés dans `results/`, en quelques secondes. `python -m r7.figures tableau` affiche le tableau principal.

## Tests

`pytest` lance les tests : chargement et cohérence des données, prétraitement, absence de fuite de sujet entre apprentissage et test, matrice de l'article, règles de conclusion pré-enregistrées.
