# R7 – Immersion et généralisation (SoPMD)

Projet de l'ECUE DMI-BCI (EPISEN ITS3) : reproduction partielle de Perrin et al. (2015),
*Multimodal Dataset for Assessment of Quality of Experience in Immersive Multimedia*, ACM MM.

Question de la fiche : le modèle apprend-il un niveau de stimulation, un ressenti, un contenu,
ou la signature du sujet ?

Résultat visé : tableau 3 de l'article (p. 4), SVM RBF à 3 classes, 540 essais
(20 sujets × 27 essais), 299 bonnes prédictions, soit 55,37 % (hasard : 33 %).

## Installation

Prérequis : Python 3.11 ou plus récent.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

La dernière commande rend le paquet `r7` (dans `src/`) importable depuis n'importe où.

Sous macOS ou Linux, la commande d'activation est `source .venv/bin/activate`.

## Données

Les données ne sont pas dans le dépôt : voir `data/README.md`.
Le chemin vers le jeu de données se règle dans `configs/local.yaml`, qui n'est pas versionné.
Copiez `configs/local.example.yaml` vers `configs/local.yaml`, puis indiquez votre chemin.

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `data/` | instructions et scripts de récupération ; jamais les données elles-mêmes |
| `src/r7/` | code du pipeline (chargement, prétraitement, features, modèles, évaluation) |
| `configs/` | paramètres des expériences (`local.yaml` reste sur votre machine) |
| `notebooks/` | exploration des données |
| `tests/` | tests automatiques, notamment contre les fuites entre apprentissage et test |
| `results/` | résultats bruts sauvegardés (prédictions, scores par pli et par sujet) |
| `figures/` | figures du rapport, régénérées par une commande |
| `reports/` | carte de reproductibilité, protocole, écarts, extension, rapport |

## Reproduire les résultats

**Tableau principal en une commande** : `python -m r7.figures tableau` (lu dans `results/`, sans recalcul).

**Tout relancer** (données → features → modèles → figures, environ 6 à 8 min) : `python -m r7.run_all`. Cette commande chronomètre chaque étape (`results/timings.csv`) et régénère `reports/annexe_reproductibilite.md`.

**Régénérer une figure du rapport sans réentraîner** (soutenance) : `python -m r7.figures list`, puis `python -m r7.figures <nom>`.

Détail des étapes :

| Commande | Effet |
|---|---|
| `pytest` | Tests (ceux qui demandent les données sont ignorés sans `configs/local.yaml`) |
| `python -m r7.check_markers` | Vérifie le découpage des 60 séances (ADR 0002) et écrit `results/marker_offsets.csv` |
| `python -m r7.eda` | Qualité des 60 séances (`results/session_quality.csv`) et spectres descriptifs (cache), à lancer avant le notebook |
| `python -m r7.features` | Features des 540 essais (EEG, ECG, respiration) dans `results/cache/features.csv` |
| `python -m r7.baseline` | Première baseline : 4 modèles × 2 découpages, scores dans `results/baseline_*.csv` |
| `python -m r7.reproduction` | J3 : tableau article contre reproduction, figures `figures/j3_*.png`, analyse de sensibilité |
| `python -m r7.figures prepare` | Résumés d'exploration dans `results/` (à relancer après `r7.eda`) |
| `python -m r7.figures all` | Toutes les figures du rapport, depuis `results/`, sans réentraînement |
| `python -m r7.j4` | J4 : les 3 expériences pré-enregistrées (`reports/preregistration.md`), conclusions dans `results/j4_summary.csv` |
| `jupyter lab notebooks/01_exploration.ipynb` | Exploration : plan, notes, qualité, spectres ; figures dans `figures/` |

Les graines, les versions et les temps mesurés sont dans `reports/annexe_reproductibilite.md`.

## Citation des données

A.-F. Perrin, H. Xu, E. Kroupi, M. Řeřábek, T. Ebrahimi, « Multimodal Dataset for Assessment
of Quality of Experience in Immersive Multimedia », ACM Multimedia 2015.
