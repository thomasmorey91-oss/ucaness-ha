"""Tests du routage du surplus (routage.py, Python pur). Données INVENTÉES.

Usage : pytest -p no:homeassistant -p no:socket tests/test_routage.py
"""
import importlib.util
import pathlib
import sys
from datetime import datetime, timedelta, timezone

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
import types
_pkg = types.ModuleType("ucrt")
_pkg.__path__ = [str(ROOT / "custom_components" / "ucaness")]
sys.modules["ucrt"] = _pkg
for _nom in ("textes", "routage"):
    spec = importlib.util.spec_from_file_location(f"ucrt.{_nom}", ROOT / "custom_components" / "ucaness" / f"{_nom}.py")
    _m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = _m
    spec.loader.exec_module(_m)
R = sys.modules["ucrt.routage"]

PARIS = timezone(timedelta(hours=1))
MIDI = datetime(2026, 11, 30, 12, 0, tzinfo=PARIS)
T0 = MIDI.timestamp()

CE = R.Charge("switch.chauffe_eau", "Chauffe-eau", 1, 2000)
PISCINE = R.Charge("switch.piscine", "Piscine", 2, 800)


def _decider(charges, etats, surplus, t, pilotable=True, **kw):
    """surplus : injection mesurée (négative = soutirage), charges en marche comprises."""
    local = datetime.fromtimestamp(t, PARIS)
    reseau = None if surplus is None else -surplus
    return {d.charge: d for d in R.decider(charges, etats, reseau, pilotable, t, local, **kw)}


def test_priorites_le_chauffe_eau_d_abord():
    etats = {}
    d = _decider([CE, PISCINE], etats, 2300, T0)
    assert d[CE.id].allumer and not d[PISCINE.id].allumer
    assert "priorité 1" in d[CE.id].motif


def test_surplus_suffisant_pour_les_deux():
    d = _decider([CE, PISCINE], {}, 3000, T0)
    assert d[CE.id].allumer and d[PISCINE.id].allumer


def test_charge_en_marche_compte_dans_le_budget():
    """Le chauffe-eau en marche consomme 2 kW : la mesure ne montre plus que 300 W de surplus."""
    etats = {}
    _decider([CE], etats, 2300, T0)
    d = _decider([CE], etats, 300, T0 + 600)
    assert d[CE.id].allumer and not d[CE.id].changement


def test_hysteresis_evite_l_arret_sur_un_petit_creux():
    etats = {}
    _decider([CE], etats, 2100, T0)
    assert _decider([CE], etats, -150, T0 + 600)[CE.id].allumer        # budget 1850 ≥ 2000 − 300
    assert not _decider([CE], etats, -400, T0 + 1200)[CE.id].allumer   # budget 1600 < 1700


def test_marche_et_arret_minimaux():
    etats = {}
    _decider([CE], etats, 2500, T0)
    d = _decider([CE], etats, -1500, T0 + 120)                # nuage après 2 min : soutirage
    assert d[CE.id].allumer and d[CE.id].contrainte == R.C_MATERIEL and "Marche minimale" in d[CE.id].motif
    assert not _decider([CE], etats, -1500, T0 + 301)[CE.id].allumer
    d = _decider([CE], etats, 2500, T0 + 400)                  # soleil revenu après 99 s
    assert not d[CE.id].allumer and "Arrêt minimal" in d[CE.id].motif


def test_scenario_soleil_nuages_soleil_six_bascules_par_heure_au_plus():
    etats = {}
    for minute in range(0, 120):
        nuage = (minute // 3) % 2 == 1                          # alterne toutes les 3 min
        surplus = -1500 if nuage and etats.get(CE.id, R.EtatCharge()).allumee else (500 if nuage else 2600)
        if not nuage and etats.get(CE.id, R.EtatCharge()).allumee:
            surplus = 600
        _decider([CE], etats, surplus, T0 + minute * 60)
        assert etats[CE.id].bascules_derniere_heure(T0 + minute * 60) <= 6


def test_mesure_perimee_repli_charges_coupees_avec_motif():
    etats = {}
    _decider([CE], etats, 2500, T0)
    d = _decider([CE], etats, None, T0 + 600, pilotable=False)
    assert not d[CE.id].allumer and d[CE.id].contrainte == R.C_MESURE and "repli" in d[CE.id].motif


def test_creneau_autorise():
    ce = R.Charge("switch.ce", "CE", 1, 2000, plage=("10:00", "16:00"))
    assert _decider([ce], {}, 3000, T0)[ce.id].allumer
    soir = datetime(2026, 11, 30, 17, 0, tzinfo=PARIS).timestamp()
    assert _decider([ce], {}, 3000, soir)[ce.id].contrainte == R.C_PLAGE


def test_programme_a_cheval_sur_minuit():
    ce = R.Charge("switch.ce", "CE", 1, 2000, mode=R.PROGRAMME, programme=(("23:00", "06:00"),))
    nuit = datetime(2026, 11, 30, 2, 0, tzinfo=PARIS).timestamp()
    assert _decider([ce], {}, None, nuit, pilotable=False)[ce.id].allumer
    assert not _decider([ce], {}, 5000, T0)[ce.id].allumer


def test_modes_arret_et_manuel():
    arret = R.Charge("switch.a", "A", 1, 500, mode=R.ARRET)
    manuel = R.Charge("switch.m", "M", 2, 500, mode=R.MANUEL)
    etats = {"switch.m": R.EtatCharge(allumee=True, depuis=T0 - 3600)}
    d = _decider([arret, manuel], etats, 5000, T0)
    assert not d["switch.a"].allumer and d["switch.m"].allumer and not d["switch.m"].changement


def test_derogation_qui_expire_seule():
    etats = {}
    _decider([CE], etats, 0, T0)
    R.deroger(etats[CE.id], True, 2, T0 + 10)
    d = _decider([CE], etats, 0, T0 + 20)
    assert d[CE.id].allumer and d[CE.id].contrainte == R.C_DEROGATION and "jusqu'à 14:00" in d[CE.id].motif
    d = _decider([CE], etats, -1800, T0 + 10 + 2 * 3600)      # échéance, soutirage : arrêt
    assert not d[CE.id].allumer and etats[CE.id].derogation is None


def test_derogation_duree_refusee():
    with pytest.raises(ValueError):
        R.deroger(R.EtatCharge(), True, 3, T0)


def test_part_solaire_partielle():
    pac = R.Charge("switch.pac", "PAC", 1, 1000, part_solaire=0.5, marche_min_s=600, arret_min_s=600)
    assert _decider([pac], {}, 600, T0)[pac.id].allumer
    assert not _decider([pac], {}, 400, T0)[pac.id].allumer


def test_simulation_n_applique_pas():
    etats = {}
    d = _decider([CE], etats, 2500, T0, appliquer=False)
    assert d[CE.id].allumer and d[CE.id].changement and etats[CE.id].allumee is False


def test_soleil_qui_couvre_exactement_la_charge_la_garde_en_marche():
    """Chauffe-eau en marche et injection nulle : le solaire le couvre, il reste allumé."""
    etats = {}
    _decider([CE], etats, 2200, T0)
    assert _decider([CE], etats, 0, T0 + 600)[CE.id].allumer


def test_charge_lente_pilotee_par_la_pince_uhome_les_autres_non():
    cet = R.Charge("switch.cet", "CET", 1, 700, marche_min_s=600, arret_min_s=600)
    assert cet.lente and not CE.lente
    local = datetime.fromtimestamp(T0, PARIS)
    d = {x.charge: x for x in R.decider([cet, CE], {}, -3000, False, T0, local, pilotable_lent=True)}
    assert d[cet.id].allumer and not d[CE.id].allumer and d[CE.id].contrainte == R.C_MESURE


# ---------------------------------------------------------------- ballon : thermostat et complément

def test_ballon_chaud_laisse_le_surplus_aux_charges_suivantes():
    etats = {}
    _decider([CE, PISCINE], etats, 2100, T0)                  # le ballon démarre
    assert etats[CE.id].allumee and not etats[PISCINE.id].allumee
    etats[CE.id].puissance_mesuree_w = 20                     # thermostat coupé
    # Injection réelle 2100 W (le ballon ne prend rien) : la piscine peut démarrer.
    d = _decider([CE, PISCINE], etats, 2100, T0 + 600)
    assert d[PISCINE.id].allumer
    assert "thermostat" in d[CE.id].motif


def test_complement_en_heures_creuses_jusqu_a_l_objectif():
    ce = R.Charge("switch.ce", "Ballon", 1, 2000, complement=("02:00", "06:00"), objectif_s=3 * 3600,
                  marche_min_s=600, arret_min_s=600)
    nuit = datetime(2026, 11, 30, 2, 30, tzinfo=PARIS).timestamp()
    etats = {}
    d = _decider([ce], etats, None, nuit)                     # aucune chauffe le jour : complément
    assert d[ce.id].allumer and d[ce.id].contrainte == R.C_COMPLEMENT
    etats[ce.id].marche_cumul_s = 3 * 3600                    # objectif atteint
    d = _decider([ce], etats, None, nuit + 900)
    assert not d[ce.id].allumer
    _decider([ce], etats, None, datetime(2026, 11, 30, 7, 0, tzinfo=PARIS).timestamp())
    assert etats[ce.id].marche_cumul_s == 0                   # nouvelle journée après le créneau


def test_complement_decide_par_l_analyse_d_eau_chaude():
    ce = R.Charge("switch.ce", "Ballon", 1, 2000, complement=("02:00", "06:00"), objectif_s=3 * 3600)
    nuit = datetime(2026, 11, 30, 3, 0, tzinfo=PARIS).timestamp()
    etats = {ce.id: R.EtatCharge(depuis=nuit - 3600, besoin_complement=False)}
    d = _decider([ce], etats, None, nuit)
    assert not d[ce.id].allumer and "couvre" in d[ce.id].motif


def test_prochaine_action():
    etat = R.EtatCharge()
    assert R.prochaine_action(CE, etat, MIDI) == "Suit le surplus solaire"
    plage = R.Charge("switch.x", "X", 1, 1000, plage=("13:00", "17:00"))
    assert "13:00" in R.prochaine_action(plage, etat, MIDI)
    R.deroger(etat, True, 2, T0)
    assert "14:00" in R.prochaine_action(CE, etat, MIDI)
    prog = R.Charge("switch.p", "P", 1, 1000, mode=R.PROGRAMME, programme=(("14:00", "16:00"),))
    assert "14:00" in R.prochaine_action(prog, R.EtatCharge(), MIDI)


def test_cumul_solaire_seulement_sur_decision_du_surplus():
    """10 min sur le surplus : 2000 W × 600 s = 0,333 kWh solaire. Puis 10 min en dérogation : énergie
    comptée, mais pas comme solaire."""
    etats = {}
    _decider([CE], etats, 2300, T0)
    _decider([CE], etats, 300, T0 + 600)
    assert etats[CE.id].solaire_kwh == pytest.approx(2000 * 600 / 3.6e6)
    R.deroger(etats[CE.id], True, 2, T0 + 600)
    _decider([CE], etats, -500, T0 + 1200)          # le cumul de cette période est encore « surplus »
    _decider([CE], etats, -500, T0 + 1800)          # celle-ci est en dérogation
    assert etats[CE.id].solaire_kwh == pytest.approx(2 * 2000 * 600 / 3.6e6)
    assert etats[CE.id].energie_kwh == pytest.approx(3 * 2000 * 600 / 3.6e6)


def test_cumul_solaire_part_partielle_et_ballon_chaud():
    pac = R.Charge("switch.pac", "PAC", 1, 1000, part_solaire=0.5)
    etats = {}
    _decider([pac], etats, 600, T0)
    _decider([pac], etats, 100, T0 + 600)
    assert etats[pac.id].solaire_kwh == pytest.approx(0.5 * 1000 * 600 / 3.6e6)
    etats[pac.id].puissance_mesuree_w = 0.0          # thermostat coupé : rien n'est compté
    _decider([pac], etats, 1100, T0 + 1200)
    assert etats[pac.id].energie_kwh == pytest.approx(1000 * 600 / 3.6e6)
