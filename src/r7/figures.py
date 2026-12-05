"""Régénère chaque figure et le tableau principal du rapport, sans réentraîner aucun modèle.

Usage (soutenance : « régénérer une figure tirée au sort ») :
    python -m r7.figures list          liste des figures disponibles
    python -m r7.figures <nom>         redessine une figure, par exemple : python -m r7.figures j3_par_sujet
    python -m r7.figures all           redessine toutes les figures
    python -m r7.figures tableau       affiche le tableau principal

Tout est lu dans results/ (fichiers versionnés), en quelques secondes. Seule l'étape
`python -m r7.figures prepare` lit les données et le cache de r7.eda : elle est lancée une
fois par r7.run_all pour produire les deux fichiers d'exploration utilisés ici.
"""

from __future__ import annotations

import sys
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from r7.config import REPO_ROOT

RES = REPO_ROOT / "results"
FIG = REPO_ROOT / "figures"
LEVELS = ["bas", "moyen", "haut"]
LEVEL_COLORS = {"bas": "#6da7ec", "moyen": "#2a78d6", "haut": "#104281"}
GRID, INK, MUTED = "#e6e6e3", "#0b0b0b", "#52514e"


# --- Préparation (lit les données une fois) -------------------------------------


def prepare() -> None:
    """Exporte les résumés d'exploration dans results/ (petits fichiers versionnés)."""
    from r7.config import data_root
    from r7.data import load_trial_index

    index = load_trial_index(data_root())
    q4 = index.groupby(["subject", "level"])["q4"].mean().rename("q4_moyenne").reset_index()
    q4.to_csv(RES / "eda_q4_by_subject.csv", index=False)

    spec = np.load(RES / "cache" / "eda_spectra.npz")
    f, stim, base = spec["freqs"], spec["stim"], spec["base"]
    occ = [list(spec["channels"]).index(c) for c in ("O1", "O2")]
    keep = (f >= 3) & (f <= 47)
    log_stim = np.log10(stim[:, occ][:, :, keep].mean(axis=1))
    log_ratio = (np.log10(stim[:, occ][:, :, keep]) - np.log10(base[:, occ][:, :, keep])).mean(axis=1)
    order = index.sort_values(["subject", "session", "rank"]).reset_index(drop=True)  # ordre de r7.eda
    rows = []
    for lvl in LEVELS:
        m = (order["level"] == lvl).to_numpy()
        subj = order.loc[m, "subject"].to_numpy()
        s = pd.DataFrame(log_stim[m]).groupby(subj).mean().mean().to_numpy()
        r = pd.DataFrame(log_ratio[m]).groupby(subj).mean().mean().to_numpy()
        rows += [{"freq": fr, "level": lvl, "log_stim": a, "log_ratio": b} for fr, a, b in zip(f[keep], s, r)]
    pd.DataFrame(rows).to_csv(RES / "eda_spectra_by_level.csv", index=False)
    print("Résumés d'exploration écrits dans results/ (eda_q4_by_subject.csv, eda_spectra_by_level.csv)")


# --- Figures (lisent seulement results/) ------------------------------------------


def _style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color=GRID, linewidth=0.6)


def eda_q4() -> None:
    q4 = pd.read_csv(RES / "eda_q4_by_subject.csv").pivot(index="subject", columns="level", values="q4_moyenne")[LEVELS]
    fig, ax = plt.subplots(figsize=(6, 4))
    x = np.arange(3)
    for _, row in q4.iterrows():
        ax.plot(x, row.values, color="#b9b8b3", linewidth=1, zorder=1)
    for i, lvl in enumerate(LEVELS):
        ax.scatter(np.full(len(q4), i), q4[lvl], s=28, color=LEVEL_COLORS[lvl], edgecolor="white", linewidth=1.5, zorder=2)
        ax.plot([i - 0.18, i + 0.18], [q4[lvl].mean()] * 2, color="#1f1f1d", linewidth=2, zorder=3)
    ax.set_xticks(x, LEVELS)
    ax.set_ylim(1, 9)
    ax.set_ylabel("Note d'immersion Q4 (moyenne par sujet, 1 à 9)")
    ax.set_title(f"Note moyenne : bas {q4['bas'].mean():.1f}, moyen {q4['moyen'].mean():.1f}, "
                 f"haut {q4['haut'].mean():.1f}", loc="left", fontsize=11)
    _style(ax)
    fig.tight_layout()
    fig.savefig(FIG / "eda_q4_par_niveau.png", dpi=200)
    plt.close(fig)


def eda_spectres() -> None:
    spec = pd.read_csv(RES / "eda_spectra_by_level.csv")
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    for lvl in LEVELS:
        d = spec[spec.level == lvl]
        axes[0].plot(d.freq, d.log_stim, color=LEVEL_COLORS[lvl], linewidth=2, label=lvl)
        axes[1].plot(d.freq, d.log_ratio, color=LEVEL_COLORS[lvl], linewidth=2, label=lvl)
    axes[0].set(xlabel="Fréquence (Hz)", ylabel="log10 puissance (µV²/Hz)", title="Pendant la vidéo")
    axes[1].set(xlabel="Fréquence (Hz)", ylabel="log10 (vidéo / ligne de base)", title="Rapport à la ligne de base")
    axes[1].axhline(0, color="#8a8984", linewidth=1)
    for ax in axes:
        for b in (4, 8, 13, 30):
            ax.axvline(b, color="#d7d6d1", linewidth=0.8, zorder=0)
        _style(ax)
    axes[0].legend(title="Niveau", frameon=False)
    fig.suptitle("Spectres O1/O2 moyens par niveau (20 sujets)", x=0.01, ha="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(FIG / "eda_spectres_o1o2.png", dpi=200)
    plt.close(fig)


def j3_confusion() -> None:
    from r7.reproduction import plot_confusions

    plot_confusions(pd.read_csv(RES / "baseline_scores.csv"), pd.read_csv(RES / "baseline_predictions.csv"))


def j3_par_sujet() -> None:
    from r7.reproduction import per_subject_table, plot_per_subject

    plot_per_subject(per_subject_table(pd.read_csv(RES / "baseline_per_subject.csv")))


def j4_extension() -> None:
    from r7.j4 import plot_extension

    plot_extension(pd.read_csv(RES / "j4_exp3_rating.csv", index_col="subject"))


FIGURES = {
    "eda_q4": (eda_q4, "eda_q4_par_niveau.png"),
    "eda_spectres": (eda_spectres, "eda_spectres_o1o2.png"),
    "j3_confusion": (j3_confusion, "j3_confusion.png"),
    "j3_par_sujet": (j3_par_sujet, "j3_par_sujet.png"),
    "j4_extension": (j4_extension, "j4_extension.png"),
}


def main_table(s: pd.DataFrame) -> pd.DataFrame:
    """Tableau principal : l'échelle de modèles dans les deux découpages (une ligne par modèle)."""
    subj = s[s.scheme == "subject"].set_index("model")
    art = s[s.scheme == "article"].groupby("model")
    out = pd.DataFrame({
        "par sujet (BA moyenne)": subj.ba_mean,
        "IC 95 %": pd.Series([f"[{lo:.3f} ; {hi:.3f}]" for lo, hi in zip(subj.ci_low, subj.ci_high)],
                             index=subj.index),
        "comme l'article (BA moyenne)": art.ba_mean.mean(),
        "écart type (5 graines)": art.ba_mean.std(),
    })
    return out.loc[["majority", "stump", "logreg", "svm"]]


def tableau() -> None:
    s = pd.read_csv(RES / "baseline_scores.csv")
    out = main_table(s)
    print("Tableau principal – accuracy équilibrée par sujet, 20 sujets (results/baseline_scores.csv)\n")
    print(out.to_string(float_format=lambda v: f"{v:.3f}"))
    print(f"\nArticle (tableau 3) : accuracy globale 0,554 ; nous, comme l'article : "
          f"{s[(s.scheme == 'article') & (s.model == 'svm')].pooled_accuracy.mean():.3f}")


def main(argv: list[str] | None = None) -> None:
    args = sys.argv[1:] if argv is None else argv
    if not args or args[0] == "list":
        print("Figures disponibles :", ", ".join(FIGURES), "\nAutres : all, tableau, prepare")
        return
    name = args[0]
    if name == "prepare":
        prepare()
    elif name == "tableau":
        tableau()
    elif name == "all":
        for key, (fn, fname) in FIGURES.items():
            fn()
            print(f"{key:14s} -> figures/{fname}")
    elif name in FIGURES:
        t = time.perf_counter()
        fn, fname = FIGURES[name]
        fn()
        print(f"figures/{fname} régénérée en {time.perf_counter() - t:.1f} s (sans réentraînement)")
    else:
        raise SystemExit(f"Figure inconnue : {name!r}. Disponibles : {', '.join(FIGURES)}")


if __name__ == "__main__":
    main()
