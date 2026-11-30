"""Tests du simulateur de règle et des objectifs d'usage (regles.py, Python pur). Données INVENTÉES.

Usage : pytest -p no:homeassistant -p no:socket tests/test_regles.py
"""
import importlib.util
import pathlib
import sys
import types
from datetime import datetime, time, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[1]
_pkg = types.ModuleType("ucrg")
_pkg.__path__ = [str(ROOT / "custom_components" / "ucaness")]
sys.modules["ucrg"] = _pkg
for _nom in ("textes", "regles"):
    spec = importlib.util.spec_from_file_location(f"ucrg.{_nom}", ROOT / "custom_components" / "ucaness" / f"{_nom}.py")
    _m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = _m
    spec.loader.exec_module(_m)
R = sys.modules["ucrg.regles"]
TX = sys.modules["ucrg.textes"]

TARIF = R.Tarif(prix_hp=0.25, prix_hc=0.18, prix_injection=0.04, hc_debut=time(22, 0), hc_fin=time(6, 0))


def journees(surplus_par_heure, n=10, debut=datetime(2026, 11, 1)):
    """n jours identiques ; surplus_par_heure : {heure: kWh}, 0 ailleurs."""
    out = []
    for j in range(n):
        for h in range(24):
            out.append((debut + timedelta(days=j, hours=h), surplus_par_heure.get(h, 0.0)))
    return out


def test_soleil_suffit_objectif_tenu_sans_reseau():
    regle = R.Regle(puissance_w=2000, besoin_kwh=4, heure_limite=time(18, 0))
    res = R.simuler(regle, journees({11: 2.5, 12: 2.5, 13: 2.5}), TARIF)
    d = res.vers_dict(TARIF)
    assert d["jours"] == 10 and d["jours_atteints"] == 10
    assert d["solaire_kwh"] == 40.0 and d["reseau_kwh"] == 0.0
    # Gain : 40 kWh × (0,18 − 0,04)
    assert d["gain_eur"] == round(40 * (0.18 - 0.04), 2)


def test_complement_en_heures_creuses():
    regle = R.Regle(puissance_w=2000, besoin_kwh=4, heure_limite=time(18, 0))
    res = R.simuler(regle, journees({12: 2.5}), TARIF)
    j = res.jours[0]
    assert j.solaire_kwh == 2.0 and j.reseau_kwh == 2.0 and j.atteint
    assert round(j.cout_eur, 2) == round(2 * 0.18, 2)


def test_tout_ou_rien_part_solaire():
    """Surplus de 1 kWh sur une heure : un appareil de 2 kW ne démarre pas à part solaire 100 %, démarre à 50 %."""
    entree = journees({12: 1.0}, n=7)
    strict = R.simuler(R.Regle(2000, 2, mode=R.SURPLUS), entree, TARIF)
    assert strict.jours[0].solaire_kwh == 0 and not strict.jours[0].atteint
    souple = R.simuler(R.Regle(2000, 2, mode=R.SURPLUS, part_solaire=0.5), entree, TARIF)
    j = souple.jours[0]
    assert j.solaire_kwh == 1.0 and j.reseau_kwh == 1.0 and j.atteint      # 1 kWh appoint réseau en HP
    assert round(j.cout_eur, 2) == 0.25


def test_modulable_suit_le_surplus():
    res = R.simuler(R.Regle(7400, 6, mode=R.SURPLUS, modulable=True), journees({11: 1.0, 12: 3.0, 13: 4.0}), TARIF)
    j = res.jours[0]
    assert j.solaire_kwh == 6.0 and j.reseau_kwh == 0 and j.atteint


def test_heure_limite_exclut_le_soleil_tardif():
    res = R.simuler(R.Regle(2000, 2, heure_limite=time(12, 0), mode=R.SURPLUS), journees({14: 3.0}), TARIF)
    assert res.jours[0].solaire_kwh == 0 and not res.jours[0].atteint


def test_plage_autorisee_passe_minuit():
    assert R._dans(time(23, 0), time(22, 0), time(6, 0))
    assert R._dans(time(3, 0), time(22, 0), time(6, 0))
    assert not R._dans(time(12, 0), time(22, 0), time(6, 0))


def test_contrat_base_complement_au_tarif_plein():
    base = R.Tarif(prix_hp=0.2, prix_injection=0.04)
    res = R.simuler(R.Regle(2000, 4), journees({}), base)
    j = res.jours[0]
    assert j.reseau_kwh == 4 and round(j.cout_eur, 2) == 0.8 and j.atteint


def test_jour_incomplet_ignore_et_limite_peu_de_jours():
    entree = journees({12: 3.0}, n=3)[:-5]           # le dernier jour n'a que 19 heures
    res = R.simuler(R.Regle(2000, 2), entree, TARIF)
    assert len(res.jours) == 2
    assert any(TX.code(x)["cle"] == "rg_lim_peu_de_jours" for x in res.limites)


def test_validation():
    assert R.valider(R.Regle(0, 0, mode="x", part_solaire=0)) == ["puissance_w", "besoin_kwh", "mode", "part_solaire"]
    assert R.valider(R.Regle(2000, 4)) == []


def test_textes_traduits_et_codes():
    res = R.simuler(R.Regle(2000, 4, heure_limite=time(18, 0)), journees({12: 2.5}), TARIF)
    d = res.vers_dict(TARIF)
    assert d["codes"]["hypotheses"][0]["cle"] == "rg_hyp_prix"
    assert "0,2500" in d["hypotheses"][0]
    assert TX.rendre(res.limites[0], "en").startswith("Hourly step")
