import pandas as pd

from r7.figures import FIGURES, main_table


def test_main_table_keeps_each_interval_on_its_own_model():
    rows = []
    for i, model in enumerate(["majority", "stump", "logreg", "svm"]):
        rows.append({"scheme": "subject", "seed": 0, "model": model, "ba_mean": 0.3 + i / 10,
                     "ci_low": i, "ci_high": i + 0.5, "pooled_accuracy": 0.5})
        for seed in range(5):
            rows.append({"scheme": "article", "seed": seed, "model": model, "ba_mean": 0.3 + i / 10,
                         "ci_low": 0, "ci_high": 1, "pooled_accuracy": 0.5})
    table = main_table(pd.DataFrame(rows))
    assert list(table.index) == ["majority", "stump", "logreg", "svm"]
    assert table.loc["logreg", "IC 95 %"] == "[2.000 ; 2.500]"
    assert table.loc["svm", "par sujet (BA moyenne)"] == 0.6


def test_every_report_figure_is_registered():
    assert set(FIGURES) == {"eda_q4", "eda_spectres", "j3_confusion", "j3_par_sujet", "j4_extension"}
