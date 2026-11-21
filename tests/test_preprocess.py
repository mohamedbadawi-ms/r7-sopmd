import numpy as np

from r7.channels import CHANNELS_1020, EGI_1020, INDEX_1020
from r7.data import FS, REFERENCE_CHANNEL
from r7.preprocess import average_reference, bandpass, good_channels, pick_1020


def test_mapping_has_19_distinct_channels_and_cz_is_reference():
    assert len(CHANNELS_1020) == 19
    assert len(set(EGI_1020.values())) == 19
    assert EGI_1020["Cz"] - 1 == REFERENCE_CHANNEL
    assert all(0 <= i <= 256 for i in INDEX_1020)


def test_reference_channel_is_always_good():
    imp = np.full(257, 100.0)
    good = good_channels(imp)
    assert good[REFERENCE_CHANNEL] and good.sum() == 1


def test_average_reference_removes_common_signal_and_ignores_bad_channels():
    rng = np.random.default_rng(0)
    n = 1000
    common = rng.normal(size=n)
    eeg = np.tile(common, (257, 1)) + rng.normal(scale=0.01, size=(257, n))
    eeg[REFERENCE_CHANNEL] = 0.0
    eeg[5] += 1000.0  # voie défaillante
    good = np.ones(257, bool)
    good[5] = False
    out = average_reference(eeg, good)
    # Le signal commun disparaît des voies valides ; la référence prend -moyenne
    assert np.abs(out[good].mean(axis=0)).max() < 1e-9
    assert np.abs(out[10]).std() < 0.2
    # La voie exclue ne contamine pas la moyenne
    assert np.abs(out[20]).max() < 1.0


def test_pick_1020_order():
    eeg = np.arange(257)[:, None] * np.ones((1, 4))
    picked = pick_1020(eeg)
    assert picked.shape == (19, 4)
    assert list(picked[:, 0]) == [EGI_1020[c] - 1 for c in CHANNELS_1020]


def test_bandpass_keeps_10hz_and_removes_1hz_and_60hz():
    t = np.arange(20 * FS) / FS
    def gain(freq):
        x = np.sin(2 * np.pi * freq * t)
        y = bandpass(x)[FS:-FS]  # bords exclus
        return y.std() / x[FS:-FS].std()
    assert gain(10) > 0.95
    assert gain(1) < 0.1
    assert gain(60) < 0.1
