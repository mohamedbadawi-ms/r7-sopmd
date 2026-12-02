"""Les règles de conclusion de J4 doivent rester celles du pré-enregistrement."""

from r7.j4 import decide_extension, decide_mixing, decide_position


def test_mixing_rule_needs_both_gap_and_significance():
    assert decide_mixing(0.06, 0.01) == "le mélange des sujets gonfle le score"
    assert decide_mixing(0.04, 0.001) == "effet non démontré"  # écart trop petit
    assert decide_mixing(0.10, 0.20) == "effet non démontré"  # non significatif
    assert decide_mixing(0.05, 0.049) == "le mélange des sujets gonfle le score"  # 5 points inclus


def test_position_rule():
    assert decide_position(0.45, 0.01).startswith("les features contiennent")
    assert decide_position(0.30, 0.01).startswith("aucune")
    assert decide_position(0.40, 0.10).startswith("aucune")


def test_extension_rule():
    assert decide_extension(1.2, 1.4, 0.01).startswith("la physiologie apporte")
    assert decide_extension(1.5, 1.4, 0.01).startswith("la physiologie suit")
    assert decide_extension(1.2, 1.4, 0.20).startswith("la physiologie suit")
