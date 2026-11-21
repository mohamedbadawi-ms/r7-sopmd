"""Vérifie le découpage des 60 séances et applique la règle de l'ADR 0002.

Usage : python -m r7.check_markers
Écrit results/marker_offsets.csv (une ligne par essai) et affiche les séances exclues.
"""

from __future__ import annotations

import time

import pandas as pd
import scipy.io as sio

from r7.config import REPO_ROOT, data_root
from r7.data import FLAGGED_SESSIONS, SESSIONS, SUBJECTS, marker_offsets, session_path

THRESHOLD_S = 1.0  # ADR 0002, fixé avant de voir les données


def main() -> None:
    root = data_root()
    frames = []
    t0 = time.perf_counter()
    for subject in SUBJECTS:
        for session in SESSIONS:
            mat = sio.loadmat(
                session_path(root, subject, session),
                variable_names=["DIN_1", "Tech_Markup"],
            )
            df = marker_offsets(mat)
            df.insert(0, "session", session)
            df.insert(0, "subject", subject)
            df["flagged_markers"] = (subject, session) in FLAGGED_SESSIONS
            frames.append(df)
    table = pd.concat(frames, ignore_index=True)

    out = REPO_ROOT / "results" / "marker_offsets.csv"
    table.to_csv(out, index=False)

    worst = table.groupby(["subject", "session", "flagged_markers"])["offset_s"].apply(
        lambda s: s.abs().max()
    )
    excluded = worst[worst > THRESHOLD_S]
    print(f"{len(table)} essais lus en {time.perf_counter() - t0:.1f} s -> {out}")
    print("\nSéances signalées par le README (décalage max |offset_s|, DIN max |écart|) :")
    flagged = table[table["flagged_markers"]].groupby(["subject", "session"])
    print(
        flagged.agg(
            offset_max_s=("offset_s", lambda s: s.abs().max()),
            din_ecart_max_s=("din_vs_reference_s", lambda s: s.abs().max()),
        ).to_string()
    )
    print(f"\nSéances exclues (décalage > {THRESHOLD_S} s) : {len(excluded)}")
    for (subject, session, _), value in excluded.items():
        print(f"  SOP{subject:02d}_S{session} : {value:.3f} s")

    missing_din = table[table["din_sample"].isna()]
    print(f"\nEssais sans marqueur DIN_1 : {len(missing_din)}")
    for _, r in missing_din.iterrows():
        print(f"  SOP{r.subject:02d}_S{r.session} rang {r['rank']}")
    unverified = table[table["unverified"]]
    print(f"Essais sans aucun marqueur (découpage invérifiable) : {len(unverified)}")
    for _, r in unverified.iterrows():
        print(f"  SOP{r.subject:02d}_S{r.session} rang {r['rank']}")


if __name__ == "__main__":
    main()
