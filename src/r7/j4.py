"""J4 : les 3 expériences pré-enregistrées (reports/preregistration.md).

Usage : python -m r7.j4   (après python -m r7.features et python -m r7.baseline)

Les règles de conclusion sont codées ici telles qu'elles ont été pré-enregistrées :
elles ne doivent pas être modifiées après avoir vu les résultats.

Écrit :
- results/j4_summary.csv             : une ligne par expérience, avec la conclusion
- results/j4_exp1_mixing.csv         : scores par sujet, deux découpages
- results/j4_exp2_position.csv       : accuracy équilibrée par sujet (niveau bas, cible = position)
- results/j4_exp3_rating.csv         : MAE et Spearman par sujet, référence et modèle
- figures/j4_extension.png           : MAE par sujet, référence contre modèle
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, wilcoxon
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from r7.config import REPO_ROOT
from r7.evaluate import N_FOLDS, N_INNER_FOLDS, cross_validate, per_subject_balanced_accuracy
from r7.features import ALL_FEATURES

RES = REPO_ROOT / "results"
FIG = REPO_ROOT / "figures"
ALPHA = 0.05
MIXING_MIN_GAP = 0.05  # 5 points
RIDGE_ALPHAS = [0.1, 1, 10, 100, 1000]
LEVELS = ["bas", "moyen", "haut"]


# --- Règles de conclusion (pré-enregistrées) ---------------------------------


def decide_mixing(gap: float, p: float) -> str:
    if gap >= MIXING_MIN_GAP and p < ALPHA:
        return "le mélange des sujets gonfle le score"
    return "effet non démontré"


def decide_position(mean_ba: float, p: float) -> str:
    if mean_ba > 1 / 3 and p < ALPHA:
        return "les features contiennent une signature du temps qui passe"
    return "aucune signature temporelle démontrée"


def decide_extension(mae_model_mean: float, mae_ref_mean: float, p: float) -> str:
    if mae_model_mean < mae_ref_mean and p < ALPHA:
        return "la physiologie apporte une information sur le ressenti au-delà du niveau imposé"
    return "la physiologie suit le stimulus, pas le ressenti (au sens de ce test)"


# --- Expérience 1 ----------------------------------------------------------------


def experiment_mixing(per_subject: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    svm = per_subject[per_subject.model == "svm"]
    table = pd.DataFrame(
        {
            "par_sujet": svm[svm.scheme == "subject"].set_index("subject")["ba"],
            "comme_article": svm[svm.scheme == "article"].groupby("subject")["ba"].mean(),
        }
    )
    diff = table.comme_article - table.par_sujet
    p = wilcoxon(diff, alternative="two-sided").pvalue
    gap = diff.mean()
    return table, {
        "experience": "1 - mélange des sujets",
        "statistique": f"écart moyen {gap * 100:+.1f} points (comme l'article - par sujet)",
        "p": p,
        "conclusion": decide_mixing(gap, p),
    }


# --- Expérience 2 ----------------------------------------------------------------


def experiment_position(features: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    bas = features[features.level == "bas"].reset_index(drop=True)
    pred = cross_validate(
        bas[ALL_FEATURES].to_numpy(), bas.block_position.to_numpy(), bas.subject.to_numpy(),
        scheme="subject", model="svm",
    )
    ba = per_subject_balanced_accuracy(pred)
    p = wilcoxon(ba - 1 / 3, alternative="greater").pvalue
    return ba.rename("ba").to_frame(), {
        "experience": "2 - position du bloc (niveau bas)",
        "statistique": f"accuracy équilibrée moyenne {ba.mean():.3f} (hasard 0,333)",
        "p": p,
        "conclusion": decide_position(ba.mean(), p),
    }


# --- Expérience 3 ----------------------------------------------------------------


def _level_dummies(levels) -> np.ndarray:
    levels = np.asarray(levels)
    return np.stack([(levels == lvl).astype(float) for lvl in LEVELS], axis=1)


def experiment_rating(features: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    X_phys = features[ALL_FEATURES].to_numpy(float)
    X = np.hstack([_level_dummies(features.level), X_phys])
    y = features.q4.to_numpy(float)
    groups = features.subject.to_numpy()
    levels = features.level.to_numpy()
    pred_ref, pred_model = np.empty_like(y), np.empty_like(y)

    for train, test in GroupKFold(n_splits=N_FOLDS).split(X, y, groups):
        assert set(groups[train]).isdisjoint(groups[test]), "fuite de sujet"
        means = pd.Series(y[train]).groupby(levels[train]).mean()
        pred_ref[test] = means.reindex(levels[test]).to_numpy()
        search = GridSearchCV(
            make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge()),
            {"ridge__alpha": RIDGE_ALPHAS},
            cv=GroupKFold(n_splits=N_INNER_FOLDS),
            scoring="neg_mean_absolute_error",
        )
        search.fit(X[train], y[train], groups=groups[train])
        pred_model[test] = search.predict(X[test])

    df = pd.DataFrame({"subject": groups, "y": y, "ref": pred_ref, "model": pred_model})
    rows = []
    for subject, d in df.groupby("subject"):
        rows.append({
            "subject": subject,
            "mae_ref": np.abs(d.y - d.ref).mean(),
            "mae_model": np.abs(d.y - d.model).mean(),
            "spearman_ref": spearmanr(d.y, d.ref).statistic,
            "spearman_model": spearmanr(d.y, d.model).statistic,
        })
    table = pd.DataFrame(rows).set_index("subject")
    p = wilcoxon(table.mae_model, table.mae_ref, alternative="less").pvalue
    return table, {
        "experience": "3 - note ressentie (extension)",
        "statistique": f"MAE moyenne : modèle {table.mae_model.mean():.3f}, référence {table.mae_ref.mean():.3f}",
        "p": p,
        "conclusion": decide_extension(table.mae_model.mean(), table.mae_ref.mean(), p),
    }


def plot_extension(table: pd.DataFrame) -> None:
    order = table.sort_values("mae_ref")
    x = np.arange(len(order))
    fig, ax = plt.subplots(figsize=(9, 4))
    for i, (_, r) in enumerate(order.iterrows()):
        ax.plot([i, i], [r.mae_ref, r.mae_model], color="#e6e6e3", linewidth=2, zorder=1)
    ax.scatter(x, order.mae_ref, s=46, color="#eb6834", edgecolor="white", linewidth=1.5, zorder=2,
               label="Référence : niveau imposé seul")
    ax.scatter(x, order.mae_model, s=46, color="#2a78d6", edgecolor="white", linewidth=1.5, zorder=3,
               label="Modèle : niveau + 85 features physiologiques")
    better = int((order.mae_model < order.mae_ref).sum())
    ax.set_title(f"Erreur sur la note d'immersion : le modèle fait mieux que la référence pour "
                 f"{better} sujets sur {len(order)}", loc="left", fontsize=11)
    ax.set_xticks(x, [f"S{s}" for s in order.index], fontsize=8)
    ax.set_xlabel("Sujet (trié par erreur de la référence)")
    ax.set_ylabel("Erreur absolue moyenne (points sur 9)")
    ax.set_ylim(bottom=0)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e6e6e3", linewidth=0.6)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(FIG / "j4_extension.png", dpi=200)
    plt.close(fig)


def main() -> None:
    features = pd.read_csv(RES / "cache" / "features.csv")
    per_subject = pd.read_csv(RES / "baseline_per_subject.csv")

    t1, s1 = experiment_mixing(per_subject)
    t1.to_csv(RES / "j4_exp1_mixing.csv")
    t2, s2 = experiment_position(features)
    t2.to_csv(RES / "j4_exp2_position.csv")
    t3, s3 = experiment_rating(features)
    t3.to_csv(RES / "j4_exp3_rating.csv")
    plot_extension(t3)

    summary = pd.DataFrame([s1, s2, s3])
    summary.to_csv(RES / "j4_summary.csv", index=False)
    for s in (s1, s2, s3):
        print(f"\n{s['experience']}\n  {s['statistique']}\n  p = {s['p']:.4f}\n  -> {s['conclusion']}")
    print("\nSpearman moyen par sujet (descriptif) : "
          f"référence {t3.spearman_ref.mean():.3f}, modèle {t3.spearman_model.mean():.3f}")


if __name__ == "__main__":
    main()
