"""Correspondance entre les électrodes EGI HydroCel 256 et les 19 voies 10-20.

Source : schéma fourni avec le jeu (`EEG_ECG_Respiration_data/HCGSNnetworkmap.jpg`),
où les positions 10-20 sont cerclées de vert et étiquetées. Ancienne nomenclature
sur le schéma : T3/T4/T5/T6 = T7/T8/P7/P8.

Exception : Fz n'est pas étiqueté sur le schéma. Nous prenons l'électrode 21, située
sur la ligne médiane entre Fpz (26) et FCz (15). Choix déclaré (ADR 0003).
Cz est la référence matérielle (voie 257, nulle avant re-référencement).
"""

from __future__ import annotations

# Nom 10-20 -> numéro d'électrode EGI (1 à 257) ; 257 = référence (Cz)
EGI_1020 = {
    "Fp1": 33,
    "Fp2": 19,
    "F7": 47,
    "F3": 41,
    "Fz": 21,  # non étiqueté sur le schéma : choix déclaré
    "F4": 214,
    "F8": 2,
    "T7": 69,
    "C3": 59,
    "Cz": 257,
    "C4": 183,
    "T8": 202,
    "P7": 95,
    "P3": 86,
    "Pz": 101,
    "P4": 162,
    "P8": 178,
    "O1": 124,
    "O2": 149,
}

CHANNELS_1020 = tuple(EGI_1020)

# Indices 0-based dans le tableau EEG (257 voies)
INDEX_1020 = tuple(EGI_1020[name] - 1 for name in CHANNELS_1020)

# Électrodes proches des yeux (README du jeu) : 31 entre les yeux
EOG_PROXY_ELECTRODE = 31

IMPEDANCE_MAX_KOHM = 50.0
