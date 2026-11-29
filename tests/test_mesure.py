"""Tests de la mesure au point de raccordement (mesure.py, Python pur). Données INVENTÉES.

Usage : pytest -p no:homeassistant -p no:socket tests/test_mesure.py
"""
import importlib.util
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ucaness_mesure", ROOT / "custom_components" / "ucaness" / "mesure.py")
M = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = M
spec.loader.exec_module(M)

T = 1_796_000_000.0


def L(source, valeur, unite="W", age=2, nature=M.LOCALE):
    return M.Lecture(source, valeur, unite, T - age, nature)


def test_unites():
    assert M.en_watts("1.5", "kW") == 1500 and M.en_watts(-200, "W") == -200
    assert M.en_watts("unknown", "W") is None and M.en_watts(3, "VA") is None


def test_monophase_soutirage_et_surplus():
    m = M.consolider([L("sensor.em", 2000)], None, T)
    assert (m.reseau_w, m.surplus_w, m.nature, m.fraiche, m.pilotable) == (2000, 0, M.LOCALE, True, True)
    m = M.consolider([L("sensor.em", -1200)], None, T)
    assert m.surplus_w == 1200


def test_triphase_somme_des_phases_et_detail():
    m = M.consolider([L("p1", 800), L("p2", -1500), L("p3", "0.1", "kW")], None, T)
    assert m.reseau_w == pytest.approx(-600) and m.surplus_w == pytest.approx(600)
    assert m.phases == {"p1": 800, "p2": -1500, "p3": pytest.approx(100)}


def test_sens_inverse_par_reglage():
    assert M.consolider([L("sensor.em", 2000)], None, T, sens=-1).surplus_w == 2000


def test_mesure_locale_perimee_bascule_sur_l_uhome_sans_pilotage():
    m = M.consolider([L("sensor.em", 2000, age=45)], L("uhome", -900, age=60, nature=M.CLOUD), T)
    assert m.nature == M.CLOUD and m.surplus_w == 900 and m.fraiche
    assert M.PERIMEE in m.anomalies and not m.pilotable


def test_une_phase_illisible_ne_donne_pas_de_somme_partielle():
    m = M.consolider([L("p1", 800), L("p2", "unavailable")], None, T)
    assert m.reseau_w is None and not m.pilotable


def test_unite_inconnue_signalee():
    m = M.consolider([L("sensor.em", 800, "VA")], None, T)
    assert M.UNITE in m.anomalies and m.reseau_w is None


def test_rien_du_tout():
    m = M.consolider([], None, T)
    assert m.reseau_w is None and M.ABSENTE in m.anomalies


def test_uhome_seule_trop_ancienne():
    m = M.consolider([], L("uhome", 500, age=400, nature=M.CLOUD), T)
    assert not m.fraiche and M.PERIMEE in m.anomalies


def test_anomalie_connue_bloque_le_pilotage():
    m = M.consolider([L("sensor.em", -500)], None, T, anomalies_connues=[M.INVERSEE])
    assert m.fraiche and not m.pilotable


def test_lisseur_moyenne_glissante_et_remise_a_zero():
    lis = M.Lisseur(30)
    assert lis.ajouter(0, 1000) == 1000
    assert lis.ajouter(10, 2000) == 1500
    assert lis.ajouter(45, 3000) == 3000          # les points de plus de 30 s sortent
    assert lis.ajouter(50, None) is None
    assert lis.ajouter(55, 100) == 100


def test_comparaison_passive_avec_l_uhome():
    uhome = [1000, -2000, 1500, -800, 1200, -1000, 900, -700, 2000, -1500, 50]
    assert M.comparer_sens(uhome, uhome) is None
    assert M.comparer_sens([-x for x in uhome], uhome) == M.INVERSEE
    assert M.comparer_sens([x / 1000 for x in uhome], uhome) == M.ECHELLE
    assert M.comparer_sens(uhome[:5], uhome[:5]) is None          # pas assez de points


@pytest.mark.parametrize("avant,apres,charge,res", [
    (300, 2300, 2000, M.SENS_OK),
    (300, 2700, 2000, M.SENS_OK),
    (300, -1700, 2000, M.SENS_INVERSE),
    (0.3, 2.3, 2000, M.SENS_ECHELLE),
    (300, 350, 2000, M.SENS_INDETERMINE),
    (300, 2300, 0, M.SENS_INDETERMINE),
])
def test_essai_de_sens(avant, apres, charge, res):
    assert M.essai_de_sens(avant, apres, charge) == res


def test_proposer_compteurs():
    E = M.Entite
    entites = [
        E("sensor.shellyproem50_puissance", "shelly", "power", "W", "Compteur réseau"),
        E("sensor.uhome_puissance_reseau", "ucaness", "power", "W"),
        E("sensor.shelly_pv", "shelly", "power", "W", "Production solaire"),
        E("sensor.linky_papp", "teleinfo", "power", "VA"),
        E("sensor.prise_salon", "zha", "power", "W"),
        E("sensor.tic_sinsts", "teleinfo", "power", "W"),
        E("sensor.temperature", "zha", "temperature", "°C"),
    ]
    p = M.proposer_compteurs(entites)
    assert p[0] == "sensor.shellyproem50_puissance" and "sensor.tic_sinsts" in p
    assert not {"sensor.uhome_puissance_reseau", "sensor.shelly_pv", "sensor.linky_papp", "sensor.temperature"} & set(p)


def test_pince_uhome_pour_les_charges_lentes():
    pince = L("uhome_pince", -1500, age=20, nature=M.CLOUD_MESURE)
    m = M.consolider([], L("uhome", -900, age=60, nature=M.CLOUD), T, cloud_mesure=pince)
    assert m.nature == M.CLOUD_MESURE and m.surplus_w == 1500
    assert not m.pilotable and m.pilotable_lent


def test_pince_uhome_trop_ancienne_ou_douteuse():
    vieille = L("uhome_pince", -1500, age=90, nature=M.CLOUD_MESURE)
    m = M.consolider([], L("uhome", -900, age=60, nature=M.CLOUD), T, cloud_mesure=vieille)
    assert m.nature == M.CLOUD and not m.pilotable_lent
    pince = L("uhome_pince", 1500, age=5, nature=M.CLOUD_MESURE)
    m = M.consolider([], None, T, cloud_mesure=pince, anomalies_uhome=[M.INVERSEE])
    assert m.nature == M.CLOUD_MESURE and not m.pilotable_lent


def test_compteur_local_passe_avant_la_pince():
    m = M.consolider([L("sensor.em", -800)], None, T, cloud_mesure=L("uhome_pince", -1500, age=5, nature=M.CLOUD_MESURE))
    assert m.nature == M.LOCALE and m.surplus_w == 800 and m.pilotable and m.pilotable_lent


def test_pince_en_valeur_absolue_ne_cree_jamais_de_surplus():
    """Si l'API renvoyait une valeur sans signe, l'injection apparaîtrait comme du soutirage :
    aucun surplus, donc aucune charge allumée à tort (échec sûr), visible pendant la simulation."""
    m = M.consolider([], None, T, cloud_mesure=L("uhome_pince", abs(-1500), age=5, nature=M.CLOUD_MESURE))
    assert m.surplus_w == 0
