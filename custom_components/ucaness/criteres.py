"""Critères chiffrés réglables (lot 0), valeurs par défaut du plan d'intégration.

Python pur. Les valeurs ne sont pas codées en dur dans les modules qui les utilisent : elles
viennent d'ici, et une option de l'intégration peut les remplacer (bornes vérifiées). Une option
absente, invalide ou hors bornes reprend la valeur par défaut : une nouvelle version ajoute ses
critères sans rien demander à l'utilisateur.

Valeurs « à confirmer sur le site pilote » (plan d'intégration, § Critères de recette chiffrés).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping


@dataclass(frozen=True)
class Critere:
    cle: str
    defaut: float
    minimum: float
    maximum: float
    unite: str
    libelle: str


CRITERES: tuple[Critere, ...] = (
    Critere("fraicheur_locale_s", 30, 5, 300, "s", "Mesure locale périmée au-delà de"),
    Critere("fraicheur_cloud_decision_s", 300, 60, 1800, "s", "Télémétrie UHome trop ancienne pour décider"),
    Critere("fraicheur_cloud_alerte_s", 900, 300, 7200, "s", "Télémétrie UHome : alerte au-delà de"),
    Critere("fraicheur_cloud_mesure_s", 60, 20, 300, "s", "Pince UHome (API) : trop ancienne pour une charge lente"),
    Critere("intervalle_mesure_uhome_s", 15, 10, 120, "s", "Pince UHome (API) : intervalle de lecture"),
    Critere("soutirage_ac_max_w", 50, 0, 500, "W", "Couplage AC : soutirage moyen maximal sur 10 min"),
    Critere("soutirage_ac_part_max_pct", 2, 0, 20, "%", "Couplage AC : part d'énergie chargée prise au réseau"),
    Critere("bascules_par_heure_max", 6, 1, 30, "", "Bascules par heure et par charge"),
    Critere("marche_arret_min_s", 300, 60, 3600, "s", "Durée minimale de marche et d'arrêt"),
    Critere("marche_arret_min_pac_s", 600, 60, 3600, "s", "Durée minimale de marche et d'arrêt d'une PAC"),
    Critere("variation_surplus_w", 300, 50, 2000, "W", "Variation significative du surplus"),
    Critere("variation_surplus_duree_s", 60, 10, 600, "s", "Durée d'une variation significative"),
    Critere("verif_relais_s", 10, 2, 120, "s", "Vérification de l'effet : relais"),
    Critere("verif_borne_s", 60, 10, 600, "s", "Vérification de l'effet : borne"),
    Critere("verif_uhome_s", 120, 30, 900, "s", "Vérification de l'effet : UHome"),
    Critere("effet_confirme_pct", 80, 50, 100, "%", "Effet confirmé à partir de"),
    Critere("effet_partiel_pct", 20, 5, 80, "%", "Effet partiel à partir de"),
    Critere("depassement_plafond_pct", 5, 0, 20, "%", "Dépassement toléré du plafond de soutirage"),
    Critere("depassement_plafond_s", 30, 5, 300, "s", "Durée maximale du dépassement"),
    Critere("alerte_objectif_s", 7200, 900, 21600, "s", "Alerte avant un objectif irréalisable"),
    Critere("qr_gestes_max", 3, 1, 10, "", "Mise en service : gestes dans Ucan au plus"),
    Critere("qr_premiere_mesure_s", 300, 60, 1800, "s", "Mise en service : première mesure en moins de"),
    Critere("qr_hors_ligne_s", 300, 60, 3600, "s", "Mise en service : action « hors ligne » après"),
    Critere("ecart_parc_pct", 1, 0, 10, "%", "Écart toléré entre total du parc et bilans par site"),
)
PAR_CLE = {c.cle: c for c in CRITERES}


def defauts() -> dict[str, float]:
    return {c.cle: c.defaut for c in CRITERES}


def depuis_options(options: Mapping[str, Any] | None) -> dict[str, float]:
    """Critères effectifs : option valide et dans les bornes, sinon valeur par défaut.

    Les options sont lues sous la clé « criteres » (dictionnaire cle -> valeur).
    """
    saisis = (options or {}).get("criteres") or {}
    effectifs = defauts()
    for cle, valeur in saisis.items():
        critere = PAR_CLE.get(cle)
        if critere is None:
            continue                              # critère retiré d'une version : ignoré
        try:
            nombre = float(valeur)
        except (TypeError, ValueError):
            continue
        if critere.minimum <= nombre <= critere.maximum:
            effectifs[cle] = nombre
    if effectifs["effet_partiel_pct"] >= effectifs["effet_confirme_pct"]:
        effectifs["effet_partiel_pct"] = PAR_CLE["effet_partiel_pct"].defaut
        effectifs["effet_confirme_pct"] = PAR_CLE["effet_confirme_pct"].defaut
    return effectifs
