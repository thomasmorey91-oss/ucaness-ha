"""Recopie les packages de pilotage dans l'intégration (custom_components/ucaness/packages_pilotage/).

L'assistant d'installation pose ces copies sur le Home Assistant (étape « Pilotage installé »).
À lancer après chaque modification de pilotage/packages/jarvis_{tarif,alertes,batterie}.yaml ;
tests/test_pose_pilotage.py échoue tant que les copies diffèrent.

    python tools/synchroniser_pilotage.py
"""
from __future__ import annotations

import importlib.util
import shutil
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
# Module chargé seul : l'intégration (custom_components/ucaness/__init__.py) demande Home Assistant.
_spec = importlib.util.spec_from_file_location("pose_pilotage", RACINE / "custom_components" / "ucaness" / "pose_pilotage.py")
_pose = importlib.util.module_from_spec(_spec)
sys.modules["pose_pilotage"] = _pose
_spec.loader.exec_module(_pose)
FICHIERS, SOURCE = _pose.FICHIERS, _pose.SOURCE

DEPOT = RACINE / "pilotage" / "packages"

if __name__ == "__main__":
    SOURCE.mkdir(exist_ok=True)
    for nom in FICHIERS:
        avant = (SOURCE / nom).read_bytes() if (SOURCE / nom).exists() else None
        shutil.copyfile(DEPOT / nom, SOURCE / nom)
        print(f"{nom} : {'inchangé' if avant == (DEPOT / nom).read_bytes() else 'recopié'}")
