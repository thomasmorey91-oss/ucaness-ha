"""Stratégies de recharge en simulation (recharge_sim.py), sans Home Assistant."""
from __future__ import annotations

import importlib.util
import pathlib
import sys
import types
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "ucaness"
pkg = types.ModuleType("ucsim")
pkg.__path__ = [str(ROOT)]
sys.modules["ucsim"] = pkg
for nom in ("textes", "recharge", "recommandation", "routage", "recharge_sim"):
    spec = importlib.util.spec_from_file_location(f"ucsim.{nom}", ROOT / f"{nom}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
C = sys.modules["ucsim.recharge"]
R = sys.modules["ucsim.recommandation"]
S = sys.modules["ucsim.recharge_sim"]

PARIS = timezone(timedelta(hours=1))
MIDI = datetime(2026, 11, 30, 12, 0, tzinfo=PARIS)
HC = ("23:00", "07:00")
BORNE = C.Profil(type=C.BORNE, intensite="number.i", phases=1, intensite_min_a=6, intensite_max_a=32, puissance_souscrite_kva=9)
PRISE = C.Profil(type=C.PRISE, commande="switch.prise", type_prise="renforcee", puissance_prise_w=3200, puissance_souscrite_kva=9)
VE = S.Vehicule(soc=40, cible=80, capacite_kwh=50, branche=True)


def _d(p, strat, etat, reseau, local=MIDI, v=VE, pilotable=True, lent=True, t=None):
    t = local.timestamp() if t is None else t
    return S.decider(p, strat, etat, v, reseau, pilotable, lent, t, local, HC)


def test_borne_suit_le_surplus_par_pas_d_un_ampere():
    d = _d(BORNE, R.SURPLUS_PUIS_CREUSES, S.EtatRecharge(), -2500)
    assert d.intensite_a == 10 and d.puissance_w == 10 * 230 and d.contrainte == S.C_SURPLUS


def test_borne_sous_le_minimum_s_arrete_avec_hysteresis():
    etat = S.EtatRecharge()
    assert not _d(BORNE, R.SURPLUS_SEUL, etat, -1200).en_charge          # 1 200 W < 6 A
    etat = S.EtatRecharge(puissance_w=1380, depuis=0)
    d = _d(BORNE, R.SURPLUS_SEUL, etat, -1150)                           # 1 150 + 300 ≥ 1 380 : on garde 6 A
    assert d.intensite_a == 6


def test_borne_avec_la_seule_pince_en_tout_ou_rien():
    d = _d(BORNE, R.SURPLUS_SEUL, S.EtatRecharge(), -4000, pilotable=False, lent=True)
    assert d.intensite_a == 6


def test_prise_tout_ou_rien_et_durees_minimales():
    etat = S.EtatRecharge()
    t0 = MIDI.timestamp()
    assert _d(PRISE, R.SURPLUS_SEUL, etat, -3300, t=t0).puissance_w == 3200
    d = _d(PRISE, R.SURPLUS_SEUL, etat, 500, t=t0 + 300)                 # nuage : marche minimale 15 min
    assert d.en_charge and d.contrainte == S.C_MATERIEL
    assert not _d(PRISE, R.SURPLUS_SEUL, etat, 500, t=t0 + 960).en_charge


def test_heures_creuses_dans_le_plafond():
    nuit = datetime(2026, 11, 30, 23, 30, tzinfo=PARIS)
    d = _d(BORNE, R.SURPLUS_PUIS_CREUSES, S.EtatRecharge(), 3000, local=nuit)
    # plafond 9 kVA × 0,9 = 8 100 W, maison 3 000 W : 5 100 W permis → 22 A
    assert d.contrainte == S.C_CREUSES and d.intensite_a == 22


def test_hors_creuses_attend():
    assert _d(BORNE, R.HEURES_CREUSES, S.EtatRecharge(), -3000).contrainte == S.C_STRATEGIE


def test_depart_proche_force_la_recharge():
    v = S.Vehicule(soc=20, cible=80, capacite_kwh=60, branche=True, depart=MIDI + timedelta(hours=3))
    d = _d(BORNE, R.SURPLUS_SEUL, S.EtatRecharge(), 500, v=v)
    assert d.contrainte == S.C_DEPART and d.en_charge


def test_vehicule_debranche_ou_cible_atteinte():
    assert _d(BORNE, R.SURPLUS_SEUL, S.EtatRecharge(), -5000, v=S.Vehicule(branche=False)).contrainte == S.C_VEHICULE
    assert _d(BORNE, R.SURPLUS_SEUL, S.EtatRecharge(), -5000, v=S.Vehicule(soc=85, cible=80)).contrainte == S.C_VEHICULE


def test_observer_ne_pilote_rien():
    assert not _d(C.Profil(type=C.SUIVI, puissance="sensor.p"), R.OBSERVER, S.EtatRecharge(), -5000).en_charge


def test_mesure_absente_pas_de_soleil():
    assert _d(BORNE, R.SURPLUS_SEUL, S.EtatRecharge(), None).contrainte == S.C_MESURE


def test_prochain_depart():
    assert S.prochain_depart(MIDI, "07:30") == datetime(2026, 12, 1, 7, 30, tzinfo=PARIS)
    assert S.prochain_depart(MIDI, "18:00") == datetime(2026, 11, 30, 18, 0, tzinfo=PARIS)


def test_derogation_recharge_immediate_puis_expiration():
    etat = S.EtatRecharge()
    t0 = MIDI.timestamp()
    S.deroger(etat, True, 2, t0)
    d = _d(BORNE, R.HEURES_CREUSES, etat, 1000, t=t0)          # hors creuses, pas de surplus
    assert d.contrainte == S.C_DEROGATION and d.en_charge
    d = _d(BORNE, R.HEURES_CREUSES, etat, 1000, t=t0 + 2 * 3600 + 1, local=MIDI + timedelta(hours=2, seconds=1))
    assert etat.derogation is None and d.contrainte == S.C_STRATEGIE


def test_derogation_arret_et_duree_invalide():
    etat = S.EtatRecharge()
    S.deroger(etat, False, 4, MIDI.timestamp())
    assert _d(BORNE, R.SURPLUS_SEUL, etat, -5000).contrainte == S.C_DEROGATION
    import pytest
    with pytest.raises(ValueError):
        S.deroger(etat, True, 3, MIDI.timestamp())
