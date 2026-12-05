"""Relance tout le projet, de la vérification des données aux figures, et chronomètre chaque étape.

Usage : python -m r7.run_all   (environ 6 à 8 minutes sur le PC du groupe)

Écrit results/timings.csv, puis reports/annexe_reproductibilite.md (r7.annexe).
"""

from __future__ import annotations

import time

import pandas as pd

from r7.config import REPO_ROOT

STEPS = [
    ("python -m r7.check_markers", "r7.check_markers", "Vérification des marqueurs (ADR 0002)"),
    ("python -m r7.eda", "r7.eda", "Qualité des séances et spectres descriptifs"),
    ("python -m r7.features", "r7.features", "Features des 540 essais"),
    ("python -m r7.baseline", "r7.baseline", "Première baseline : 4 modèles x 2 découpages"),
    ("python -m r7.reproduction", "r7.reproduction", "J3 : comparaison à l'article, sensibilité"),
    ("python -m r7.j4", "r7.j4", "J4 : les 3 expériences pré-enregistrées"),
    ("python -m r7.figures prepare", "r7.figures:prepare", "Résumés d'exploration pour les figures"),
    ("python -m r7.figures all", "r7.figures:all", "Toutes les figures, sans réentraînement"),
]


def _run(target: str) -> None:
    import importlib

    module, _, arg = target.partition(":")
    mod = importlib.import_module(module)
    if arg:
        mod.main([arg])
    else:
        mod.main()


def main() -> None:
    rows = []
    t0 = time.perf_counter()
    for command, target, label in STEPS:
        print(f"\n===== {command}  ({label})", flush=True)
        t = time.perf_counter()
        _run(target)
        rows.append({"commande": command, "etape": label, "secondes": round(time.perf_counter() - t, 1)})
    total = round(time.perf_counter() - t0, 1)
    rows.append({"commande": "python -m r7.run_all", "etape": "Total", "secondes": total})
    pd.DataFrame(rows).to_csv(REPO_ROOT / "results" / "timings.csv", index=False)
    print(f"\nTout le projet relancé en {total / 60:.1f} min -> results/timings.csv")

    from r7.annexe import main as annexe

    annexe()


if __name__ == "__main__":
    main()
