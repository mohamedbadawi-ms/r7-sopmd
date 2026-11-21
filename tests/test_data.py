"""Tests du chargement. Les tests marqués `needs_data` sont ignorés sans configs/local.yaml."""

import pytest

from r7.config import LOCAL_CONFIG
from r7.data import (
    LEVEL_ORDER,
    N_TRIAL,
    block_position,
    ecg_is_inverted,
    parse_stimulus,
)

needs_data = pytest.mark.skipif(not LOCAL_CONFIG.exists(), reason="configs/local.yaml absent")


# --- Sans les données ---------------------------------------------------------


@pytest.mark.parametrize(
    "name, expected",
    [
        ("NA_LQ_SD_C2.avi", ("bas", 2)),
        ("SA_HQ_HD_C9", ("moyen", 9)),
        ("5A_HQ_UD_C4.avi", ("haut", 4)),
    ],
)
def test_parse_stimulus(name, expected):
    assert parse_stimulus(name) == expected


@pytest.mark.parametrize("bad", ["XX_LQ_SD_C2.avi", "NA_LQ_SD.avi", "NA_LQ_SD_Cx.avi"])
def test_parse_stimulus_rejects_unknown_names(bad):
    with pytest.raises(ValueError):
        parse_stimulus(bad)


def test_block_position():
    assert [block_position(r) for r in range(1, 10)] == ["début"] * 3 + ["milieu"] * 3 + ["fin"] * 3
    with pytest.raises(ValueError):
        block_position(10)


def test_ecg_inverted_for_all_but_subject_4():
    assert not ecg_is_inverted(4)
    assert all(ecg_is_inverted(s) for s in range(1, 21) if s != 4)


# --- Avec les données ---------------------------------------------------------


@pytest.fixture(scope="module")
def trial_index():
    from r7.config import data_root
    from r7.data import load_trial_index

    return load_trial_index(data_root())


@needs_data
def test_trial_index_has_540_balanced_trials(trial_index):
    assert len(trial_index) == 540
    assert trial_index["trial_id"].is_unique
    # 9 essais par niveau et par sujet, 3 par niveau et par séance
    assert (trial_index.groupby(["subject", "level"]).size() == 9).all()
    assert (trial_index.groupby(["subject", "session", "level"]).size() == 3).all()
    assert set(trial_index["level"]) == set(LEVEL_ORDER)


@needs_data
def test_levels_are_presented_in_blocks(trial_index):
    # Dans chaque séance, les 3 essais d'un bloc partagent le même niveau
    per_block = trial_index.groupby(["subject", "session", "block_position"])["level"].nunique()
    assert (per_block == 1).all()


@needs_data
def test_each_sequence_seen_once_per_level(trial_index):
    counts = trial_index.groupby(["subject", "sequence", "level"]).size()
    assert (counts == 1).all() and len(counts) == 20 * 9 * 3


@needs_data
def test_ratings_are_on_1_to_9_scale(trial_index):
    q = trial_index[["q1", "q2", "q3", "q4", "q5"]]
    assert q.notna().all().all()
    assert ((q >= 1) & (q <= 9)).all().all()


@needs_data
def test_load_session_shapes():
    from r7.config import data_root
    from r7.data import load_session

    s = load_session(data_root(), subject=3, session="A")
    assert s.eeg.shape == (9, 257, N_TRIAL)
    assert s.bio.shape == (9, 8, N_TRIAL)
    assert s.impedances.shape == (257,)
    assert (s.eeg[:, 256] == 0).all()  # référence matérielle nulle
    assert len(s.markers) == 9


def _fake_events(label, segments, samples):
    """Tableau d'événements au format Net Station (4 x n, cellules objet)."""
    import numpy as np

    ev = np.empty((4, len(segments)), dtype=object)
    for j, (seg, smp) in enumerate(zip(segments, samples)):
        ev[0, j] = np.array([label])
        ev[1, j] = np.array([[smp * 4.0]])
        ev[2, j] = np.array([[float(seg)]])
        ev[3, j] = np.array([[float(smp)]])
    return ev


def test_marker_offsets_aligns_by_segment_when_a_din_is_missing():
    from r7.data import marker_offsets

    # DIN du segment 5 absent ; Tech_Markup complet à 2500
    din_segments = [1, 2, 3, 4, 6, 7, 8, 9]
    mat = {
        "DIN_1": _fake_events("FING", din_segments, [2510] * 8),
        "Tech_Markup": _fake_events("emg ", range(1, 10), [2500] * 9),
    }
    df = marker_offsets(mat)
    assert len(df) == 9
    assert df.loc[df["rank"] == 5, "din_sample"].isna().all()
    assert (df["offset_s"] == 0).all()  # la référence est Tech_Markup
    assert not df["unverified"].any()


def test_marker_offsets_flags_trial_without_any_marker():
    from r7.data import marker_offsets

    mat = {"DIN_1": _fake_events("FING", [1, 2, 3, 4, 5, 6, 7, 9], [2500] * 8)}
    df = marker_offsets(mat)
    assert df.loc[df["rank"] == 8, "unverified"].all()
    assert df["unverified"].sum() == 1
