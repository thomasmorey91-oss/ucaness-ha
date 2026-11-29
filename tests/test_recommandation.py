"""Tests de la recharge recommandée (recommandation.py, Python pur). Données INVENTÉES, aucune marque.

Usage : pytest -p no:homeassistant -p no:socket tests/test_recommandation.py
"""
import importlib.util
import pathlib
import sys
import types
from datetime import time

ROOT = pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "ucaness"
# Paquet minimal pour les imports relatifs, sans charger Home Assistant.
pkg = types.ModuleType("ucpur")
pkg.__path__ = [str(ROOT)]
sys.modules["ucpur"] = pkg
for nom in ("recharge", "recommandation"):
    spec = importlib.util.spec_from_file_location(f"ucpur.{nom}", ROOT / f"{nom}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
C = sys.modules["ucpur.recharge"]
R = sys.modules["ucpur.recommandation"]

HC = (time(23, 0), time(7, 0))
BORNE_MONO = C.Profil(type=C.BORNE, intensite="number.x", puissance="sensor.p", phases=1, intensite_max_a=32, puissance_souscrite_kva=12)
VOITURE = R.Vehicule(50, 7.4, 1, 16)


def maison(surplus, jours=30, creuses=True):
    return R.Maison(surplus, jours, HC if creuses else None, 0.25, 0.18 if creuses else None, 0.04, True)


def test_beaucoup_de_soleil_voiture_presente_surplus_seul():
    r = R.recommander(BORNE_MONO, VOITURE, R.Usage(30, "journee", time(8)), maison(12))
    assert r.strategie == R.SURPLUS_SEUL and r.couverture_solaire == 1.0
    assert r.gain_euros_an and r.gain_euros_an[0] > 0 and r.depart == "08:00"


def test_voiture_absente_en_journee_heures_creuses():
    r = R.recommander(BORNE_MONO, VOITURE, R.Usage(40, "soir", time(7, 30)), maison(3))
    assert r.strategie == R.HEURES_CREUSES
    assert {a["strategie"] for a in r.alternatives} >= {R.SURPLUS_SEUL, R.SURPLUS_PUIS_CREUSES}


def test_contrat_sans_heures_creuses():
    r = R.recommander(BORNE_MONO, VOITURE, R.Usage(40, "soir", None), maison(3, creuses=False))
    assert r.strategie == R.SURPLUS_PUIS_PROGRAMME
    assert all(a["strategie"] not in (R.HEURES_CREUSES, R.SURPLUS_PUIS_CREUSES) for a in r.alternatives)
    assert "heure de départ habituelle" in r.manquants


def test_borne_triphasee_voiture_monophasee():
    tri = C.Profil(type=C.BORNE, intensite="number.x", phases=3, intensite_max_a=16)
    r = R.recommander(tri, R.Vehicule(60, 7.4, 1, 17), R.Usage(30, "journee", time(8)), maison(10))
    assert r.puissance_max_w == 16 * 230 and r.seuil_demarrage_w == 6 * 230
    assert any("une phase" in m for m in r.motifs)


def test_borne_et_voiture_triphasees_conseil_1p3p():
    tri = C.Profil(type=C.BORNE, intensite="number.x", phases=3, intensite_max_a=16)
    r = R.recommander(tri, R.Vehicule(60, 11, 3, 17), R.Usage(30, "journee", time(8)), maison(10))
    assert r.seuil_demarrage_w == 6 * 230 * 3
    assert any(c["cle"] == "commutation_1p3p" for c in r.conseils)


def test_prise_classique_et_besoin_important():
    prise = C.Profil(type=C.PRISE, commande="switch.p", type_prise="classique", puissance_prise_w=1800)
    r = R.recommander(prise, VOITURE, R.Usage(120, "soir", time(6)), maison(2))
    cles = {c["cle"] for c in r.conseils}
    assert {"prise_classique", "puissance_insuffisante", "reprise", "mesure"} <= cles


def test_prise_modulee_par_le_vehicule():
    prise = C.Profil(type=C.PRISE, commande="switch.p", intensite_vehicule="number.voiture_courant", puissance_prise_w=3200)
    r = R.recommander(prise, VOITURE, R.Usage(30, "journee", time(8)), maison(8))
    assert r.seuil_demarrage_w == 6 * 230


def test_peu_de_mesures_choix_prudent_et_manquants():
    r = R.recommander(BORNE_MONO, VOITURE, R.Usage(30, "journee", time(8)), maison(12, jours=5))
    assert r.strategie == R.HEURES_CREUSES and r.couverture_solaire is None
    assert "14 jours de mesures du surplus" in r.manquants


def test_rien_a_piloter():
    assert R.recommander(C.Profil(type=C.AUCUN), VOITURE, R.Usage(), maison(10)).strategie == R.OBSERVER
    r = R.recommander(C.Profil(type=C.SUIVI, puissance="sensor.p"), VOITURE, R.Usage(), maison(10))
    assert r.strategie == R.OBSERVER and r.conseils[0]["cle"] == "rendre_pilotable"


def test_plafond_de_l_abonnement():
    petit = C.Profil(type=C.BORNE, intensite="number.x", phases=1, intensite_max_a=32, puissance_souscrite_kva=6)
    r = R.recommander(petit, VOITURE, R.Usage(30, "soir", time(8)), maison(2))
    assert r.puissance_max_w == 5400 and any("plafonnée" in m for m in r.motifs)


def test_export_lisible():
    d = R.recommander(BORNE_MONO, VOITURE, R.Usage(30, "journee", time(8)), maison(12)).vers_dict()
    assert set(d["gain_euros_an"]) == {"bas", "haut"} and isinstance(d["puissance_max_w"], int)
