"""Prétraitement EEG : re-référencement moyen, 19 voies 10-20, filtre 3-47 Hz.

Toutes les opérations sont internes à une séance et n'utilisent pas les labels :
elles ne peuvent pas créer de fuite entre apprentissage et test.
"""

from __future__ import annotations

import numpy as np
from scipy.signal import butter, sosfiltfilt

from r7.channels import IMPEDANCE_MAX_KOHM, INDEX_1020
from r7.data import FS, REFERENCE_CHANNEL

BAND_HZ = (3.0, 47.0)  # article, p. 3 : Butterworth d'ordre 4
FILTER_ORDER = 4


def good_channels(impedances: np.ndarray) -> np.ndarray:
    """Masque des 257 voies valides (impédance < 50 kΩ). La référence est toujours valide."""
    good = np.asarray(impedances) < IMPEDANCE_MAX_KOHM
    good[REFERENCE_CHANNEL] = True
    return good


def average_reference(eeg: np.ndarray, good: np.ndarray) -> np.ndarray:
    """Soustrait, à chaque instant, la moyenne des voies valides (axe -2 = voies).

    La voie de référence (nulle) fait partie de la moyenne : après l'opération,
    elle porte le potentiel de Cz par rapport à la moyenne.
    """
    mean = eeg[..., good, :].mean(axis=-2, keepdims=True)
    return eeg - mean


def pick_1020(eeg: np.ndarray) -> np.ndarray:
    """Garde les 19 voies 10-20 dans l'ordre de r7.channels.CHANNELS_1020."""
    return eeg[..., list(INDEX_1020), :]


def bandpass(x: np.ndarray, band: tuple[float, float] = BAND_HZ) -> np.ndarray:
    """Butterworth d'ordre 4 à phase nulle (aller-retour), sur le dernier axe.

    Hors ligne, le filtre aller-retour est permis : on n'a pas de contrainte de
    causalité. La moyenne est retirée avant, car les signaux bruts ont un fort décalage continu.
    """
    sos = butter(FILTER_ORDER, band, btype="band", fs=FS, output="sos")
    x = x - x.mean(axis=-1, keepdims=True)
    return sosfiltfilt(sos, x, axis=-1)


def preprocess_eeg(eeg: np.ndarray, impedances: np.ndarray) -> np.ndarray:
    """(9, 257, n) bruts -> (9, 19, n) re-référencés, filtrés 3-47 Hz."""
    ref = average_reference(eeg, good_channels(impedances))
    return bandpass(pick_1020(ref)).astype(np.float32)
