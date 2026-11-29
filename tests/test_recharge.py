"""Tests du profil de recharge neutre (recharge.py, Python pur). Données INVENTÉES, aucune marque supposée.

Usage : pytest -p no:homeassistant -p no:socket tests/test_recharge.py
"""
import importlib.util
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ucaness_recharge", ROOT / "custom_components" / "ucaness" / "recharge.py")
R = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = R
spec.loader.exec_module(R)
E = R.Entite


def _borne(appareil="dev-borne", maxi=32):
    return [
        E(f"number.{appareil}_courant_max", appareil, "number", "A", None, 6, maxi, "Borne garage courant maximal"),
        E(f"switch.{appareil}_pause", appareil, "switch", nom="Borne garage pause"),
        E(f"sensor.{appareil}_puissance", appareil, "sensor", "kW", "power", nom="Borne garage puissance"),
        E(f"sensor.{appareil}_energie", appareil, "sensor", "kWh", "energy", nom="Borne garage énergie"),
    ]


def test_repere_une_borne_par_ses_capacites_quelle_que_soit_la_marque():
    [c] = R.reperer(_borne())
    assert c.type == R.BORNE and c.intensite.startswith("number.") and c.commande and c.puissance and c.energie
    assert c.intensite_max_a == 32


def test_repere_une_prise_pilotee_seulement_si_elle_evoque_la_recharge():
    prise = [E("switch.prise_voiture", "dev-prise", "switch", nom="Prise voiture"),
             E("sensor.prise_voiture_w", "dev-prise", "sensor", "W", "power", nom="Prise voiture puissance")]
    lampe = [E("switch.lampe", "dev-lampe", "switch", nom="Lampe salon"),
             E("sensor.lampe_w", "dev-lampe", "sensor", "W", "power", nom="Lampe salon puissance")]
    reperes = R.reperer(prise + lampe)
    assert [(c.type, c.commande) for c in reperes] == [(R.PRISE, "switch.prise_voiture")]


def test_un_reglage_en_amperes_hors_plage_n_est_pas_une_borne():
    autre = [E("number.chauffage_courant", "dev-x", "number", "A", None, 0, 2, "Courant")]
    assert R.reperer(autre) == []


def test_bornes_d_abord_puis_prises():
    prise = [E("switch.charge_ve", "p", "switch", nom="Charge VE"), E("sensor.charge_ve_w", "p", "sensor", "W", "power")]
    types = [c.type for c in R.reperer(prise + _borne())]
    assert types == [R.BORNE, R.PRISE]


def test_profil_borne_puissances_et_capacites():
    p = R.depuis_candidat(R.reperer(_borne(maxi=16))[0], R.Profil(phases=3, puissance_souscrite_kva=12))
    assert p.modulable and p.pilotable
    assert p.puissance_min_w() == 6 * 230 * 3 and p.puissance_max_w() == 16 * 230 * 3
    assert p.plafond_w() == pytest.approx(10800)
    assert R.valider(p) == {}


def test_profil_prise_tout_ou_rien_ou_modulee_par_le_vehicule():
    p = R.Profil(type=R.PRISE, commande="switch.x", puissance_prise_w=3200)
    assert p.pilotable and not p.modulable and p.puissance_min_w() == p.puissance_max_w() == 3200
    p.intensite_vehicule = "number.voiture_courant_de_charge"
    assert p.modulable


@pytest.mark.parametrize("profil,champ", [
    (R.Profil(type=R.PRISE), "commande"),
    (R.Profil(type=R.BORNE), "intensite"),
    (R.Profil(type=R.BORNE, intensite="number.x", intensite_min_a=20, intensite_max_a=10), "intensite_max_a"),
    (R.Profil(type=R.SUIVI), "puissance"),
    (R.Profil(type=R.PRISE, commande="switch.x", puissance_prise_w=5000), "puissance_prise_w"),
    (R.Profil(phases=2), "phases"),
])
def test_validation(profil, champ):
    assert champ in R.valider(profil)


def test_remarques_sans_bloquer():
    p = R.Profil(type=R.PRISE, commande="switch.x", type_prise="classique", puissance_prise_w=3200)
    assert {"sans_mesure", "reprise_a_verifier", "plafond_inconnu", "prise_classique_puissance"} <= set(R.remarques(p))
    b = R.Profil(type=R.BORNE, commande="switch.b", intensite_max_a=32, phases=1, puissance_souscrite_kva=6)
    assert {"borne_tout_ou_rien", "borne_depasse_abonnement"} <= set(R.remarques(b))


def test_lecture_tolerante_d_un_profil_enregistre():
    assert R.Profil.depuis_dict({"type": "inconnu", "champ_retire": 1}).type == R.AUCUN
    assert R.Profil.depuis_dict(None).type == R.AUCUN and not R.Profil().pilotable


def test_etat_branche_neutre():
    eb = R.etat_branche
    assert eb("binary_sensor", "on") is True and eb("binary_sensor", "off") is False
    assert eb("sensor", "Connected: waiting for car demand") is True
    assert eb("sensor", "Charging") is True and eb("sensor", "Paused by user") is True
    assert eb("sensor", "Ready") is False and eb("sensor", "Disconnected") is False
    assert eb("sensor", "Débranché") is False and eb("sensor", "Branché") is True
    assert eb("sensor", "unavailable") is None and eb("sensor", "Erreur 42") is None


def test_reperage_de_l_entite_branche():
    entites = [
        R.Entite("number.borne_courant", "b", "number", unite="A", mini=6, maxi=32, nom="Borne courant"),
        R.Entite("sensor.borne_status", "b", "sensor", nom="Borne Status"),
        R.Entite("binary_sensor.voiture_cable", "v", "binary_sensor", device_class="plug", nom="Câble"),
    ]
    [borne] = R.reperer(entites)
    assert borne.branche == "sensor.borne_status"
    assert R.depuis_candidat(borne).branche == "sensor.borne_status"
    assert R.reperer_branche(entites) == ["binary_sensor.voiture_cable"]
