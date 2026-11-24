"""Features par essai : EEG (puissances de bande), ECG (variabilité cardiaque), respiration.

Toutes les étapes sont internes à une séance ou à un essai et n'utilisent pas les labels :
le fichier de features peut donc être calculé une fois pour toutes, avant tout découpage.
Ce qui apprend sur les données (standardisation, hyperparamètres) se fait plus tard,
dans chaque pli (r7.evaluate).

Usage : python -m r7.features  ->  results/cache/features.csv (non versionné)
"""

from __future__ import annotations

import time

import mne
import numpy as np
import pandas as pd
from scipy.interpolate import interp1d
from scipy.signal import butter, find_peaks, sosfiltfilt, welch
from scipy.stats import skew

from r7.channels import CHANNELS_1020, IMPEDANCE_MAX_KOHM
from r7.config import REPO_ROOT, data_root
from r7.data import (
    ECG_CHANNEL,
    FS,
    N_BASELINE,
    RESP_ABDOMEN_CHANNEL,
    RESP_CHEST_CHANNEL,
    SESSIONS,
    SUBJECTS,
    load_session,
    load_trial_index,
)
from r7.preprocess import average_reference, bandpass, good_channels, pick_1020

# --- EEG ---------------------------------------------------------------------

BANDS = {"theta": (4.0, 8.0), "alpha": (8.0, 13.0), "beta": (13.0, 30.0), "gamma": (30.0, 47.0)}
WELCH_NPERSEG = 2 * FS  # fenêtres de 2 s, résolution 0,5 Hz


def band_powers(x: np.ndarray) -> np.ndarray:
    """Puissance par bande (somme du spectre de Welch) : (..., n) -> (..., 4)."""
    f, p = welch(x, fs=FS, nperseg=WELCH_NPERSEG, axis=-1)
    return np.stack([p[..., (f >= lo) & (f < hi)].sum(axis=-1) for lo, hi in BANDS.values()], axis=-1)


def eeg_log_ratio(eeg_1020: np.ndarray) -> np.ndarray:
    """log10(puissance vidéo / puissance ligne de base), par essai, voie et bande.

    (9, 19, n) -> (9, 19 * 4), dans l'ordre voie puis bande.
    """
    ratio = np.log10(band_powers(eeg_1020[..., N_BASELINE:])) - np.log10(
        band_powers(eeg_1020[..., :N_BASELINE])
    )
    return ratio.reshape(ratio.shape[0], -1)


EEG_FEATURES = [f"eeg_{ch}_{band}" for ch in CHANNELS_1020 for band in BANDS]

_MONTAGE = None


def interpolate_bad(eeg: np.ndarray, impedances: np.ndarray) -> np.ndarray:
    """Interpole (splines sphériques, MNE) les électrodes dont l'impédance dépasse 50 kΩ.

    Interne à la séance, sans labels. Entrée et sortie (9, 257, n), en référence moyenne.
    """
    bad = ~good_channels(impedances)
    if not bad.any():
        return eeg
    global _MONTAGE
    if _MONTAGE is None:
        _MONTAGE = mne.channels.make_standard_montage("GSN-HydroCel-257")
    info = mne.create_info(_MONTAGE.ch_names, FS, "eeg")
    info.set_montage(_MONTAGE)
    info["bads"] = [name for name, b in zip(_MONTAGE.ch_names, bad) if b]
    epochs = mne.EpochsArray(eeg * 1e-6, info, verbose="error")  # MNE attend des volts
    epochs.interpolate_bads(reset_bads=True, verbose="error")
    return epochs.get_data() * 1e6


def eeg_features(eeg: np.ndarray, impedances: np.ndarray) -> np.ndarray:
    ref = average_reference(eeg, good_channels(impedances))
    ref = interpolate_bad(ref, impedances)
    return eeg_log_ratio(bandpass(pick_1020(ref)))


# --- ECG ---------------------------------------------------------------------

RR_MIN_S, RR_MAX_S = 0.33, 1.5  # 40 à 180 battements par minute
HRV_FS = 4.0  # rééchantillonnage des RR (article, p. 3)
LF, HF = (0.03, 0.12), (0.12, 0.49)  # article, p. 3


def ecg_polarity(ecg: np.ndarray) -> int:
    """+1 si les pics R pointent vers le haut, -1 sinon (signe de l'asymétrie, 5-30 Hz).

    Décidé à partir des données, pas du README (faux pour SOP13). Pour un QRS biphasique
    (SOP14), les deux lobes donnent les mêmes instants de battement.
    """
    return 1 if skew(bandpass(ecg, (5.0, 30.0)).ravel()) >= 0 else -1


def r_peaks(ecg: np.ndarray, polarity: int) -> np.ndarray:
    """Instants (échantillons) des pics R : filtre 5-30 Hz, seuil à 40 % du 99e centile."""
    y = polarity * bandpass(ecg, (5.0, 30.0))
    peaks, _ = find_peaks(y, height=0.4 * np.percentile(y, 99), distance=int(RR_MIN_S * FS))
    return peaks


def hrv_features(ecg_stim: np.ndarray, polarity: int) -> dict:
    """Variabilité cardiaque sur les 60 s de vidéo (article : moyenne, variance, FC, LF, HF)."""
    peaks = r_peaks(ecg_stim, polarity)
    rr = np.diff(peaks) / FS
    plausible = (rr >= RR_MIN_S) & (rr <= RR_MAX_S)
    out = {"ecg_n_beats": len(peaks), "ecg_rr_implausible": int((~plausible).sum())}
    rr_ok = rr[plausible]
    if len(rr_ok) < 10:
        return out | {k: np.nan for k in ("hrv_mean_rr", "hrv_var_rr", "hrv_hr", "hrv_lf", "hrv_hf")}
    t = peaks[1:][plausible] / FS
    grid = np.arange(t[0], t[-1], 1 / HRV_FS)
    rr_4hz = interp1d(t, rr_ok, kind="cubic")(grid)
    f, p = welch(rr_4hz - rr_4hz.mean(), fs=HRV_FS, nperseg=min(len(grid), 240))
    df = f[1] - f[0]
    return out | {
        "hrv_mean_rr": rr_ok.mean(),
        "hrv_var_rr": rr_ok.var(),
        "hrv_hr": 60.0 / rr_ok.mean(),
        "hrv_lf": np.log10(p[(f >= LF[0]) & (f < LF[1])].sum() * df + 1e-12),
        "hrv_hf": np.log10(p[(f >= HF[0]) & (f < HF[1])].sum() * df + 1e-12),
    }


# --- Respiration -------------------------------------------------------------

RESP_BAND = (0.05, 1.0)
RESP_POWER = (0.1, 0.4)  # article, p. 3


def resp_features(resp_stim: np.ndarray, name: str) -> dict:
    """Fréquence respiratoire (cycles/min) et log-puissance 0,1-0,4 Hz sur les 60 s de vidéo.

    L'article débruite par ondelettes ; nous utilisons un filtre passe-bande (écart déclaré).
    """
    sos = butter(2, RESP_BAND, btype="band", fs=FS, output="sos")
    y = sosfiltfilt(sos, resp_stim - resp_stim.mean())
    peaks, _ = find_peaks(y, distance=int(1.5 * FS), prominence=0.3 * y.std())
    f, p = welch(y, fs=FS, nperseg=30 * FS)
    df = f[1] - f[0]
    return {
        f"resp_{name}_rate": len(peaks) * 60.0 / (len(y) / FS),
        f"resp_{name}_power": np.log10(
            p[(f >= RESP_POWER[0]) & (f < RESP_POWER[1])].sum() * df + 1e-12
        ),
    }


# --- Assemblage ----------------------------------------------------------------

PHYSIO_FEATURES = [
    "hrv_mean_rr", "hrv_var_rr", "hrv_hr", "hrv_lf", "hrv_hf",
    "resp_chest_rate", "resp_chest_power", "resp_abdomen_rate", "resp_abdomen_power",
]
ALL_FEATURES = EEG_FEATURES + PHYSIO_FEATURES


def session_features(sd) -> pd.DataFrame:
    eeg = eeg_features(sd.eeg, sd.impedances)
    pol = ecg_polarity(sd.bio[:, ECG_CHANNEL])
    rows = []
    for j in range(9):
        stim = slice(N_BASELINE, None)
        row = {"subject": sd.subject, "session": sd.session, "rank": j + 1, "ecg_polarity": pol}
        row |= dict(zip(EEG_FEATURES, eeg[j]))
        row |= hrv_features(sd.bio[j, ECG_CHANNEL, stim], pol)
        row |= resp_features(sd.bio[j, RESP_CHEST_CHANNEL, stim], "chest")
        row |= resp_features(sd.bio[j, RESP_ABDOMEN_CHANNEL, stim], "abdomen")
        row["n_bad_interpolated"] = int((sd.impedances >= IMPEDANCE_MAX_KOHM).sum())
        rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    root = data_root()
    t0 = time.perf_counter()
    frames = []
    for subject in SUBJECTS:
        for session in SESSIONS:
            t = time.perf_counter()
            frames.append(session_features(load_session(root, subject, session)))
            print(f"SOP{subject:02d}_S{session} : {time.perf_counter() - t:.1f} s", flush=True)
    feats = pd.concat(frames, ignore_index=True)
    table = load_trial_index(root).merge(feats, on=["subject", "session", "rank"], validate="1:1")
    out = REPO_ROOT / "results" / "cache" / "features.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out, index=False)
    print(f"\n{len(table)} essais, {len(ALL_FEATURES)} features, {time.perf_counter() - t0:.0f} s -> {out}")
    print("Polarité ECG par sujet (-1 = inversé) :")
    print(table.groupby("subject")["ecg_polarity"].first().to_string())
    print("Essais avec intervalles RR implausibles :", int((table["ecg_rr_implausible"] > 0).sum()))
    print("Valeurs manquantes par feature :", int(table[ALL_FEATURES].isna().sum().sum()))
    print(table.groupby("level")[["hrv_hr", "resp_chest_rate"]].mean().round(1))


if __name__ == "__main__":
    main()
