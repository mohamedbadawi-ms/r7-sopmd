"""Génère l'annexe de reproductibilité : versions, graines, commandes et temps mesurés.

Usage : python -m r7.annexe   (lancé automatiquement à la fin de python -m r7.run_all)
Écrit reports/annexe_reproductibilite.md.
"""

from __future__ import annotations

import platform
from datetime import date
from importlib.metadata import PackageNotFoundError, version

import pandas as pd

from r7.config import REPO_ROOT

PACKAGES = ["numpy", "scipy", "pandas", "scikit-learn", "mne", "matplotlib", "openpyxl", "pytest"]

SEEDS = [
    ("Découpage par sujet", "GroupKFold(10), sans tirage aléatoire : 2 sujets par pli, plis déterministes"),
    ("Découpage comme l'article", "StratifiedKFold(10, shuffle=True), graines 0, 1, 2, 3, 4"),
    ("Validation croisée interne", "GroupKFold(5) (par sujet) ou StratifiedKFold(5) avec la graine du pli externe"),
    ("Arbre à un seuil", "DecisionTreeClassifier(max_depth=1, random_state=0)"),
    ("SVM, régression logistique, ridge", "déterministes (pas d'aléa)"),
    ("Intervalles de confiance", "bootstrap sur les sujets, 10 000 tirages, graine 0"),
]


def _version(pkg: str) -> str:
    try:
        return version(pkg)
    except PackageNotFoundError:
        return "non installé"


def main() -> None:
    lines = [
        "# Annexe de reproductibilité",
        "",
        f"Générée le {date.today():%d/%m/%Y} par `python -m r7.annexe`. Les temps proviennent de "
        "`results/timings.csv`, écrit par `python -m r7.run_all`.",
        "",
        "## Environnement",
        "",
        f"- Système : {platform.system()} {platform.release()} ({platform.machine()})",
        f"- Processeur : {platform.processor() or 'non renseigné'}",
        f"- Python : {platform.python_version()}",
        "- Versions exactes de toutes les dépendances : `requirements-lock.txt`",
        "",
        "| Bibliothèque | Version |",
        "|---|---|",
        *[f"| {p} | {_version(p)} |" for p in PACKAGES],
        "",
        "## Données",
        "",
        "- SoPMD Dataset1 (EPFL MMSPG, Perrin et al. 2015), copie fournie par l'enseignant. Non redistribuée (licence recherche).",
        "- 20 sujets × 3 séances × 9 essais = 540 essais ; aucune exclusion (ADR 0002, `results/marker_offsets.csv`).",
        "- Chemin local à indiquer dans `configs/local.yaml` (voir `data/README.md`).",
        "",
        "## Graines et sources d'aléa",
        "",
        "| Étape | Réglage |",
        "|---|---|",
        *[f"| {a} | {b} |" for a, b in SEEDS],
        "",
        "## Commandes et temps de calcul",
        "",
    ]
    timings = REPO_ROOT / "results" / "timings.csv"
    if timings.exists():
        t = pd.read_csv(timings)
        lines += ["| Commande | Étape | Temps mesuré |", "|---|---|---|"]
        lines += [f"| `{r.commande}` | {r.etape} | {r.secondes:.0f} s |" for r in t.itertuples()]
    else:
        lines.append("Temps non mesurés : lancer `python -m r7.run_all`.")
    lines += [
        "",
        "## Régénérer une figure sans réentraîner (soutenance)",
        "",
        "`python -m r7.figures list` affiche les figures ; `python -m r7.figures <nom>` en redessine une "
        "à partir des résultats sauvegardés dans `results/`, en quelques secondes. "
        "`python -m r7.figures tableau` affiche le tableau principal.",
        "",
        "## Tests",
        "",
        "`pytest` lance les tests : chargement et cohérence des données, prétraitement, absence de fuite "
        "de sujet entre apprentissage et test, matrice de l'article, règles de conclusion pré-enregistrées.",
        "",
    ]
    out = REPO_ROOT / "reports" / "annexe_reproductibilite.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Annexe écrite : {out}")


if __name__ == "__main__":
    main()
