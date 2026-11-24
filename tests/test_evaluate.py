"""Tests de l'évaluation : découpages, absence de fuite de sujet, métriques."""

import numpy as np
import pandas as pd
import pytest

from r7.evaluate import (
    MODELS,
    bootstrap_ci,
    cross_validate,
    make_splits,
    per_subject_balanced_accuracy,
)


@pytest.fixture
def toy():
    """20 sujets x 27 essais, 3 classes équilibrées par sujet, 5 features."""
    rng = np.random.default_rng(0)
    subjects = np.repeat(np.arange(1, 21), 27)
    y = np.tile(np.repeat(["bas", "moyen", "haut"], 9), 20)
    X = rng.normal(size=(540, 5))
    X[:, 0] += (y == "haut") * 2.0  # une feature informative
    return X, y, subjects


def test_subject_split_never_shares_a_subject(toy):
    X, y, subjects = toy
    folds = list(make_splits("subject", y, subjects))
    assert len(folds) == 10
    for train, test in folds:
        assert set(subjects[train]).isdisjoint(subjects[test])
        assert len(set(subjects[test])) == 2
    # chaque essai est testé exactement une fois
    tested = np.concatenate([test for _, test in folds])
    assert sorted(tested) == list(range(540))


def test_article_split_mixes_subjects_and_is_stratified(toy):
    X, y, subjects = toy
    folds = list(make_splits("article", y, subjects, seed=0))
    assert len(folds) == 10
    train, test = folds[0]
    assert not set(subjects[train]).isdisjoint(subjects[test])  # le mélange existe bien
    counts = pd.Series(y[test]).value_counts()
    assert counts.max() - counts.min() <= 1


def test_article_split_depends_on_seed(toy):
    X, y, subjects = toy
    a = next(iter(make_splits("article", y, subjects, seed=0)))[1]
    b = next(iter(make_splits("article", y, subjects, seed=1)))[1]
    assert not np.array_equal(a, b)


def test_unknown_scheme_is_refused(toy):
    X, y, subjects = toy
    with pytest.raises(ValueError):
        list(make_splits("au_hasard", y, subjects))


def test_per_subject_balanced_accuracy():
    pred = pd.DataFrame(
        {
            "subject": [1, 1, 1, 2, 2, 2],
            "y_true": ["bas", "moyen", "haut"] * 2,
            "y_pred": ["bas", "moyen", "haut", "bas", "bas", "bas"],
        }
    )
    ba = per_subject_balanced_accuracy(pred)
    assert ba[1] == pytest.approx(1.0)
    assert ba[2] == pytest.approx(1 / 3)


def test_bootstrap_ci_contains_mean_and_is_reproducible():
    values = np.linspace(0.3, 0.6, 20)
    lo, hi = bootstrap_ci(values, seed=0)
    assert lo < values.mean() < hi
    assert (lo, hi) == bootstrap_ci(values, seed=0)


@pytest.mark.parametrize("model", ["majority", "stump", "logreg"])
def test_cross_validate_returns_one_prediction_per_trial(toy, model):
    X, y, subjects = toy
    pred = cross_validate(X, y, subjects, scheme="subject", model=model)
    assert len(pred) == 540 and pred["trial"].is_unique
    assert set(pred.columns) >= {"trial", "subject", "fold", "y_true", "y_pred"}


def test_informative_feature_beats_chance_and_majority_is_chance(toy):
    X, y, subjects = toy
    logreg = per_subject_balanced_accuracy(cross_validate(X, y, subjects, "subject", "logreg"))
    majority = per_subject_balanced_accuracy(cross_validate(X, y, subjects, "subject", "majority"))
    assert majority.mean() == pytest.approx(1 / 3)
    assert logreg.mean() > 0.45


def test_models_ladder_is_complete():
    assert list(MODELS) == ["majority", "stump", "logreg", "svm"]
