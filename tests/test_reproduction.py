import pytest

from r7.reproduction import ARTICLE_CONFUSION, recalls


def test_article_confusion_matches_table_3():
    assert ARTICLE_CONFUSION.to_numpy().sum() == 540
    assert ARTICLE_CONFUSION.to_numpy().trace() == 299  # 55,37 %
    assert (ARTICLE_CONFUSION.sum(axis=1) == 180).all()


def test_article_recalls():
    r = recalls(ARTICLE_CONFUSION)
    assert r["bas"] == pytest.approx(110 / 180)
    assert r["moyen"] == pytest.approx(20 / 180)
    assert r["haut"] == pytest.approx(169 / 180)
