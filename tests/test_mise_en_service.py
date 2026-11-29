"""Tests de la mise en service installateur (mise_en_service.py, Python pur). Données INVENTÉES :
numéros de série et réponses de l'API sont fictifs.

Usage : pytest -p no:homeassistant -p no:socket tests/test_mise_en_service.py

Parcours retenu le 29/11/2026 : Ucan repère seul l'appareil ajouté dans l'application UCANESS.
Les cas reprennent le tableau « Recette du premier lot » de la passation.
"""
import importlib.util
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "ucaness_mise_en_service", ROOT / "custom_components" / "ucaness" / "mise_en_service.py"
)
M = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = M
spec.loader.exec_module(M)

T0 = 1_796_000_000.0            # heure fictive
SN = "REWZZ00X0001"             # numéro de série fictif
DEVICE = "MA-ZZTEST01"
ANCIEN = {"device_id": "MA-ZZANCIEN", "device_sn": "REWZZ00X0999", "inverter_model": "mr"}


def _registre():
    r = M.Registre([
        M.Site("site-a", "Chantier Dupont", ["inst-1"]),
        M.Site("site-b", "Chantier Martin", ["inst-1"]),
        M.Site("site-c", "Chantier d'un autre installateur", ["inst-2"]),
    ])
    r.observer([ANCIEN], {}, T0 - 3600)          # premier relevé du compte : un appareil déjà là
    return r


def _app(sn=SN, device_id=DEVICE):
    # Forme constatée le 29/11/2026 : numéro de série dans device_sn.
    return {"device_id": device_id, "device_sn": sn, "inverter_model": "mr", "is_online": True}


def _statut(t, work_state=2, is_online=True, **mesures):
    # Forme constatée le 29/11/2026 : work_state 2 (« PV on grid ») en marche normale, is_online, timestamp.
    return {"work_state": work_state, "is_online": is_online, "timestamp": int(t), "grid_power": 420, "soc": 55, **mesures}


def _mes(r, sn=SN):
    return r.mises_en_service[M.normaliser(sn)]


# ------------------------------------------------------------------ fonctions pures

def test_lire_numero():
    assert M.lire_numero("REWZZ00X0001") == "REWZZ00X0001"
    assert M.lire_numero("  REWZZ00X0001\n") == "REWZZ00X0001"
    assert M.lire_numero("https://exemple.invalid/bind?sn=REWZZ00X0001") == "REWZZ00X0001"
    assert M.lire_numero("SN:REWZZ00X0001;PN:UHOME") == "REWZZ00X0001"
    for texte in (None, "", "   ", "abc", "é@#!", "https://exemple.invalid/"):
        assert M.lire_numero(texte) is None


def test_masquer_et_identifiant():
    assert M.masquer(SN) == "••••0001" and "ZZ00" not in M.masquer(SN)
    assert M.identifiant(_app()) == SN
    assert M.identifiant({"device_id": "MA-X1"}) == "MA-X1"
    assert M.correspond("rewzz00x0001", _app()) and not M.correspond(SN, ANCIEN)


# ------------------------------------------------------------------ parcours standard

def test_parcours_standard_ucan_repere_seul_un_geste_aucun_scan():
    r = _registre()
    res = r.mettre_en_service("site-a", "inst-1", T0)
    assert res.blocage == M.ATTENTE_APPAREIL and "UCANESS" in res.action

    r.observer([ANCIEN], {}, T0 + 20)                       # rien de nouveau
    assert r.attentes["site-a"].blocage == M.ATTENTE_APPAREIL

    assert r.observer([ANCIEN, _app()], {}, T0 + 50) == ["site-a"]    # ajouté dans UCANESS
    mes = _mes(r)
    assert mes.site_id == "site-a" and mes.automatique and mes.etape == M.RATTACHE and mes.blocage is None
    assert "site-a" not in r.attentes

    r.observer([ANCIEN, _app()], {DEVICE: _statut(T0 + 170)}, T0 + 180)
    assert mes.terminee and len(r.mises_en_service) == 1

    rap = M.rapport(mes, r.sites["site-a"])
    assert rap["finalise"] and rap["rattachement"] == "automatique"
    assert rap["gestes_ucan"] == 1 and rap["objectifs"] == {"gestes": True, "premiere_mesure": True}
    assert rap["delai_premiere_mesure_s"] == 130
    assert rap["reglages_saisis"] == 0 and rap["reglages_usine_conserves"] is True
    assert "Puissance réseau mesurée" in rap["mesures_disponibles"] and rap["actions_restantes"] == []
    texte = json.dumps(rap, ensure_ascii=False)
    assert SN not in texte and "ZZTEST" not in texte


def test_appareil_ajoute_juste_avant_mettre_en_service():
    """L'installateur ajoute l'UHome dans UCANESS puis ouvre Ucan : elle est reprise."""
    r = _registre()
    r.observer([ANCIEN, _app()], {}, T0 - 120)
    r.mettre_en_service("site-a", "inst-1", T0)
    r.observer([ANCIEN, _app()], {DEVICE: _statut(T0 + 5)}, T0 + 10)
    mes = _mes(r)
    assert mes.terminee and mes.horodatages[M.DETECTE] == T0 - 120


def test_appareil_deja_present_au_premier_releve_n_est_pas_pris_seul():
    r = _registre()
    r.mettre_en_service("site-a", "inst-1", T0)
    r.observer([ANCIEN], {}, T0 + 30)
    assert r.mises_en_service == {} and r.attentes["site-a"].blocage == M.ATTENTE_APPAREIL
    res = r.choisir("site-a", ANCIEN["device_sn"], "inst-1", T0 + 40, [ANCIEN])   # choix explicite possible
    assert res.mise_en_service.site_id == "site-a" and not res.mise_en_service.automatique


def test_etapes_jamais_en_arriere():
    r = _registre()
    r.mettre_en_service("site-a", "inst-1", T0)
    r.observer([_app()], {DEVICE: _statut(T0 + 60)}, T0 + 60)
    r.observer([], {}, T0 + 600)
    assert _mes(r).etape == M.PREMIERES_MESURES


# ------------------------------------------------------------------ ambiguïté

def test_deux_nouveaux_appareils_choix_demande():
    r = _registre()
    r.mettre_en_service("site-a", "inst-1", T0)
    deux = [_app(), _app("REWZZ00X0002", "MA-ZZTEST02")]
    r.observer(deux, {}, T0 + 30)
    attente = r.attentes["site-a"]
    assert attente.blocage == M.APPAREIL_A_CHOISIR and set(attente.candidats) == {SN, "REWZZ00X0002"}
    assert r.mises_en_service == {}
    res = r.choisir("site-a", "REWZZ00X0002", "inst-1", T0 + 40, deux)
    assert res.mise_en_service.gestes == 2 and not res.mise_en_service.automatique
    r.observer(deux, {"MA-ZZTEST02": _statut(T0 + 50)}, T0 + 50)
    assert _mes(r, "REWZZ00X0002").terminee
    assert M.normaliser(SN) not in r.mises_en_service          # l'autre reste libre


def test_deux_chantiers_en_attente_pas_de_rattachement_automatique():
    r = _registre()
    r.mettre_en_service("site-a", "inst-1", T0)
    r.mettre_en_service("site-b", "inst-1", T0 + 5)
    r.observer([_app()], {}, T0 + 30)
    assert r.mises_en_service == {}
    assert r.attentes["site-a"].blocage == r.attentes["site-b"].blocage == M.APPAREIL_A_CHOISIR


def test_numero_saisi_invalide_ou_absent_du_compte():
    r = _registre()
    r.mettre_en_service("site-a", "inst-1", T0)
    assert r.choisir("site-a", "??", "inst-1", T0, []).blocage == M.NUMERO_INVALIDE
    assert r.choisir("site-a", "REWZZ00X7777", "inst-1", T0, [_app()]).blocage == M.NUMERO_INVALIDE
    assert r.mises_en_service == {}


# ------------------------------------------------------------------ droits

def test_droits_insuffisants_aucun_rattachement():
    r = _registre()
    assert r.mettre_en_service("site-c", "inst-1", T0).blocage == M.DROITS_INSUFFISANTS
    assert r.choisir("site-c", SN, "inst-1", T0, [_app()]).blocage == M.DROITS_INSUFFISANTS
    assert r.attentes == {} and r.mises_en_service == {}


# ------------------------------------------------------------------ double appui, reprise

def test_double_appui_et_relance_meme_etat():
    r = _registre()
    a1 = r.mettre_en_service("site-a", "inst-1", T0).attente
    a2 = r.mettre_en_service("site-a", "inst-1", T0 + 5).attente
    assert a1 is a2 and a1.depuis == T0 and len(r.attentes) == 1
    r.observer([_app()], {}, T0 + 30)
    r.observer([_app()], {}, T0 + 35)                            # relance réseau
    assert len(r.mises_en_service) == 1
    assert r.mettre_en_service("site-a", "inst-1", T0 + 40).mise_en_service is _mes(r)


def test_reprise_apres_fermeture_depuis_l_etat_enregistre():
    r = _registre()
    r.mettre_en_service("site-a", "inst-1", T0)
    stocke = json.loads(json.dumps(r.vers_dict()))              # fermeture de l'app
    r2 = M.Registre.depuis_dict(stocke)
    assert r2.reprendre("inst-1") == ["site-a"]
    r2.observer([ANCIEN, _app()], {}, T0 + 200)                  # ANCIEN reste ancien après reprise
    assert list(r2.mises_en_service) == [M.normaliser(SN)]
    r2.observer([ANCIEN, _app()], {DEVICE: _statut(T0 + 290)}, T0 + 300)
    assert _mes(r2).terminee and r2.reprendre("inst-1") == []


def test_migration_du_stockage_v1():
    v1 = {"version": 1, "sites": [{"id": "site-a", "nom": "A", "installateurs": ["inst-1"]}],
          "mises_en_service": [
              {"dongle": SN, "site_id": "site-a", "installateur": "inst-1", "etape": "associe",
               "horodatages": {"scan_reconnu": T0, "associe": T0 + 30}, "scans": 2},
              {"dongle": "REWZZ00X0002", "site_id": None, "installateur": "inst-1", "etape": "scan_reconnu"},
          ]}
    r = M.Registre.depuis_dict(v1)
    mes = _mes(r)
    assert mes.etape == M.RATTACHE and mes.horodatages == {M.DETECTE: T0, M.RATTACHE: T0 + 30}
    assert len(r.mises_en_service) == 1 and r.vers_dict()["version"] == 2
    with pytest.raises(ValueError):
        M.Registre.depuis_dict({"version": 99})


# ------------------------------------------------------------------ appareil déjà rattaché

def test_deja_rattache_site_accessible():
    r = _registre()
    r.mettre_en_service("site-a", "inst-1", T0)
    r.observer([_app()], {}, T0 + 30)
    r.mettre_en_service("site-b", "inst-1", T0 + 60)
    res = r.choisir("site-b", SN, "inst-1", T0 + 70, [_app()])
    assert res.blocage == M.DEJA_ASSOCIE and res.site_existant == "site-a"
    assert _mes(r).site_id == "site-a"                          # pas de transfert implicite


def test_deja_rattache_site_non_accessible_rien_n_est_devoile():
    r = _registre()
    r.mettre_en_service("site-c", "inst-2", T0)
    r.observer([_app()], {}, T0 + 30)
    res = r.choisir("site-a", SN, "inst-1", T0 + 40, [_app()])
    assert res.blocage == M.DEJA_ASSOCIE and res.site_existant is None and res.mise_en_service is None
    r.mettre_en_service("site-a", "inst-1", T0 + 50)
    r.observer([_app()], {}, T0 + 60)                            # déjà pris : jamais proposé
    assert r.attentes["site-a"].candidats == [] and _mes(r).site_id == "site-c"


# ------------------------------------------------------------------ rattaché sans mesure

def test_hors_ligne_action_apres_le_delai_rapport_non_finalise():
    r = _registre()
    r.mettre_en_service("site-a", "inst-1", T0)
    r.observer([_app()], {DEVICE: {"work_state": 2, "is_online": False}}, T0 + 20)
    mes = _mes(r)
    assert mes.etape == M.RATTACHE and mes.blocage is None       # connexion en cours
    r.observer([_app()], {DEVICE: {"work_state": 2, "is_online": False}}, T0 + 20 + M.DELAI_HORS_LIGNE_S)
    assert mes.blocage == M.HORS_LIGNE
    rap = M.rapport(mes)
    assert rap["finalise"] is False and rap["actions_restantes"][0] == mes.action
    assert "UHome en ligne" in rap["actions_restantes"]


def test_mesures_anciennes_sans_heure_ou_alarme_ne_closent_pas():
    r = _registre()
    r.mettre_en_service("site-a", "inst-1", T0)
    r.observer([_app()], {DEVICE: _statut(T0 - 900)}, T0 + 30)
    mes = _mes(r)
    assert mes.etape == M.EN_LIGNE and mes.blocage == M.MESURES_ANCIENNES
    r.observer([_app()], {DEVICE: {"work_state": 2, "is_online": True, "grid_power": 300}}, T0 + 60)
    assert mes.blocage == M.FRAICHEUR_INCONNUE
    r.observer([_app()], {DEVICE: _statut(T0 + 90, alarm_status=1)}, T0 + 90)
    assert mes.blocage == M.ALARME and not mes.terminee


def test_ajout_ucaness_pas_encore_fait_chantier_reprenable():
    r = _registre()
    r.mettre_en_service("site-a", "inst-1", T0)
    for t in (30, 120, 900):
        r.observer([ANCIEN], {}, T0 + t)
    assert r.attentes["site-a"].blocage == M.ATTENTE_APPAREIL and r.reprendre("inst-1") == ["site-a"]


# ------------------------------------------------------------------ remontée

def test_horodatage_en_millisecondes_et_iso():
    assert M.evaluer_remontee({"is_online": True, "update_time": int(T0 * 1000)}, T0 + 10).valide
    assert M.evaluer_remontee({"is_online": True, "report_time": "2026-11-29T08:00:00Z"},
                              1_795_939_210.0).horodatage == 1_795_939_200.0


def test_remontee_vide_ou_work_state_absent_hors_ligne():
    assert M.evaluer_remontee(None, T0).blocage == M.HORS_LIGNE
    assert M.evaluer_remontee({"grid_power": 10}, T0).en_ligne is False


# ------------------------------------------------------------------ diagnostic de work_state (ucaness.tester_api)

def test_masquer_identifiants_recursif():
    brut = {"device_id": "MA-ZZTEST01", "sn": SN, "soc": 55, "liste": [{"mac": "AA:BB:CC:DD:EE:FF", "x": 1}]}
    m = M.masquer_identifiants(brut)
    assert m["sn"] == "••••0001" and m["soc"] == 55 and m["liste"][0]["x"] == 1
    assert "ZZTEST" not in str(m) and "AA:BB" not in str(m)


def test_diagnostic_work_state_meme_valeur_que_le_portail():
    d = M.diagnostic_work_state({"work_state": 2, "timestamp": int(T0 - 30), "grid_power": 100},
                                {"work_state": 2, "work_state_str": "PV on grid"}, T0)
    assert d["work_state_api_tierce"] == d["work_state_portail"] == 2
    assert "encodage du portail" in d["conclusion"] and "PV on grid" in d["conclusion"]
    assert d["lecture_selon_la_documentation"]["blocage"] is None         # work_state 2 n'est plus une alarme
    assert d["champ_horodatage"] == "timestamp" and d["age_mesures_s"] == 30


def test_diagnostic_work_state_absent_ou_different():
    assert "absent" in M.diagnostic_work_state({}, {"work_state": 2}, T0)["conclusion"]
    assert "différente" in M.diagnostic_work_state({"work_state": 0}, {"work_state": 2}, T0)["conclusion"]


def test_statut_reel_du_29_11_marche_normale_valide():
    """Forme relevée sur l'UHome 6K de Thomas le 29/11/2026 (valeurs inventées) : work_state 2 = normal."""
    statut = {"work_state": 2, "is_online": True, "timestamp": int(T0 - 8), "grid_power": 2260,
              "load_power": 1703, "solar_power": 2012, "battery_power": 2569, "soc": 120, "wifi_name": "Box-TEST"}
    r = M.evaluer_remontee(statut, T0)
    assert r.en_ligne and r.valide and r.blocage is None
    assert M.masquer_identifiants(statut)["wifi_name"] == "••••TEST"


def test_hors_ligne_par_is_online():
    assert M.evaluer_remontee({"work_state": 2, "is_online": False, "timestamp": int(T0)}, T0).blocage == M.HORS_LIGNE
