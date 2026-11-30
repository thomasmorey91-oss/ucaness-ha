"""Tests de la surveillance de la production solaire (surveillance_pv.py, Python pur). Données INVENTÉES.

Usage : pytest -p no:homeassistant -p no:socket tests/test_surveillance_pv.py
"""
import importlib.util
import pathlib
import sys
import types
from datetime import date, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[1]
_pkg = types.ModuleType("ucpv")
_pkg.__path__ = [str(ROOT / "custom_components" / "ucaness")]
sys.modules["ucpv"] = _pkg
for _nom in ("textes", "surveillance_pv"):
    spec = importlib.util.spec_from_file_location(f"ucpv.{_nom}", ROOT / "custom_components" / "ucaness" / f"{_nom}.py")
    _m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = _m
    spec.loader.exec_module(_m)
P = sys.modules["ucpv.surveillance_pv"]

T0 = 1_800_000_000.0
D0 = date(2026, 6, 1)


def test_champ_arrete_apres_30_minutes_puis_retour():
    c = P.ChampArrete()
    assert c.observer(1400, 0, T0, True) is None
    assert c.observer(1400, 5, T0 + 1700, True) is None
    d = c.observer(1450, 3, T0 + 1800, True, heure=lambda ts: "11:10")
    assert d.controle == "champ_arrete" and d.champ == 2 and d.depuis == T0
    assert str(d.message).startswith("Les panneaux du champ 2 ne produisent plus depuis 11:10")
    assert d.vers_dict()["message_code"]["cle"] == "pv_champ_arrete"
    assert c.observer(30, 0, T0 + 30000, True) is d            # soir : le défaut reste
    assert c.observer(900, 400, T0 + 90000, True) is None       # le champ 2 produit de nouveau


def test_champ_arrete_interrompu_ou_un_seul_champ():
    c = P.ChampArrete()
    c.observer(1400, 0, T0, True)
    c.observer(1400, 300, T0 + 900, True)                       # le champ 2 produit : on repart à zéro
    assert c.observer(1400, 0, T0 + 1900, True) is None
    seul = P.ChampArrete()
    seul.observer(3000, 0, T0, False)
    assert seul.observer(3000, 0, T0 + 4000, False) is None     # installation à un seul champ
    assert P.ChampArrete().observer(None, 0, T0, True) is None


def test_deux_champs_utilises():
    jours = {D0 + timedelta(days=i): (8.0, 0.0) for i in range(20)}
    assert not P.deux_champs_utilises(jours)
    jours[D0 + timedelta(days=19)] = (8.0, 1.5)
    assert P.deux_champs_utilises(jours) and not P.deux_champs_utilises({})


def _jours(ratios, total=10.0, nuageux=()):
    out = {}
    for i, r in enumerate(ratios):
        t = total * (0.2 if i in nuageux else 1)
        e2 = t / (1 + r)
        out[D0 + timedelta(days=i)] = (t - e2, e2)
    return out


def test_ecart_apprentissage_puis_normal():
    assert P.ecart_champs(_jours([1.5] * 10))["statut"] == P.APPRENTISSAGE
    r = P.ecart_champs(_jours([1.5] * 20, nuageux=(15,)))
    assert r["statut"] == P.NORMAL and r["jours_ensoleilles"] == 19 and r["defaut"] is None


def test_ecart_champ_1_en_baisse_trois_jours_sur_cinq():
    ratios = [1.5] * 16 + [1.1, 1.5, 1.1, 1.1, 1.5]            # 1,1 ÷ 1,5 : −27 %
    r = P.ecart_champs(_jours(ratios))
    d = r["defaut"]
    assert r["statut"] == P.DEFAUT and d.champ == 1 and d.details["baisse_pct"] == 27
    assert d.depuis == (D0 + timedelta(days=16)).isoformat() and d.details["jours_hors_norme"] == 3
    assert "produisent 27 % de moins" in str(d.message)


def test_ecart_champ_2_en_baisse_et_deux_jours_ne_suffisent_pas():
    r = P.ecart_champs(_jours([1.0] * 16 + [1.5, 1.5, 1.0, 1.5, 1.0]))
    assert r["defaut"].champ == 2 and r["defaut"].details["baisse_pct"] == 33   # 1 − 1/1,5
    assert P.ecart_champs(_jours([1.0] * 16 + [1.5, 1.0, 1.0, 1.5, 1.0]))["statut"] == P.NORMAL


def test_jour_nuageux_ignore():
    ratios = [1.5] * 16 + [0.5, 0.5, 0.5, 1.5, 1.5]
    r = P.ecart_champs(_jours(ratios, nuageux=(16, 17, 18)))
    assert r["statut"] == P.APPRENTISSAGE or r["statut"] == P.NORMAL
    assert r["defaut"] is None
