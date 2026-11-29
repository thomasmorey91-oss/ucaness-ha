"""Tests du socle du lot 0 : registre des capacités, critères chiffrés, journal des décisions,
matrice des capacités. Python pur, données INVENTÉES.

Usage : pytest -p no:homeassistant -p no:socket tests/test_socle.py
"""
import importlib.util
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "ucaness"


def _charger(nom):
    spec = importlib.util.spec_from_file_location(f"ucaness_{nom}", PKG / f"{nom}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


cap = _charger("capacites")
crit = _charger("criteres")
jour = _charger("journal")

UHOME = cap.Module("uhome-1", "uhome", frozenset({cap.MESURE_UHOME, cap.MESURE_RESEAU}))
TARIF = cap.Module("contrat", "tarif", frozenset({cap.TARIF}))
RELAIS = cap.Module("switch.shelly_ce_1", "relais_chauffe_eau", frozenset({cap.RELAIS_CHAUFFE_EAU}))


def _etats(modules, **kw):
    return {e.cle: e for e in cap.evaluer(modules, **kw)}


# ------------------------------------------------------------------ registre des capacités

def test_toutes_les_fonctions_toujours_listees():
    assert set(_etats([])) == set(cap.PAR_CLE)
    assert all(e.statut == cap.EN_ATTENTE for e in _etats([]).values())


def test_fonction_en_attente_dit_ce_qui_manque():
    e = _etats([UHOME, TARIF])
    assert e["mode_alerte"].statut == cap.EN_ATTENTE
    assert e["mode_alerte"].message == "Mode alerte avant une coupure · en attente du raccordement de la sortie de secours"
    assert e["recharge_ve"].manquants == ["borne_modulable|prise_pilotee"]
    assert " ou " in e["recharge_ve"].message


def test_ajouter_un_module_le_brancher_suffit():
    avant = _etats([UHOME, TARIF])
    apres = _etats([UHOME, TARIF, RELAIS])
    assert avant["chauffe_eau"].statut == cap.EN_ATTENTE
    assert apres["chauffe_eau"].statut == cap.DETECTEE          # commande : passe par son essai
    # rien d'autre ne change
    assert [c for c in cap.PAR_CLE if avant[c].statut != apres[c].statut] == ["chauffe_eau"]


def test_fonction_de_lecture_active_d_office():
    assert _etats([UHOME])["suivi"].statut == cap.ACTIVE
    assert _etats([UHOME])["surplus"].statut == cap.ACTIVE


def test_retirer_un_module_ne_casse_que_ses_fonctions():
    essais = {"chauffe_eau": cap.ACTIVE, "pilotage_nuit": cap.ACTIVE}
    debranche = cap.Module(RELAIS.id, RELAIS.role, RELAIS.apporte, disponible=False)
    e = _etats([UHOME, TARIF, debranche], essais=essais)
    assert e["chauffe_eau"].statut == cap.EN_ATTENTE
    assert e["pilotage_nuit"].statut == cap.ACTIVE


def test_remplacer_un_module_demande_un_nouvel_essai_sans_reconfigurer():
    essais = {"chauffe_eau": cap.ACTIVE}
    faits_avec = {"chauffe_eau": {"relais_chauffe_eau": RELAIS.id}}
    neuf = cap.Module("switch.shelly_ce_2", "relais_chauffe_eau", RELAIS.apporte)
    assert _etats([UHOME, RELAIS], essais=essais, modules_essayes=faits_avec)["chauffe_eau"].statut == cap.ACTIVE
    e = _etats([UHOME, neuf], essais=essais, modules_essayes=faits_avec)["chauffe_eau"]
    assert e.statut == cap.A_RETESTER and e.modules == ["uhome", "relais_chauffe_eau"]


def test_statut_d_essai_inconnu_ramene_a_detectee():
    assert _etats([UHOME, TARIF], essais={"pilotage_nuit": "n_importe_quoi"})["pilotage_nuit"].statut == cap.DETECTEE


def test_en_attente_et_export():
    etats = cap.evaluer([UHOME])
    assert {e.cle for e in cap.en_attente(etats)} >= {"chauffe_eau", "mode_alerte"}
    json.dumps(cap.vers_dict(etats), ensure_ascii=False)


# ------------------------------------------------------------------ critères chiffrés

def test_criteres_par_defaut_du_plan():
    d = crit.defauts()
    assert d["fraicheur_locale_s"] == 30 and d["fraicheur_cloud_decision_s"] == 300
    assert d["bascules_par_heure_max"] == 6 and d["qr_gestes_max"] == 3 and d["qr_premiere_mesure_s"] == 300
    for c in crit.CRITERES:
        assert c.minimum <= c.defaut <= c.maximum


def test_option_valide_appliquee_invalide_ignoree():
    e = crit.depuis_options({"criteres": {
        "fraicheur_locale_s": 20, "bascules_par_heure_max": 999, "verif_relais_s": "abc", "ancien_critere": 1,
    }})
    assert e["fraicheur_locale_s"] == 20
    assert e["bascules_par_heure_max"] == 6 and e["verif_relais_s"] == 10
    assert "ancien_critere" not in e
    assert crit.depuis_options(None) == crit.defauts()


def test_seuils_d_effet_incoherents_reviennent_aux_defauts():
    e = crit.depuis_options({"criteres": {"effet_partiel_pct": 70, "effet_confirme_pct": 60}})
    assert (e["effet_partiel_pct"], e["effet_confirme_pct"]) == (20, 80)


# ------------------------------------------------------------------ journal des décisions

@pytest.mark.parametrize("attendu,observe,fraiche,effet", [
    (2000, 1900, True, jour.CONFIRME),
    (2000, 1600, True, jour.CONFIRME),
    (2000, 1000, True, jour.PARTIEL),
    (2000, 300, True, jour.SANS_EFFET),
    (2000, -200, True, jour.SANS_EFFET),
    (-2000, -1800, True, jour.CONFIRME),     # arrêt : la puissance baisse comme prévu
    (2000, 1900, False, jour.INDETERMINE),
    (2000, None, True, jour.INDETERMINE),
    (0, 0, True, jour.INDETERMINE),
])
def test_classement_de_l_effet(attendu, observe, fraiche, effet):
    assert jour.classer_effet(attendu, observe, fraiche) == effet


def test_decision_fictive_ecrite_puis_relue():
    j = jour.Journal()
    d = j.ecrire(jour.Decision(1_796_000_000, "site-a", "switch.shelly_ce_1", jour.SIMULATION,
                               "Surplus de 2,1 kW pendant 2 min", {"etat": "on"}, expiration=1_796_003_600))
    j.constater(d, None, jour.INDETERMINE)
    relu = jour.Journal.depuis_dict(json.loads(json.dumps(j.vers_dict())))
    [r] = relu.lire(site="site-a")
    assert r.motif.startswith("Surplus") and r.effet == jour.INDETERMINE and r.expiration == 1_796_003_600


def test_deux_sites_sans_melange():
    j = jour.Journal()
    for site in ("site-a", "site-b", "site-a"):
        j.ecrire(jour.Decision(0, site, "x", jour.SIMULATION, "test", {}))
    assert len(j.lire(site="site-a")) == 2 and len(j.lire(site="site-b")) == 1


def test_journal_refuse_mode_ou_effet_inconnu():
    j = jour.Journal()
    with pytest.raises(ValueError):
        j.ecrire(jour.Decision(0, "s", "e", "envoi", "m", {}))
    d = j.ecrire(jour.Decision(0, "s", "e", jour.REEL, "m", {}))
    with pytest.raises(ValueError):
        j.constater(d, True, "bon")


def test_journal_borne():
    j = jour.Journal(taille_max=3)
    for i in range(5):
        j.ecrire(jour.Decision(i, "s", "e", jour.SIMULATION, "m", {}))
    assert [d.horodatage for d in j.lire()] == [2, 3, 4]


# ------------------------------------------------------------------ matrice des capacités

def test_matrice_commence_par_l_uhome_6k_mr():
    m = json.loads((PKG / "donnees" / "matrice_capacites.json").read_text(encoding="utf-8"))
    mr = next(x for x in m["modeles"] if x["inverter_model"] == "mr")
    valeurs = set(m["legende"])
    for cle in ("mesurer", "commander_local", "commander_cloud", "moduler", "relire"):
        assert mr[cle] in valeurs
    assert mr["commander_cloud"] == "oui" and mr["moduler"] == "non"
