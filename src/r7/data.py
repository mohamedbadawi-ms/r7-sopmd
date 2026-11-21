"""Chargement de SoPMD Dataset1 : essais, labels, notes et signaux.

Vocabulaire : voir CONTEXT.md (sujet, séance, séquence, stimulus, essai, bloc).
Les sujets sont numérotés de 1 à 20, les séances notées "A", "B", "C" et les rangs
(position de l'essai dans sa séance) vont de 1 à 9.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io as sio

FS = 250  # Hz, toutes les voies
N_BASELINE = 2500  # 10 s de ligne de base
N_TRIAL = 17500  # 70 s = 10 s de ligne de base + 60 s de stimulus

SUBJECTS = tuple(range(1, 21))
SESSIONS = ("A", "B", "C")
LEVEL_ORDER = ("bas", "moyen", "haut")
BLOCK_POSITIONS = ("début", "milieu", "fin")

# Préfixe du nom de stimulus -> niveau d'immersion (README du jeu, tableau 1 de l'article)
LEVEL_PREFIXES = {"NA_LQ_SD": "bas", "SA_HQ_HD": "moyen", "5A_HQ_UD": "haut"}

# Indices 0-based des voies périphériques (README : 3e, 5e et 6e lignes)
ECG_CHANNEL = 2
RESP_CHEST_CHANNEL = 4
RESP_ABDOMEN_CHANNEL = 5

# Voie 257 de l'EEG = référence matérielle EGI (Cz), identiquement nulle
REFERENCE_CHANNEL = 256

# Séances dont les marqueurs FING sont signalés comme erronés par le README du jeu
FLAGGED_SESSIONS = frozenset(
    {(1, "A"), (1, "C"), (2, "A"), (2, "C"), (4, "B"), (17, "C"), (18, "B")}
)


# --- Fonctions pures (testées sans les données) -------------------------------


def parse_stimulus(name: str) -> tuple[str, int]:
    """Renvoie (niveau, numéro de séquence) pour un nom tel que '5A_HQ_UD_C4.avi'."""
    stem = name.strip().removesuffix(".avi")
    prefix, _, seq = stem.rpartition("_C")
    if prefix not in LEVEL_PREFIXES or not seq.isdigit():
        raise ValueError(f"Nom de stimulus inattendu : {name!r}")
    return LEVEL_PREFIXES[prefix], int(seq)


def block_position(rank: int) -> str:
    """Position du bloc dans la séance à partir du rang de l'essai (1 à 9)."""
    if not 1 <= rank <= 9:
        raise ValueError(f"Rang hors de 1..9 : {rank}")
    return BLOCK_POSITIONS[(rank - 1) // 3]


def ecg_is_inverted(subject: int) -> bool:
    """L'ECG est inversé pour tous les sujets sauf SOP4 (README du jeu)."""
    return subject != 4


def session_path(root: Path, subject: int, session: str) -> Path:
    tag = f"SOP{subject:02d}"
    return root / "EEG_ECG_Respiration_data" / tag / f"{tag}_S{session}.seg.mat"


# --- Index des essais (labels et notes, sans les signaux) ---------------------


def load_permutations(root: Path) -> pd.DataFrame:
    """Ordre de présentation : une ligne par essai (sujet, séance, rang, stimulus)."""
    rows = []
    for session in SESSIONS:
        mat = sio.loadmat(root / "Stimuli" / "Permutations" / f"Permutations{session}.mat")
        perm = mat["Permutations"]  # 9 rangs x 20 sujets
        for s_idx, subject in enumerate(SUBJECTS):
            for r_idx in range(9):
                stimulus = str(perm[r_idx, s_idx][0]).removesuffix(".avi")
                level, sequence = parse_stimulus(stimulus)
                rows.append(
                    {
                        "subject": subject,
                        "session": session,
                        "rank": r_idx + 1,
                        "stimulus": stimulus,
                        "level": level,
                        "sequence": sequence,
                        "block_position": block_position(r_idx + 1),
                    }
                )
    return pd.DataFrame(rows)


def load_ratings(root: Path) -> pd.DataFrame:
    """Notes subjectives Q1 à Q5 : une ligne par essai, dans l'ordre de présentation.

    Q1 contenu apprécié, Q2 qualité vidéo, Q3 audio, Q4 immersion ressentie,
    Q5 conscience de l'environnement (échelle de 1 à 9).
    """
    path = root / "SubjectiveRatings" / "SubjectiveRatings.xlsx"
    rows = []
    for subject in SUBJECTS:
        sheet = pd.read_excel(path, sheet_name=f"SOP{subject}", header=None)
        block = sheet.iloc[6:33, 1:7]  # 27 essais ; colonnes : stimulus, Q1..Q5
        for i, (_, r) in enumerate(block.iterrows()):
            rows.append(
                {
                    "subject": subject,
                    "session": SESSIONS[i // 9],
                    "rank": i % 9 + 1,
                    "rating_stimulus": str(r.iloc[0]).strip().removesuffix(".avi"),
                    **{f"q{k}": float(r.iloc[k]) for k in range(1, 6)},
                }
            )
    return pd.DataFrame(rows)


def load_trial_index(root: Path) -> pd.DataFrame:
    """Les 540 essais avec leurs labels, notes et drapeaux. Vérifie la cohérence des sources."""
    perm = load_permutations(root)
    ratings = load_ratings(root)
    index = perm.merge(ratings, on=["subject", "session", "rank"], how="left", validate="1:1")
    mismatch = index[index["stimulus"] != index["rating_stimulus"]]
    if len(mismatch):
        raise ValueError(
            "Ordre des notes différent de l'ordre de présentation pour :\n"
            + mismatch[["subject", "session", "rank", "stimulus", "rating_stimulus"]].to_string()
        )
    index = index.drop(columns="rating_stimulus")
    index["flagged_markers"] = [
        (s, se) in FLAGGED_SESSIONS for s, se in zip(index["subject"], index["session"])
    ]
    index["trial_id"] = [
        f"S{s:02d}{se}{r}" for s, se, r in zip(index["subject"], index["session"], index["rank"])
    ]
    return index[["trial_id", *[c for c in index.columns if c != "trial_id"]]]


# --- Signaux -------------------------------------------------------------------


@dataclass
class SessionData:
    """Signaux bruts d'une séance. Axe 0 = rang de l'essai - 1."""

    subject: int
    session: str
    eeg: np.ndarray  # (9, 257, 17500) µV, float32, voie 257 = référence nulle
    bio: np.ndarray  # (9, 8, 17500), ECG en ECG_CHANNEL, respiration en RESP_*_CHANNEL
    impedances: np.ndarray  # (257,) kΩ ; valide si < 50
    markers: pd.DataFrame  # voir marker_offsets


def _events(mat: dict, key: str) -> np.ndarray:
    """Échantillon du marqueur de chaque essai (rangs 1 à 9), NaN si le marqueur manque.

    Tableau d'événements Net Station : ligne 3 = numéro de segment (essai),
    ligne 4 = échantillon dans le segment. Un marqueur peut manquer : on aligne
    donc par numéro de segment, pas par position dans la liste.
    """
    samples = np.full(9, np.nan)
    if key not in mat:
        return samples
    ev = mat[key]
    for j in range(ev.shape[1]):
        segment = int(np.asarray(ev[2, j]).ravel()[0])
        samples[segment - 1] = float(np.asarray(ev[3, j]).ravel()[0])
    return samples


def marker_offsets(mat: dict) -> pd.DataFrame:
    """Décalage entre le début de stimulus supposé par le découpage (échantillon 2500)
    et le marqueur de référence : Tech_Markup s'il existe (séances corrigées), sinon DIN_1.

    offset_s est NaN quand aucun marqueur n'existe pour l'essai : son découpage
    ne peut pas être vérifié (colonne `unverified`).
    """
    din = _events(mat, "DIN_1")
    tech = _events(mat, "Tech_Markup")
    has_tech = "Tech_Markup" in mat
    reference = np.where(np.isnan(tech), din, tech) if has_tech else din
    offset = (reference - N_BASELINE) / FS
    return pd.DataFrame(
        {
            "rank": np.arange(1, 10),
            "din_sample": din,
            "tech_sample": tech,
            "offset_s": offset,
            "din_vs_reference_s": (din - reference) / FS,
            "unverified": np.isnan(offset),
        }
    )


def load_session(root: Path, subject: int, session: str) -> SessionData:
    mat = sio.loadmat(session_path(root, subject, session))
    seg_key = next(k for k in mat if k.endswith("seg"))
    seg = mat[seg_key]
    if seg.shape != (3, 9):
        raise ValueError(f"{seg_key} : forme {seg.shape}, attendu (3, 9)")
    eeg = np.stack([seg[0, j] for j in range(9)]).astype(np.float32)
    bio = np.stack([seg[2, j] for j in range(9)]).astype(np.float32)
    if eeg.shape[1:] != (257, N_TRIAL) or bio.shape[1:] != (8, N_TRIAL):
        raise ValueError(f"{seg_key} : formes inattendues {eeg.shape} / {bio.shape}")
    return SessionData(
        subject=subject,
        session=session,
        eeg=eeg,
        bio=bio,
        impedances=mat["Impedances_0"].ravel().astype(np.float32),
        markers=marker_offsets(mat),
    )
