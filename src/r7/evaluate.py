"""Découpages, modèles et métriques (ADR 0001, carte section 3).

- "subject" : 10 plis de 2 sujets (GroupKFold). Découpage de la conclusion principale.
- "article" : 10 plis stratifiés, essais mélangés (StratifiedKFold). Comparaison au tableau 3.

Tout ce qui apprend sur les données (imputation, standardisation, choix de C et gamma)
est dans un Pipeline réajusté à chaque pli, sur l'apprentissage seulement. Le choix des
hyperparamètres se fait par validation croisée interne, regroupée par sujet elle aussi
pour le découpage "subject".
"""

from __future__ import annotations

from collections.abc import Iterator

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, GroupKFold, StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

N_FOLDS = 10
N_INNER_FOLDS = 5
LEVELS = ["bas", "moyen", "haut"]


def make_splits(scheme: str, y, groups, seed: int = 0) -> Iterator[tuple[np.ndarray, np.ndarray]]:
    y, groups = np.asarray(y), np.asarray(groups)
    X_dummy = np.zeros((len(y), 1))
    if scheme == "subject":
        yield from GroupKFold(n_splits=N_FOLDS).split(X_dummy, y, groups)
    elif scheme == "article":
        yield from StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=seed).split(X_dummy, y)
    else:
        raise ValueError(f"Découpage inconnu : {scheme!r} (attendu 'subject' ou 'article')")


def _pipeline(*steps):
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), *steps)


# Échelle de baselines (carte, section 5) : grille de recherche pour les modèles réglés
MODELS = {
    "majority": (make_pipeline(DummyClassifier(strategy="most_frequent")), None),
    "stump": (_pipeline(DecisionTreeClassifier(max_depth=1, random_state=0)), None),
    "logreg": (
        _pipeline(LogisticRegression(max_iter=5000)),
        {"logisticregression__C": [0.001, 0.01, 0.1, 1, 10]},
    ),
    "svm": (
        _pipeline(SVC(kernel="rbf")),
        {"svc__C": [0.1, 1, 10, 100], "svc__gamma": ["scale", 0.001, 0.01, 0.1]},
    ),
}


def _fit(model: str, X, y, groups, scheme: str, seed: int):
    from sklearn.base import clone

    estimator, grid = MODELS[model]
    estimator = clone(estimator)
    if grid is None:
        return estimator.fit(X, y)
    if scheme == "subject":
        inner = GroupKFold(n_splits=N_INNER_FOLDS)
        search = GridSearchCV(estimator, grid, cv=inner, scoring="balanced_accuracy", n_jobs=-1)
        return search.fit(X, y, groups=groups)
    inner = StratifiedKFold(n_splits=N_INNER_FOLDS, shuffle=True, random_state=seed)
    search = GridSearchCV(estimator, grid, cv=inner, scoring="balanced_accuracy", n_jobs=-1)
    return search.fit(X, y)


def cross_validate(X, y, groups, scheme: str, model: str, seed: int = 0) -> pd.DataFrame:
    """Une prédiction par essai (chaque essai est testé une seule fois)."""
    X, y, groups = np.asarray(X, float), np.asarray(y), np.asarray(groups)
    rows = []
    for fold, (train, test) in enumerate(make_splits(scheme, y, groups, seed)):
        if scheme == "subject":
            assert set(groups[train]).isdisjoint(groups[test]), "fuite de sujet"
        fitted = _fit(model, X[train], y[train], groups[train], scheme, seed)
        params = getattr(fitted, "best_params_", {})
        for i, p in zip(test, fitted.predict(X[test])):
            rows.append(
                {"trial": i, "subject": groups[i], "fold": fold, "y_true": y[i], "y_pred": p,
                 "params": str(params)}
            )
    return pd.DataFrame(rows).sort_values("trial").reset_index(drop=True)


def per_subject_balanced_accuracy(pred: pd.DataFrame) -> pd.Series:
    """Moyenne des rappels des classes présentes, calculée séparément pour chaque sujet."""

    def ba(df):
        return np.mean([(df.loc[df.y_true == c, "y_pred"] == c).mean() for c in df.y_true.unique()])

    return pred.groupby("subject")[["y_true", "y_pred"]].apply(ba)


def bootstrap_ci(values, n_boot: int = 10_000, seed: int = 0, level: float = 0.95):
    """IC de la moyenne par bootstrap sur les sujets (rééchantillonnage avec remise)."""
    values = np.asarray(values, float)
    rng = np.random.default_rng(seed)
    means = rng.choice(values, size=(n_boot, len(values)), replace=True).mean(axis=1)
    alpha = (1 - level) / 2
    lo, hi = np.quantile(means, [alpha, 1 - alpha])
    return float(lo), float(hi)


def confusion(pred: pd.DataFrame) -> pd.DataFrame:
    """Matrice de confusion cumulée (lignes = vrai, colonnes = prédit), comme le tableau 3."""
    return pd.crosstab(pred.y_true, pred.y_pred).reindex(index=LEVELS, columns=LEVELS, fill_value=0)
