"""Textes produits par l'intégration : catalogue complet dans les sept langues, codes utilisés existants."""
from __future__ import annotations

import importlib.util
import json
import pathlib
import re
import sys
import types

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "ucaness"
_pkg = types.ModuleType("uctx")
_pkg.__path__ = [str(ROOT)]
sys.modules["uctx"] = _pkg
for _nom in ("textes", "ballon"):
    _spec = importlib.util.spec_from_file_location(f"uctx.{_nom}", ROOT / f"{_nom}.py")
    _m = importlib.util.module_from_spec(_spec)
    sys.modules[_spec.name] = _m
    _spec.loader.exec_module(_m)
T = sys.modules["uctx.textes"]
B = sys.modules["uctx.ballon"]
CAT = json.loads((ROOT / "donnees" / "textes.json").read_text(encoding="utf-8"))
PARAM = re.compile(r"\{(\w+)\}")


def test_sept_langues_memes_cles_memes_parametres():
    assert sorted(CAT) == sorted(T.LANGUES)
    for lang, textes in CAT.items():
        assert set(textes) == set(CAT["fr"]), lang
        for cle, modele in textes.items():
            assert modele.strip(), (lang, cle)
            assert set(PARAM.findall(modele)) == set(PARAM.findall(CAT["fr"][cle])), (lang, cle)


def test_tout_code_utilise_existe_et_rien_d_inutile():
    code = "".join(p.read_text(encoding="utf-8") for p in ROOT.glob("*.py"))
    utilises = set(re.findall(r'\bt\("(\w+)"', code)) | (set(re.findall(r'else "(\w+)"', code)) & set(CAT["fr"]))
    assert sorted(utilises - set(CAT["fr"])) == []
    # fonctions et apports : traduits par les cartes à partir des clés du registre des capacités
    capacites = (ROOT / "capacites.py").read_text(encoding="utf-8")
    fonctions = set(re.findall(r'Fonction\("(\w+)"', capacites))
    apports = {valeur for _nom, valeur in re.findall(r'^(\w+) = "(\w+)"', capacites, re.M)}
    for f in fonctions:
        assert f"fonction_{f}" in CAT["fr"]
    assert {k for k in CAT["fr"] if k.startswith("apport_")} <= {f"apport_{a}" for a in apports}


def test_texte_garde_son_code_et_se_traduit():
    tx = T.t("r_surplus_ok", dispo=1240, besoin=700, priorite=1)
    assert tx == "Surplus disponible 1240 W, besoin 700 W (priorité 1)" and isinstance(tx, str)
    assert tx.code == {"cle": "r_surplus_ok", "params": {"dispo": 1240, "besoin": 700, "priorite": 1}}
    assert T.rendre(tx, "en") == "Available surplus 1240 W, need 700 W (priority 1)"
    assert T.rendre(T.t("r_complement_objectif", fait=1.5, vise=3.0), "fr").startswith("Complément en heures creuses : 1,5 h")
    assert T.rendre(T.t("r_complement_objectif", fait=1.5, vise=3.0), "en-GB").startswith("Off-peak top-up: 1.5 h")
    assert T.langue("zh-Hant") == "zh-Hans" and T.langue("nl") == "en" and T.langue(None) == "fr"
    assert T.rendre("texte simple", "de") == "texte simple"


@pytest.mark.parametrize("lang,attendu", [("fr", "Câblage"), ("en", "Wiring"), ("de", "Verkabelung"), ("zh-Hans", "接线")])
def test_conseil_du_ballon_dans_la_langue(lang, attendu):
    texte = B.conseiller(B.RESISTIF, B.HEURES_CREUSES, 2400).texte(lang)
    assert f"**{attendu}**" in texte
    assert "PARALLÈLE" in B.conseiller(B.RESISTIF, B.HEURES_CREUSES, 2400).texte("fr")


def test_texte_imbrique_et_nombre_a_decimales():
    titre = T.t("rc_titre_heures_creuses")
    resume = T.t("rc_resume_depart", titre=titre, kwh=7, cible=80, depart="07:30")
    assert resume.startswith("Recharger en heures creuses : environ 7 kWh")
    assert T.rendre(resume, "en").startswith("Charge off-peak: about 7 kWh")
    assert resume.code["params"]["titre"] == {"cle": "rc_titre_heures_creuses", "params": {}}
    ecart = T.t("s_hyp_ecart", ecart=T.Nombre(0.1312, 4))
    assert ecart == "Écart de prix 0,1312 €/kWh" and T.rendre(ecart, "en") == "Price difference 0.1312 €/kWh"
    assert ecart.code["params"]["ecart"] == {"n": 0.1312, "d": 4}
    assert T.a_plat({"a": [resume], "b": 1}) == {"a": [str(resume)], "b": 1} and type(T.a_plat(resume)) is str
