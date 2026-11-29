"""J3 : comparaison avec l'article, résultats par sujet, analyse de sensibilité.

Usage : python -m r7.reproduction   (après python -m r7.baseline)

Écrit :
- results/reproduction_table.csv     : article contre reproduction (chiffres)
- results/sensitivity_scores.csv     : avec et sans les 7 séances à marqueurs erronés
- figures/j3_confusion.png           : tableau 3 de l'article contre nos matrices
- figures/j3_par_sujet.png           : accuracy équilibrée de chaque sujet, deux découpages
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

from r7.config import REPO_ROOT
from r7.evaluate import LEVELS, bootstrap_ci, confusion, cross_validate, per_subject_balanced_accuracy
from r7.features import ALL_FEATURES

RES = REPO_ROOT / "results"
FIG = REPO_ROOT / "figures"

# Tableau 3 de Perrin et al. 2015 (p. 4) : lignes = vrai, colonnes = prédit
ARTICLE_CONFUSION = pd.DataFrame(
    [[110, 0, 70], [70, 20, 90], [11, 0, 169]], index=LEVELS, columns=LEVELS
)

# Palette validée (skill dataviz) : bleu = par sujet, orange = comme l'article
BLUE, ORANGE = "#2a78d6", "#eb6834"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e6e6e3"
SEQ_CMAP = matplotlib.colors.LinearSegmentedColormap.from_list(
    "bleu", ["#ffffff", "#cde2fb", "#86b6ef", "#3987e5", "#1c5cab", "#104281"]
)
plt.rcParams.update(
    {"axes.spines.top": False, "axes.spines.right": False, "font.size": 10,
     "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED}
)


def recalls(cm: pd.DataFrame) -> pd.Series:
    return pd.Series(np.diag(cm) / cm.sum(axis=1).to_numpy(), index=cm.index)


def median_article_seed(scores: pd.DataFrame, model: str = "svm") -> int:
    s = scores[(scores.scheme == "article") & (scores.model == model)].sort_values("pooled_accuracy")
    return int(s.iloc[len(s) // 2]["seed"])


def comparison_table(scores, preds) -> pd.DataFrame:
    seed = median_article_seed(scores)
    svm = preds[preds.model == "svm"]
    cm_art = confusion(svm[(svm.scheme == "article") & (svm.seed == seed)])
    cm_subj = confusion(svm[svm.scheme == "subject"])
    art_runs = scores[(scores.scheme == "article") & (scores.model == "svm")]
    subj = scores[(scores.scheme == "subject") & (scores.model == "svm")].iloc[0]
    r_paper, r_art, r_subj = recalls(ARTICLE_CONFUSION), recalls(cm_art), recalls(cm_subj)
    rows = [
        ("Accuracy globale (540 essais)", ARTICLE_CONFUSION.values.trace() / 540,
         art_runs.pooled_accuracy.mean(), subj.pooled_accuracy),
        ("Écart type sur 5 graines", np.nan, art_runs.pooled_accuracy.std(), np.nan),
        *[(f"Rappel « {lvl} »", r_paper[lvl], r_art[lvl], r_subj[lvl]) for lvl in LEVELS],
        ("Essais prédits « moyen »", ARTICLE_CONFUSION["moyen"].sum(), cm_art["moyen"].sum(),
         cm_subj["moyen"].sum()),
    ]
    return pd.DataFrame(rows, columns=["mesure", "article", "nous_comme_article", "nous_par_sujet"])


def plot_confusions(scores, preds) -> None:
    seed = median_article_seed(scores)
    svm = preds[preds.model == "svm"]
    mats = [
        ("Article (tableau 3)", ARTICLE_CONFUSION),
        (f"Nous, comme l'article (graine {seed})", confusion(svm[(svm.scheme == "article") & (svm.seed == seed)])),
        ("Nous, par sujet", confusion(svm[svm.scheme == "subject"])),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6))
    for ax, (title, cm) in zip(axes, mats):
        pct = cm.to_numpy() / cm.sum(axis=1).to_numpy()[:, None]
        ax.imshow(pct, cmap=SEQ_CMAP, vmin=0, vmax=1)
        for i in range(3):
            for j in range(3):
                color = "white" if pct[i, j] > 0.55 else INK
                ax.text(j, i, f"{pct[i, j]:.0%}\n({cm.iat[i, j]})", ha="center", va="center",
                        fontsize=9, color=color)
        ax.set_xticks(range(3), LEVELS)
        ax.set_yticks(range(3), LEVELS)
        ax.set_xlabel("Prédit")
        ax.set_title(title, fontsize=10, loc="left", color=INK)
        ax.spines[:].set_visible(False)
    axes[0].set_ylabel("Vrai")
    worst = recalls(mats[2][1]).idxmin()
    fig.suptitle(f"Par sujet, le niveau le moins bien reconnu est « {worst} » "
                 f"({recalls(mats[2][1])[worst]:.0%}) ; l'article prédisait « haut » "
                 f"pour {ARTICLE_CONFUSION['haut'].sum() / 540:.0%} des essais",
                 x=0.01, ha="left", fontsize=11, color=INK)
    fig.text(0.01, 0.01, "Pourcentage de chaque ligne (rappel), effectif entre parenthèses. SVM RBF.",
             fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(FIG / "j3_confusion.png", dpi=200)
    plt.close(fig)


def per_subject_table(per_subject) -> pd.DataFrame:
    svm = per_subject[per_subject.model == "svm"]
    subj = svm[svm.scheme == "subject"].set_index("subject")["ba"]
    art = svm[svm.scheme == "article"].groupby("subject")["ba"].mean()
    return pd.DataFrame({"par_sujet": subj, "comme_article": art}).sort_values("par_sujet")


def plot_per_subject(table: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9, 4.2))
    x = np.arange(len(table))
    for i, (_, r) in enumerate(table.iterrows()):
        ax.plot([i, i], [r.par_sujet, r.comme_article], color=GRID, linewidth=2, zorder=1)
    ax.scatter(x, table.comme_article, s=46, color=ORANGE, edgecolor="white", linewidth=1.5,
               zorder=2, label="Comme l'article (moyenne de 5 graines)")
    ax.scatter(x, table.par_sujet, s=46, color=BLUE, edgecolor="white", linewidth=1.5,
               zorder=3, label="Par sujet (sujet jamais vu)")
    lo, hi = bootstrap_ci(table.par_sujet.to_numpy())
    ax.axhspan(lo, hi, color=BLUE, alpha=0.08, zorder=0)
    ax.axhline(table.par_sujet.mean(), color=BLUE, linewidth=1.2, zorder=0)
    ax.axhline(1 / 3, color=MUTED, linewidth=1, linestyle=(0, (4, 3)), zorder=0)
    ax.text(len(table) - 0.5, 1 / 3 + 0.01, "hasard (33 %)", ha="right", fontsize=8, color=MUTED)
    ax.text(-0.5, hi + 0.01, f"moyenne par sujet {table.par_sujet.mean():.0%}, IC 95 % [{lo:.0%} ; {hi:.0%}]",
            fontsize=8, color=BLUE)
    ax.set_xticks(x, [f"S{s}" for s in table.index], fontsize=8)
    ax.set_xlabel("Sujet (trié par score en découpage par sujet)")
    ax.set_ylabel("Accuracy équilibrée (SVM)")
    ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    above = int((table.par_sujet > 1 / 3).sum())
    ax.set_title(f"Par sujet, le score va de {table.par_sujet.min():.0%} à {table.par_sujet.max():.0%} ; "
                 f"{above} sujets sur {len(table)} au-dessus du hasard",
                 loc="left", fontsize=11, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "j3_par_sujet.png", dpi=200)
    plt.close(fig)


def sensitivity(features: pd.DataFrame) -> pd.DataFrame:
    """Découpage par sujet, avec puis sans les 7 séances à marqueurs erronés (ADR 0002)."""
    rows = []
    for label, data in (("tous les essais", features),
                        ("sans les 7 séances", features[~features.flagged_markers])):
        X, y, g = data[ALL_FEATURES].to_numpy(), data["level"].to_numpy(), data["subject"].to_numpy()
        for model in ("logreg", "svm"):
            ba = per_subject_balanced_accuracy(cross_validate(X, y, g, "subject", model))
            lo, hi = bootstrap_ci(ba.values)
            rows.append({"jeu": label, "model": model, "n_essais": len(data),
                         "ba_mean": ba.mean(), "ci_low": lo, "ci_high": hi, "_ba": ba})
    out = pd.DataFrame(rows)
    for model in ("logreg", "svm"):
        a, b = (out[(out.model == model) & (out.jeu == j)]["_ba"].iloc[0] for j in out.jeu.unique())
        diff = (b - a).dropna()
        out.loc[out.model == model, "wilcoxon_p"] = wilcoxon(diff).pvalue if (diff != 0).any() else 1.0
    return out.drop(columns="_ba")


def main() -> None:
    scores = pd.read_csv(RES / "baseline_scores.csv")
    preds = pd.read_csv(RES / "baseline_predictions.csv")
    per_subject = pd.read_csv(RES / "baseline_per_subject.csv")
    features = pd.read_csv(RES / "cache" / "features.csv")

    table = comparison_table(scores, preds)
    table.to_csv(RES / "reproduction_table.csv", index=False)
    print("Article contre reproduction (SVM RBF)\n")
    print(table.to_string(index=False, float_format=lambda v: f"{v:.3f}"))

    plot_confusions(scores, preds)
    subjects = per_subject_table(per_subject)
    subjects.to_csv(RES / "reproduction_per_subject.csv")
    plot_per_subject(subjects)
    print(f"\nPar sujet (SVM) : min {subjects.par_sujet.min():.3f}, max {subjects.par_sujet.max():.3f}, "
          f"sujets sous 40 % : {int((subjects.par_sujet < 0.40).sum())}")

    sens = sensitivity(features)
    sens.to_csv(RES / "sensitivity_scores.csv", index=False)
    print("\nAnalyse de sensibilité (découpage par sujet)\n")
    print(sens.to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    print(f"\nFigures : {FIG / 'j3_confusion.png'}, {FIG / 'j3_par_sujet.png'}")


if __name__ == "__main__":
    main()
