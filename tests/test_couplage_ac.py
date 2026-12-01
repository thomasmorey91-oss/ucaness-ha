"""Tests du couplage AC et des passerelles PV (couplage_ac.py, Python pur). Données INVENTÉES.

Usage : pytest -p no:homeassistant -p no:socket tests/test_couplage_ac.py
"""
import importlib.util
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ucac_couplage", ROOT / "custom_components" / "ucaness" / "couplage_ac.py")
C = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = C
spec.loader.exec_module(C)

T0 = 1_800_000_000.0


# ------------------------------------------------------------------ topologie
def test_topologie_site_ac_reconnu_avec_mppt_a_zero():
    assert C.topologie("auto", passerelle=True, mppt_kwh=0.0) == C.AC
    assert C.topologie(None, passerelle=True, mppt_kwh=None) == C.AC


def test_topologie_dc_mixte_sans_inconnue():
    assert C.topologie("auto", False, 42.0) == C.DC
    assert C.topologie("auto", True, 42.0) == C.MIXTE
    assert C.topologie("auto", False, 0.2) == C.SANS
    assert C.topologie("auto", False, None) == C.INCONNUE


def test_topologie_choix_explicite_prioritaire():
    assert C.topologie(C.MIXTE, False, 0.0) == C.MIXTE
    assert C.topologie(C.DC, True, 0.0) == C.DC


# ------------------------------------------------------------------ une source par branche
def test_solaire_sans_double_comptage():
    assert C.solaire_w(C.DC, 1200, 900) == 1200       # passerelle ignorée en DC
    assert C.solaire_w(C.AC, 0, 900) == 900           # MPPT ignorés en AC
    assert C.solaire_w(C.MIXTE, 1200, 900) == 2100
    assert C.solaire_w(C.MIXTE, 1200, None) is None   # branche muette : pas de total faux
    assert C.solaire_w(C.SANS, None, None) == 0.0
    assert C.solaire_w(C.AC, -5, 0) == 0.0


def test_bilan_maison_et_surplus_ac():
    # Passerelle 2 000 W, réseau −300 W (injection), batterie charge 1 200 W.
    maison = C.maison_w(-300, C.solaire_w(C.AC, 0, 2000), 1200)
    assert maison == 500
    assert C.surplus_ac_w(C.AC, 2000, maison) == 1500
    assert C.surplus_ac_w(C.DC, 2000, maison) is None


# ------------------------------------------------------------------ recette
def _serie(controle, minutes, surplus, charge, reseau, soc=60.0, pas=15, debut=T0, jour="2026-06-01"):
    t = debut
    for _ in range(int(minutes * 60 / pas)):
        controle.ajouter(C.Echantillon(t, surplus, charge, reseau, soc), jour)
        t += pas
    return t


def test_recette_conforme():
    c = C.ControleCharge()
    _serie(c, 30, surplus=1500, charge=1400, reseau=20)
    assert c.fenetres_conformes >= 2 and c.fenetres_non_conformes == 0
    assert c.part_reseau_pct is not None and c.part_reseau_pct <= 2
    assert c.statut == C.CONFORME


def test_recette_non_conforme_soutirage():
    c = C.ControleCharge()
    _serie(c, 20, surplus=1500, charge=1400, reseau=180)
    assert c.fenetres_non_conformes >= 1
    assert c.statut == C.NON_CONFORME
    assert c.attributs()["pire_soutirage_moyen_w"] == 180


def test_recette_hors_fenetre_si_surplus_faible_ou_batterie_pleine():
    c = C.ControleCharge()
    t = _serie(c, 20, surplus=300, charge=300, reseau=0)
    _serie(c, 20, surplus=1500, charge=0, reseau=0, soc=100, debut=t)
    assert c.fenetres_conformes == c.fenetres_non_conformes == 0
    assert c.statut == C.INDETERMINE


def test_recette_part_journaliere_depassee():
    c = C.ControleCharge()
    t = _serie(c, 30, surplus=1500, charge=1400, reseau=10)
    # Charge de nuit sur le réseau : part du réseau bien au-delà de 2 %.
    _serie(c, 60, surplus=0, charge=1400, reseau=1500, debut=t)
    assert c.part_reseau_pct > 2
    assert c.statut == C.NON_CONFORME


def test_recette_remise_a_zero_chaque_jour_et_trou_plafonne():
    c = C.ControleCharge()
    _serie(c, 20, surplus=1500, charge=1400, reseau=180)
    _serie(c, 30, surplus=1500, charge=1400, reseau=0, debut=T0 + 86_400, jour="2026-06-02")
    assert c.fenetres_non_conformes == 0 and c.statut == C.CONFORME
    # Une coupure d'une heure ne compte que 5 min.
    c2 = C.ControleCharge()
    c2.ajouter(C.Echantillon(T0, 0, 1000, 0, 50), "j")
    c2.ajouter(C.Echantillon(T0 + 3600, 0, 1000, 0, 50), "j")
    assert round(c2.charge_wh, 1) == round(1000 * 300 / 3600, 1)


# ------------------------------------------------------------------ passerelles
def test_proposer_passerelles():
    E = C.EntiteCandidate
    entites = [
        E("sensor.envoy_123_current_power_production", "enphase_envoy", "power", "W"),
        E("sensor.toiture_solar_power", "template", "power", "kW"),
        E("sensor.uhome_puissance_mppt_1", "ucaness", "power", "W"),
        E("sensor.frigo_power", "shelly", "power", "W"),
        E("sensor.envoy_123_energy_production_today", "enphase_envoy", "energy", "kWh"),
    ]
    assert C.proposer_passerelles(entites) == [
        "sensor.envoy_123_current_power_production", "sensor.toiture_solar_power"]


def test_etat_passerelle():
    ok = C.etat_passerelle("sensor.dtu_power", "1.2", "kW", T0 - 60, T0, "hoymiles_wifi")
    assert ok.connectee and ok.puissance_w == 1200 and ok.marque == "Hoymiles"
    assert not C.etat_passerelle("sensor.dtu_power", "unavailable", "W", T0, T0, None).connectee
    assert not C.etat_passerelle("sensor.dtu_power", "5", "VA", T0, T0, None).connectee
    vieux = C.etat_passerelle("sensor.dtu_power", "5", "W", T0 - 3600, T0, None)
    assert not vieux.connectee and vieux.message == "mesure trop ancienne"
    assert C.etat_passerelle(None, None, None, None, T0, None).message == "aucune passerelle choisie"
