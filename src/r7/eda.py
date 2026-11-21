"""Exploration : qualité des séances et spectres descriptifs.

Usage : python -m r7.eda
Écrit results/session_quality.csv et results/cache/eda_spectra.npz (non versionné).
Ces sorties sont descriptives : aucun choix de features ne doit être réglé en les regardant.
"""

from __future__ import annotations

import time

import numpy as np
import pandas as pd
from scipy.signal import butter, sosfiltfilt, welch
from scipy.stats import skew

from r7.channels import CHANNELS_1020, IMPEDANCE_MAX_KOHM, INDEX_1020
from r7.config import REPO_ROOT, data_root
from r7.data import (
    ECG_CHANNEL,
    FS,
    N_BASELINE,
    SESSIONS,
    SUBJECTS,
    ecg_is_inverted,
    load_session,
)
from r7.preprocess import preprocess_eeg

WELCH_NPERSEG = 2 * FS  # fenêtres de 2 s : résolution de 0,5 Hz


def ecg_skewness(ecg: np.ndarray) -> float:
    """Asymétrie de l'ECG filtré 5-30 Hz. Pics R vers le haut -> asymétrie positive."""
    sos = butter(4, (5, 30), btype="band", fs=FS, output="sos")
    x = sosfiltfilt(sos, ecg - ecg.mean(axis=-1, keepdims=True), axis=-1)
    return float(skew(x.ravel()))


def session_quality(sd) -> dict:
    imp = sd.impedances[:256]
    bad = imp >= IMPEDANCE_MAX_KOHM
    bad_1020 = [n for n, i in zip(CHANNELS_1020, INDEX_1020) if i < 256 and bad[i]]
    flat = int((sd.eeg[:, :256].std(axis=-1) == 0).any(axis=0).sum())
    sk = ecg_skewness(sd.bio[:, ECG_CHANNEL])
    return {
        "subject": sd.subject,
        "session": sd.session,
        "n_bad_impedance": int(bad.sum()),
        "bad_1020": " ".join(bad_1020),
        "n_flat_channels": flat,
        "ecg_skewness": round(sk, 3),
        "ecg_inverted_observed": sk < 0,
        "ecg_inverted_readme": ecg_is_inverted(sd.subject),
    }


def stimulus_spectra(eeg_1020: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Spectres de Welch (9 essais, 19 voies, fréquences) pour la vidéo et la ligne de base."""
    f, p_stim = welch(eeg_1020[..., N_BASELINE:], fs=FS, nperseg=WELCH_NPERSEG, axis=-1)
    _, p_base = welch(eeg_1020[..., :N_BASELINE], fs=FS, nperseg=WELCH_NPERSEG, axis=-1)
    return f, p_stim.astype(np.float32), p_base.astype(np.float32)


def main() -> None:
    root = data_root()
    rows, stim, base = [], [], []
    t0 = time.perf_counter()
    for subject in SUBJECTS:
        for session in SESSIONS:
            t = time.perf_counter()
            sd = load_session(root, subject, session)
            q = session_quality(sd)
            f, ps, pb = stimulus_spectra(preprocess_eeg(sd.eeg, sd.impedances))
            q["seconds"] = round(time.perf_counter() - t, 2)
            rows.append(q)
            stim.append(ps)
            base.append(pb)
            print(f"SOP{subject:02d}_S{session} : {q['seconds']} s", flush=True)
    quality = pd.DataFrame(rows)
    quality.to_csv(REPO_ROOT / "results" / "session_quality.csv", index=False)
    cache = REPO_ROOT / "results" / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    # Ordre des essais : sujet, séance, rang (comme load_trial_index)
    np.savez_compressed(
        cache / "eda_spectra.npz",
        freqs=f,
        stim=np.concatenate(stim),
        base=np.concatenate(base),
        channels=np.array(CHANNELS_1020),
    )
    print(f"\n60 séances en {time.perf_counter() - t0:.0f} s")
    print(quality.drop(columns="seconds").to_string(index=False))


if __name__ == "__main__":
    main()
