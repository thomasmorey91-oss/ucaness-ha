"""Tests de la mise en service par QR code (mise_en_service.py, Python pur). Données INVENTÉES :
QR codes, identifiants de dongle et réponses de l'API sont fictifs.

Usage : pytest -p no:homeassistant -p no:socket tests/test_mise_en_service.py

Les cas reprennent le tableau « Recette du premier lot » de la passation (29/11/2026).
"""
import importlib.util
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "ucaness_mise_en_service", ROOT / "custom_components" / "ucaness" / "mise_en_service.py"
)
mes_mod = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = mes_mod
spec.loader.exec_module(mes_mod)
M = mes_mod

T0 = 1_796_000_000.0            # heure fictive du scan
QR = "WF00TEST0001"             # QR fictif
DEVICE = "MA-TEST0001"


def _registre():
    return M.Registre([
        M.Site("site-a", "Chantier Dupont", ["inst-1"]),
        M.Site("site-b", "Chantier Martin", ["inst-1"]),
        M.Site("site-c", "Chantier d'un autre installateur", ["inst-2"]),
    ])


def _liste(sn=QR, device_id=DEVICE):
    return [{"device_id": device_id, "wifi_sn": sn, "inverter_model": "mr"}]


def _statut(t, work_state=0, **mesures):
    return {"work_state": work_state, "update_time": int(t), "grid_power": 420, "soc": 55, **mesures}


# ------------------------------------------------------------------ lecture du QR code

def test_lire_qr_formes_acceptees():
    assert M.lire_qr("WF00TEST0001") == "WF00TEST0001"
    assert M.lire_qr("  WF00TEST0001\n") == "WF00TEST0001"
    assert M.lire_qr("https://exemple.invalid/bind?sn=WF00TEST0001&x=1") == "WF00TEST0001"
    assert M.lire_qr("https://exemple.invalid/d/WF00TEST0001") == "WF00TEST0001"
    assert M.lire_qr("SN:WF00TEST0001;PN:UHOME") == "WF00TEST0001"


def test_lire_qr_illisible():
    for texte in (None, "", "   ", "abc", "é@#!", "https://exemple.invalid/"):
        assert M.lire_qr(texte) is None


def test_masquer_ne_laisse_que_quatre_caracteres():
    assert M.masquer("WF00TEST0001") == "••••0001"
    assert "TEST" not in M.masquer("WF00TEST0001")
    assert M.masquer("") == "••••"


def test_trouver_appareil_ignore_casse_et_prefixe():
    assert M.trouver_appareil("wf00test0001", _liste()) is not None
    assert M.trouver_appareil("TEST0001", [{"device_id": "MA_TEST0001"}]) is not None
    assert M.trouver_appareil(QR, [{"device_id": "MA-AUTRE"}]) is None


# ------------------------------------------------------------------ parcours standard

def test_parcours_standard_un_scan_zero_reglage_un_rattachement_et_rapport():
    r = _registre()
    res = r.scanner(QR, "inst-1", site_ouvert="site-a", maintenant=T0)
    assert res.mise_en_service.etape == M.SCAN_RECONNU
    assert res.blocage == M.ATTENTE_ASSOCIATION       # étape manuelle UCanPower visible

    r.observer(_liste(), {}, T0 + 40)
    mes = r.mises_en_service[M.normaliser(QR)]
    assert mes.etape == M.ASSOCIE and mes.blocage is None      # « connexion en cours »

    r.observer(_liste(), {DEVICE: _statut(T0 + 150)}, T0 + 160)
    assert mes.etape == M.PREMIERES_MESURES and mes.terminee
    assert len(r.mises_en_service) == 1 and mes.site_id == "site-a"

    rap = M.rapport(mes, r.sites["site-a"])
    assert rap["finalise"] is True
    assert rap["reglages_saisis"] == 0 and rap["reglages_usine_conserves"] is True
    assert rap["gestes"] == 1 and rap["objectifs"] == {"gestes": True, "premiere_mesure": True}
    assert rap["delai_premiere_mesure_s"] == 160
    assert "Puissance réseau mesurée" in rap["mesures_disponibles"]
    assert rap["actions_restantes"] == []
    assert all(e["confirmee_le"] for e in rap["etapes"])
    # Identifiants masqués : ni le QR ni l'identifiant de l'appareil en clair.
    texte = json.dumps(rap, ensure_ascii=False)
    assert QR not in texte and "TEST0001" not in texte


def test_etapes_jamais_en_arriere():
    r = _registre()
    r.scanner(QR, "inst-1", "site-a", T0)
    r.observer(_liste(), {DEVICE: _statut(T0 + 60)}, T0 + 60)
    mes = r.mises_en_service[M.normaliser(QR)]
    r.observer([], {}, T0 + 600)       # l'appareil disparaît un instant de la liste
    assert mes.etape == M.PREMIERES_MESURES


# ------------------------------------------------------------------ QR illisible, droits

def test_qr_illisible_aucun_rattachement():
    r = _registre()
    res = r.scanner("??", "inst-1", "site-a", T0)
    assert res.blocage == M.QR_ILLISIBLE and res.action
    assert r.mises_en_service == {}


def test_droits_insuffisants_aucun_rattachement():
    r = _registre()
    res = r.scanner(QR, "inst-1", site_ouvert="site-c", maintenant=T0)
    assert res.blocage == M.DROITS_INSUFFISANTS and res.mise_en_service is None
    assert r.mises_en_service == {}


def test_installateur_sans_chantier_depuis_l_accueil():
    r = _registre()
    assert r.scanner(QR, "inst-9", None, T0).blocage == M.DROITS_INSUFFISANTS
    assert r.mises_en_service == {}


# ------------------------------------------------------------------ site ambigu

def test_depuis_l_accueil_un_seul_chantier_preselectionne():
    r = M.Registre([M.Site("site-a", "Chantier Dupont", ["inst-1"])])
    res = r.scanner(QR, "inst-1", None, T0)
    assert res.mise_en_service.site_id == "site-a" and res.blocage == M.ATTENTE_ASSOCIATION


def test_depuis_l_accueil_plusieurs_chantiers_choix_demande():
    r = _registre()
    res = r.scanner(QR, "inst-1", None, T0)
    assert res.blocage == M.SITE_A_CHOISIR
    assert set(res.sites_proposes) == {"site-a", "site-b"}     # jamais le site d'un autre
    r.observer(_liste(), {DEVICE: _statut(T0 + 30)}, T0 + 30)
    assert res.mise_en_service.etape == M.SCAN_RECONNU          # rien n'avance sans choix
    choix = r.choisir_site(QR, "site-b", "inst-1")
    assert choix.mise_en_service.site_id == "site-b" and choix.mise_en_service.gestes == 2
    r.observer(_liste(), {DEVICE: _statut(T0 + 60)}, T0 + 60)
    assert choix.mise_en_service.terminee


def test_choix_d_un_site_non_attribue_refuse():
    r = _registre()
    r.scanner(QR, "inst-1", None, T0)
    assert r.choisir_site(QR, "site-c", "inst-1").blocage == M.DROITS_INSUFFISANTS
    assert r.mises_en_service[M.normaliser(QR)].site_id is None


# ------------------------------------------------------------------ double scan, reprise

def test_double_scan_et_relance_meme_association():
    r = _registre()
    premier = r.scanner(QR, "inst-1", "site-a", T0).mise_en_service
    second = r.scanner(QR.lower(), "inst-1", "site-a", T0 + 5).mise_en_service
    depuis_accueil = r.scanner(QR, "inst-1", None, T0 + 9).mise_en_service
    assert premier is second is depuis_accueil
    assert len(r.mises_en_service) == 1 and premier.scans == 3 and premier.gestes == 1
    assert premier.horodatages[M.SCAN_RECONNU] == T0           # l'heure du premier scan reste


def test_reprise_apres_fermeture_depuis_l_etat_enregistre():
    r = _registre()
    r.scanner(QR, "inst-1", "site-a", T0)
    r.observer(_liste(), {}, T0 + 30)
    stocke = json.loads(json.dumps(r.vers_dict()))              # fermeture de l'app
    r2 = M.Registre.depuis_dict(stocke)
    mes = r2.mises_en_service[M.normaliser(QR)]
    assert mes.etape == M.ASSOCIE and [m.dongle for m in r2.reprendre("inst-1")] == [QR]
    res = r2.scanner(QR, "inst-1", "site-a", T0 + 400)
    assert res.mise_en_service is mes and mes.etape == M.ASSOCIE
    r2.observer(_liste(), {DEVICE: _statut(T0 + 410)}, T0 + 420)
    assert mes.terminee and r2.reprendre("inst-1") == []


def test_stockage_plus_recent_refuse():
    import pytest
    with pytest.raises(ValueError):
        M.Registre.depuis_dict({"version": 99})


# ------------------------------------------------------------------ dongle déjà associé

def test_deja_associe_site_accessible_ouvre_le_site():
    r = _registre()
    r.scanner(QR, "inst-1", "site-a", T0)
    res = r.scanner(QR, "inst-1", "site-b", T0 + 10)
    assert res.blocage == M.DEJA_ASSOCIE and res.site_existant == "site-a"
    assert r.mises_en_service[M.normaliser(QR)].site_id == "site-a"     # pas de transfert implicite


def test_deja_associe_site_non_accessible_rien_n_est_devoile():
    r = _registre()
    r.scanner(QR, "inst-2", "site-c", T0)
    res = r.scanner(QR, "inst-1", "site-a", T0 + 10)
    assert res.blocage == M.DEJA_ASSOCIE
    assert res.site_existant is None and res.mise_en_service is None
    res = r.scanner(QR, "inst-1", None, T0 + 20)
    assert res.blocage == M.DEJA_ASSOCIE and res.mise_en_service is None
    assert r.mises_en_service[M.normaliser(QR)].site_id == "site-c"


# ------------------------------------------------------------------ reconnu sans mesure

def test_associe_hors_ligne_action_apres_le_delai_rapport_non_finalise():
    r = _registre()
    r.scanner(QR, "inst-1", "site-a", T0)
    r.observer(_liste(), {DEVICE: {"work_state": 3}}, T0 + 20)
    mes = r.mises_en_service[M.normaliser(QR)]
    assert mes.etape == M.ASSOCIE and mes.blocage is None       # connexion en cours
    r.observer(_liste(), {DEVICE: {"work_state": 3}}, T0 + 20 + M.DELAI_HORS_LIGNE_S)
    assert mes.blocage == M.HORS_LIGNE and mes.action
    rap = M.rapport(mes)
    assert rap["finalise"] is False
    assert rap["actions_restantes"][0] == mes.action
    assert "UHome en ligne" in rap["actions_restantes"]


def test_mesures_anciennes_ou_sans_heure_ne_closent_pas():
    r = _registre()
    r.scanner(QR, "inst-1", "site-a", T0)
    mes = r.mises_en_service[M.normaliser(QR)]
    r.observer(_liste(), {DEVICE: _statut(T0 - 900)}, T0 + 30)
    assert mes.etape == M.EN_LIGNE and mes.blocage == M.MESURES_ANCIENNES
    sans_heure = {"work_state": 0, "grid_power": 300}
    r.observer(_liste(), {DEVICE: sans_heure}, T0 + 60)
    assert mes.etape == M.EN_LIGNE and mes.blocage == M.FRAICHEUR_INCONNUE


def test_alarme_en_ligne_mais_pas_close():
    r = _registre()
    r.scanner(QR, "inst-1", "site-a", T0)
    r.observer(_liste(), {DEVICE: _statut(T0 + 30, work_state=1)}, T0 + 30)
    mes = r.mises_en_service[M.normaliser(QR)]
    assert mes.etape == M.EN_LIGNE and mes.blocage == M.ALARME and not mes.terminee


def test_parcours_fournisseur_separe_reste_reprenable():
    """Le dongle n'apparaît pas encore dans device/list : étape manuelle visible, chantier gardé."""
    r = _registre()
    r.scanner(QR, "inst-1", "site-a", T0)
    for t in (30, 120, 900):
        r.observer([{"device_id": "MA-AUTRE", "wifi_sn": "WF00AUTRE"}], {}, T0 + t)
    mes = r.mises_en_service[M.normaliser(QR)]
    assert mes.etape == M.SCAN_RECONNU and mes.blocage == M.ATTENTE_ASSOCIATION
    assert r.reprendre("inst-1") == [mes]


# ------------------------------------------------------------------ remontée

def test_horodatage_en_millisecondes_et_iso():
    assert M.evaluer_remontee({"work_state": 0, "update_time": int(T0 * 1000)}, T0 + 10).valide
    assert M.evaluer_remontee({"work_state": 0, "report_time": "2026-11-29T08:00:00Z"},
                              1_795_939_210.0).horodatage == 1_795_939_200.0


def test_remontee_vide_ou_work_state_absent_hors_ligne():
    assert M.evaluer_remontee(None, T0).blocage == M.HORS_LIGNE
    assert M.evaluer_remontee({"grid_power": 10}, T0).en_ligne is False


def test_numero_de_serie_de_l_application_ucaness():
    """Forme du numéro de série affiché et demandé par l'application UCANESS (valeur inventée)."""
    assert M.lire_qr("REWZZ00X0000") == "REWZZ00X0000"
    appareils = [{"device_id": "MA-ZZTEST", "sn": "REWZZ00X0000", "inverter_model": "mr"}]
    assert M.trouver_appareil("rewzz00x0000", appareils)["device_id"] == "MA-ZZTEST"
