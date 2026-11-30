"""Tests des suggestions chiffrées (suggestions.py, Python pur). Données INVENTÉES.

Usage : pytest -p no:homeassistant -p no:socket tests/test_suggestions.py
"""
import importlib.util
import pathlib
import sys
from datetime import date, timedelta

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
import types
_pkg = types.ModuleType("ucsg")
_pkg.__path__ = [str(ROOT / "custom_components" / "ucaness")]
sys.modules["ucsg"] = _pkg
for _nom in ("textes", "suggestions"):
    spec = importlib.util.spec_from_file_location(f"ucsg.{_nom}", ROOT / "custom_components" / "ucaness" / f"{_nom}.py")
    _m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = _m
    spec.loader.exec_module(_m)
S = sys.modules["ucsg.suggestions"]

D0 = date(2026, 11, 1)


def jours(valeurs):
    return {D0 + timedelta(days=i): v for i, v in enumerate(valeurs)}


def test_pas_d_estimation_avant_14_jours():
    assert S.chauffe_eau(jours([5] * 13), 2, 0.17, 0.04) is None
    assert S.sortie_secours(13.8, jours([15] * 13)) is None


def test_chauffe_eau_plafonne_au_besoin_et_fourchette():
    inj = jours([0, 0, 1, 1] + [5] * 20 + [0.5] * 6)            # 30 jours
    s = S.chauffe_eau(inj, 2.0, 0.17, 0.04)
    assert s.periode == {"debut": "2026-11-01", "fin": "2026-11-30", "jours": 30}
    bas, haut = s.kwh_an
    assert haut == pytest.approx(2.0 * 365)                       # plafonné au besoin
    assert 0 <= bas < haut
    assert s.euros_an[1] == pytest.approx(haut * 0.13)
    assert any("sans correction de saison" in h for h in s.hypotheses)


def test_sortie_de_secours_en_heures_sans_euros():
    s = S.sortie_secours(13.8, jours([16.8] * 20))
    assert s.euros_an is None and s.heures_autonomie == pytest.approx(13.8 / 0.7, abs=0.1)


def test_valides_refus_et_gain_nul():
    nul = S.chauffe_eau(jours([0] * 20), 2, 0.17, 0.04)
    ok = S.sortie_secours(13.8, jours([16.8] * 20))
    assert S.valides([nul, ok, None], []) == [ok]
    assert S.valides([ok], ["mode_alerte"]) == []


def test_ecart_de_prix_negatif_jamais_propose():
    s = S.chauffe_eau(jours([5] * 20), 2, 0.03, 0.04)
    assert S.valides([s], []) == []


def test_annonce_seulement_si_nouveau_ou_change_nettement():
    s = S.chauffe_eau(jours([5] * 20), 2, 0.17, 0.04)
    ref = s.valeur_reference
    assert S.a_annoncer([s], {}) == [s]
    assert S.a_annoncer([s], {"chauffe_eau": ref * 1.1}) == []
    assert S.a_annoncer([s], {"chauffe_eau": ref * 1.5}) == [s]


def test_export_lisible():
    d = S.chauffe_eau(jours([5] * 20), 2, 0.17, 0.04).vers_dict()
    assert set(d["euros_an"]) == {"bas", "haut"} and d["fonction"] == "chauffe_eau"


def test_besoin_ballon_selon_type_declare():
    assert S.besoin_ballon("pac") == (2.0, 2.0, "thermodynamique")
    assert S.besoin_ballon("resistif") == (6.0, 6.0, "resistif")
    bas, haut, libelle = S.besoin_ballon(None)
    assert (bas, haut) == (2.0, 6.0) and libelle == "inconnu"


def test_chauffe_eau_fourchette_si_type_inconnu():
    s = S.chauffe_eau(jours([4] * 20), (2.0, 6.0), 0.17, 0.04, "inconnu")
    assert s.kwh_an == (2.0 * 365, 4.0 * 365)
    assert "2 à 6 kWh" in s.hypotheses[0]


# ---------------------------------------------------------------- suivi après l'ajout
AJOUT = date(2026, 12, 1)
EST = {"euros_an": {"bas": 40, "haut": 90}, "kwh_an": {"bas": 400, "haut": 900}, "periode": {"jours": 30}}


def _solaire(kwh_j, n=30):
    return {AJOUT + timedelta(days=i + 1): kwh_j for i in range(n)}


def test_solaire_absorbe_heure():
    assert S.solaire_absorbe_heure(2.0, 1.0, 0.0) == 2.0        # tout venait du surplus
    assert S.solaire_absorbe_heure(2.0, 0.0, 1.5) == 0.5        # 1,5 kWh acheté pendant l'heure
    assert S.solaire_absorbe_heure(2.0, 0.0, 3.0) == 0.0
    assert S.solaire_absorbe_heure(0.0, 1.0, 0.0) == 0.0


def test_suivi_en_cours_avant_trente_jours():
    r = S.comparer("chauffe_eau", AJOUT, EST, _solaire(1.0, 10), 0.2, 0.04, AJOUT + timedelta(days=10))
    assert r["statut"] == S.SUIVI_EN_COURS and r["jours_ecoules"] == 10 and r["mesure"] is None
    assert r["estimation"]["euros_an"] == {"bas": 40, "haut": 90}


def test_suivi_termine_dans_la_fourchette():
    # 1 kWh/j × 365 × (0,20 − 0,04) = 58,4 €/an : dans 40–90, écart au milieu (65) ≈ −10 %
    r = S.comparer("chauffe_eau", AJOUT, EST, _solaire(1.0), 0.2, 0.04, AJOUT + timedelta(days=31))
    assert r["statut"] == S.SUIVI_TERMINE
    assert r["mesure"] == {"kwh": 30.0, "kwh_an": 365, "euros_an": 58}
    assert r["position"] == S.DANS and r["ecart_pct"] == -10
    assert r["codes"]["hypotheses"][0]["cle"] == "s_hyp_suivi_mesure"


def test_suivi_en_dessous_au_dessus_et_sans_estimation():
    bas = S.comparer("chauffe_eau", AJOUT, EST, _solaire(0.2), 0.2, 0.04, AJOUT + timedelta(days=40))
    haut = S.comparer("chauffe_eau", AJOUT, EST, _solaire(3.0), 0.2, 0.04, AJOUT + timedelta(days=40))
    sans = S.comparer("chauffe_eau", AJOUT, None, _solaire(1.0), 0.2, 0.04, AJOUT + timedelta(days=40), provenance="simule")
    assert bas["position"] == S.EN_DESSOUS and haut["position"] == S.AU_DESSUS
    assert sans["position"] == S.SANS_ESTIMATION and sans["ecart_pct"] is None and sans["provenance"] == "simule"


def test_suivi_donnees_insuffisantes_ou_hors_fenetre():
    trous = S.comparer("chauffe_eau", AJOUT, EST, _solaire(1.0, 15), 0.2, 0.04, AJOUT + timedelta(days=31))
    assert trous["statut"] == S.SUIVI_INSUFFISANT
    avant = {AJOUT - timedelta(days=i): 5.0 for i in range(30)}     # jours avant l'ajout : ignorés
    r = S.comparer("chauffe_eau", AJOUT, EST, {**avant, **_solaire(1.0)}, 0.2, 0.04, AJOUT + timedelta(days=31))
    assert r["mesure"]["kwh"] == 30.0
    sans_prix = S.comparer("chauffe_eau", AJOUT, EST, _solaire(1.0), None, 0.04, AJOUT + timedelta(days=31))
    assert sans_prix["statut"] == S.SUIVI_INSUFFISANT
