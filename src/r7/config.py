"""Lecture de la configuration locale (chemin des données)."""

from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
LOCAL_CONFIG = REPO_ROOT / "configs" / "local.yaml"


def data_root() -> Path:
    """Renvoie le dossier de Dataset1 indiqué dans configs/local.yaml."""
    if not LOCAL_CONFIG.exists():
        raise FileNotFoundError(
            "configs/local.yaml introuvable : copiez configs/local.example.yaml "
            "et indiquez le chemin de Dataset1."
        )
    with LOCAL_CONFIG.open(encoding="utf-8") as f:
        root = Path(yaml.safe_load(f)["data_root"])
    if not root.exists():
        raise FileNotFoundError(f"Le dossier de données n'existe pas : {root}")
    return root
