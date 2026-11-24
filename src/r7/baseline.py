"""Première baseline : 4 modèles x 2 découpages (carte, sections 3 et 5).

Usage : python -m r7.baseline   (après python -m r7.features)

Écrit dans results/ :
- baseline_scores.csv       : une ligne par (découpage, graine, modèle)
- baseline_per_subject.csv  : accuracy équilibrée de chaque sujet
- baseline_predictions.csv  : une prédiction par essai, pour chaque exécution
"""

from __future__ import annotations

import time

import pandas as pd

from r7.config import REPO_ROOT
from r7.evaluate import (
    MODELS,
    bootstrap_ci,
    confusion,
    cross_validate,
    per_subject_balanced_accuracy,
)
from r7.features import ALL_FEATURES

ARTICLE_SEEDS = (0, 1, 2, 3, 4)  # 5 répétitions des dix plis "comme l'article"
ARTICLE_ACCURACY = 299 / 540  # tableau 3


def main() -> None:
    table = pd.read_csv(REPO_ROOT / "results" / "cache" / "features.csv")
    X, y, groups = table[ALL_FEATURES].to_numpy(), table["level"].to_numpy(), table["subject"].to_numpy()
    runs = [("subject", 0)] + [("article", s) for s in ARTICLE_SEEDS]

    scores, per_subject, predictions = [], [], []
    for scheme, seed in runs:
        for model in MODELS:
            t = time.perf_counter()
            pred = cross_validate(X, y, groups, scheme, model, seed)
            ba = per_subject_balanced_accuracy(pred)
            lo, hi = bootstrap_ci(ba.values)
            scores.append(
                {"scheme": scheme, "seed": seed, "model": model,
                 "ba_mean": ba.mean(), "ci_low": lo, "ci_high": hi,
                 "pooled_accuracy": (pred.y_true == pred.y_pred).mean(),
                 "seconds": round(time.perf_counter() - t, 1)}
            )
            per_subject.append(ba.rename("ba").reset_index().assign(scheme=scheme, seed=seed, model=model))
            predictions.append(
                pred.assign(trial_id=table["trial_id"].to_numpy()[pred.trial], scheme=scheme, seed=seed, model=model)
            )
            print(f"{scheme:8s} graine {seed}  {model:9s} BA = {ba.mean():.3f}  ({scores[-1]['seconds']} s)", flush=True)

    out = REPO_ROOT / "results"
    scores = pd.DataFrame(scores)
    scores.to_csv(out / "baseline_scores.csv", index=False)
    pd.concat(per_subject).to_csv(out / "baseline_per_subject.csv", index=False)
    preds = pd.concat(predictions)
    preds.drop(columns="trial").to_csv(out / "baseline_predictions.csv", index=False)

    print("\nAccuracy équilibrée par sujet (moyenne sur 20 sujets, IC 95 % bootstrap)")
    subj = scores[scores.scheme == "subject"].set_index("model")
    art = scores[scores.scheme == "article"].groupby("model")[["ba_mean", "pooled_accuracy"]].agg(["mean", "std"])
    for model in MODELS:
        s = subj.loc[model]
        a = art.loc[model]
        print(f"  {model:9s} par sujet : {s.ba_mean:.3f} [{s.ci_low:.3f} ; {s.ci_high:.3f}]"
              f"   comme l'article : {a[('ba_mean', 'mean')]:.3f} ± {a[('ba_mean', 'std')]:.3f}")

    print(f"\nSVM, découpage comme l'article : accuracy globale "
          f"{art.loc['svm', ('pooled_accuracy', 'mean')]:.3f} (article : {ARTICLE_ACCURACY:.3f})")
    svm_art = scores[(scores.scheme == "article") & (scores.model == "svm")]
    median_seed = int(svm_art.sort_values("pooled_accuracy").iloc[len(svm_art) // 2]["seed"])
    for scheme, seed in (("article", median_seed), ("subject", 0)):
        p = preds[(preds.scheme == scheme) & (preds.seed == seed) & (preds.model == "svm")]
        print(f"\nMatrice de confusion SVM, découpage {scheme} (graine {seed}) — lignes = vrai :")
        print(confusion(p).to_string())


if __name__ == "__main__":
    main()
