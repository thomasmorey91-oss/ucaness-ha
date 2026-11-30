"""Tests de l'électricité partagée (boucles.py, Python pur). Données INVENTÉES.

Usage : pytest -p no:homeassistant -p no:socket tests/test_boucles.py
"""
import copy
import importlib.util
import pathlib
import sys
import types
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parents[1]
_pkg = types.ModuleType("ucbc")
_pkg.__path__ = [str(ROOT / "custom_components" / "ucaness")]
sys.modules["ucbc"] = _pkg
spec = importlib.util.spec_from_file_location("ucbc.boucles", ROOT / "custom_components" / "ucaness" / "boucles.py")
B = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = B
spec.loader.exec_module(B)

JOUR = date(2026, 12, 9)
CENTRE = (43.55, 3.78)
BASE = {
    "id": "op-1", "nom": "Toit de l'école", "commune": {"nom": "Commune A", "code_insee": "00001"},
    "position": {"lat": 43.56, "lon": 3.78}, "perimetre_km": 2, "etat": "en_service",
    "recrute_particuliers": "oui", "recrutement_verifie_le": "2026-11-20",
    "tarif": {"prix_kwh_ttc": 0.16, "abonnement_eur_an": 24}, "adhesion_url": "https://exemple.fr/rejoindre",
    "pmo": {"nom": "Association A", "siren": "000000000", "dirigeant": "Personne Physique"},
    "mis_a_jour": "2026-11-20T10:00:00+01:00",
}


def op(**champs):
    o = copy.deepcopy(BASE)
    o.update(champs)
    return o


def test_lecture_valide_et_personne_morale_seulement():
    [o], ecartees = B.lire_reponse("P1", {"operations": [op()]})
    assert ecartees == 0 and o.nom == "Toit de l'école" and o.position == (43.56, 3.78)
    assert o.pmo == {"nom": "Association A", "siren": "000000000"}         # le dirigeant n'est pas gardé


def test_operations_invalides_ecartees():
    sans_adhesion = op(adhesion_url="http://pas-securise.fr")
    sans_pmo = op(pmo={})
    etat_inconnu = op(etat="peut-etre")
    manquant = {k: v for k, v in BASE.items() if k != "mis_a_jour"}
    ops, ecartees = B.lire_reponse("P1", {"operations": [sans_adhesion, sans_pmo, etat_inconnu, manquant, op()]})
    assert len(ops) == 1 and ecartees == 4
    try:
        B.lire_reponse("P1", {"pas": "le format"})
        assert False
    except ValueError:
        pass


def test_recrutement_oui_a_confirmer_non():
    lire = lambda **c: B.lire_reponse("P1", {"operations": [op(**c)]})[0][0]   # noqa: E731
    assert B.recrutement(lire(), JOUR) == B.RECRUTE_OUI
    assert B.recrutement(lire(recrutement_verifie_le="2026-06-01"), JOUR) == B.RECRUTE_A_CONFIRMER   # > 90 jours
    assert B.recrutement(lire(recrutement_verifie_le=None), JOUR) == B.RECRUTE_A_CONFIRMER
    assert B.recrutement(lire(recrute_particuliers="inconnu"), JOUR) == B.RECRUTE_A_CONFIRMER
    assert B.recrutement(lire(recrute_particuliers="non"), JOUR) == B.RECRUTE_NON


def test_fusion_par_identifiant_du_gestionnaire():
    a = B.lire_reponse("P1", {"operations": [op(id_gestionnaire="ACC-77", tarif=None)]})[0]
    b = B.lire_reponse("P2", {"operations": [op(id="autre", id_gestionnaire="ACC-77", mis_a_jour="2026-11-25")]})[0]
    seul = B.lire_reponse("P2", {"operations": [op(id="op-9", nom="Autre boucle")]})[0]
    fusion = B.fusionner([a, b, seul])
    assert len(fusion) == 2
    commune = next(o for o in fusion if o.id_gestionnaire == "ACC-77")
    assert commune.sources == ["P1", "P2"] and commune.plateforme == "P2" and commune.tarif["prix_kwh_ttc"] == 0.16
    # Réimporter les mêmes données ne crée aucun doublon.
    assert len(B.fusionner([a, b, seul, a, b])) == 2


def test_recherche_distance_filtre_et_tarif():
    ops = B.lire_reponse("P1", {"operations": [
        op(),                                                                      # 1,1 km, recrute
        op(id="loin", nom="Loin", position={"lat": 43.80, "lon": 3.78}),           # 28 km
        op(id="vieux", nom="Ancien", recrutement_verifie_le="2026-01-01", tarif=None),
        op(id="fini", nom="Fini", etat="terminee"),
        op(id="sans-pos", nom="Sans position", position=None, commune={"nom": "B", "code_insee": "00002"}),
    ]})[0]
    fiches = B.rechercher(ops, "00001", CENTRE, 20, False, JOUR, prix_hp=0.25)
    assert [f["nom"] for f in fiches] == ["Ancien", "Toit de l'école"]          # même distance : ordre du nom
    ecole = next(f for f in fiches if f["nom"] == "Toit de l'école")
    assert ecole["position"] == [43.56, 3.78]
    assert ecole["distance_km"] == 1.1 and ecole["recrutement"] == "oui" and ecole["tarif"]["ecart_hp_pct"] == -36
    ancien = next(f for f in fiches if f["nom"] == "Ancien")
    assert ancien["recrutement"] == "a_confirmer" and ancien["tarif"] is None
    seulement = B.rechercher(ops, "00001", CENTRE, 20, True, JOUR)
    assert [f["nom"] for f in seulement] == ["Toit de l'école"]
    # Sans position, une opération n'est retenue que dans la commune cherchée.
    assert [f["nom"] for f in B.rechercher(ops, "00002", None, 20, False, JOUR)] == ["Sans position"]
