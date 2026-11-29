"""Conseil de configuration du chauffe-eau et analyse d'eau chaude (Python pur)."""
from __future__ import annotations

import importlib.util
import pathlib
import sys
from datetime import datetime, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "ucaness"


import types
_pkg = types.ModuleType("ucbl")
_pkg.__path__ = [str(ROOT)]
sys.modules["ucbl"] = _pkg


def _charger(nom):
    spec = importlib.util.spec_from_file_location(f"ucbl.{nom}", ROOT / f"{nom}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


T = _charger("textes")
B = _charger("ballon")
E = _charger("eau_chaude")


def test_resistif_heures_creuses_relais_en_parallele():
    c = B.conseiller(B.RESISTIF, B.HEURES_CREUSES, 3000)
    assert c.type_charge == "resistif" and c.puissance_w == 3000
    assert not c.complement                                   # la nuit reste assurée par le contacteur
    assert any("PARALLÈLE" in l for l in c.cablage)
    assert c.marche_min_s == 600                              # sans compteur local : charge lente
    assert any("NF C 15-100" in l for l in c.a_valider) and any("55-60" in l for l in c.a_valider)
    assert not c.manquants


def test_resistif_permanent_complement_par_ucan():
    c = B.conseiller(B.RESISTIF, B.PERMANENT, None, mesure_locale=True)
    assert c.complement and c.objectif_h == 3.0 and c.marche_min_s == 300
    assert "puissance de la résistance (plaque signalétique)" in c.manquants


def test_thermodynamique_entree_pv_sans_couper_l_alimentation():
    c = B.conseiller(B.THERMODYNAMIQUE, B.HEURES_CREUSES, 700)
    assert c.type_charge == "pac" and not c.complement
    assert any("Ne jamais couper" in l for l in c.cablage)
    assert "Pour aller plus loin" in c.texte()


def test_inconnu_aide_a_identifier():
    c = B.conseiller("x")
    assert c.type_charge is None and "technologie du ballon" in c.manquants


def test_energie_et_litres():
    assert round(E.energie_stockee(55, 300), 2) == 15.0
    assert round(E.kwh_depuis_litres(50, 52), 2) == 2.33


def _puisages(jours=14):
    debut = datetime(2026, 11, 1)
    out = {}
    for j in range(jours):
        d = debut + timedelta(days=j)
        out[d.replace(hour=7)] = 2.0            # douches du matin
        out[d.replace(hour=20)] = 1.5 if j % 2 else 3.0
    return out


def test_profil_et_pointes():
    p = E.profil(_puisages())
    assert p.suffisant and p.pointes() == [7, 20]
    assert round(p.kwh_jour, 2) == 4.25
    assert p.confort[20] >= 3.0 - 1e-9
    assert not E.profil(_puisages(10)).suffisant


def test_plan_complement_juste_necessaire():
    p = E.profil(_puisages())
    plein = E.energie_stockee(55, 300)
    # À 2 h, besoin jusqu'à 11 h : douches de 7 h (2 kWh) + réserve 15 % de 15 kWh.
    ok = E.planifier(p, 6.0, plein, 2, 11)
    assert not ok.complement
    court = E.planifier(p, 3.0, plein, 2, 11)
    assert court.complement and round(court.complement_kwh, 2) == round(2.0 + 0.15 * plein - 3.0, 2)


def test_puisage_depuis_temperature():
    t = datetime(2026, 11, 1, 7, 0)
    releves = [(t, 55.0, False), (t + timedelta(minutes=10), 52.0, False), (t + timedelta(minutes=20), 52.0, True)]
    puisages = E.puisages_depuis_temperature(releves, 300)
    assert round(puisages[t], 2) == round(300 * 1.163 * 3 / 1000, 2)
