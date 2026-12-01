"""Couplage AC et passerelles PV, côté Home Assistant (lot 1 bis, couplage_ac.py). Lecture seule.

- Passerelle : une entité de puissance déjà présente dans Home Assistant (Enphase Envoy,
  Hoymiles, APsystems… ou toute autre), choisie dans les options ; test de connexion à chaque
  lecture (valeur, unité, date de dernière mesure). Aucune ressaisie : rien n'est recopié.
- Topologie : choisie dans les options ou déduite (« auto ») de la passerelle et de la
  production cumulée des MPPT ; un site AC est reconnu même avec les MPPT à zéro.
- Toutes les 15 s : production totale (une source par branche), consommation par bilan, surplus
  AC et recette de la charge sur surplus AC (couplage_ac.ControleCharge), sur la mesure du
  compteur au point de raccordement quand elle est fraîche (sinon la recette attend).

Rien n'est commandé, aucun réglage de l'onduleur n'est modifié.
"""
from __future__ import annotations

from datetime import timedelta
import time
from typing import Any, Callable

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.util import dt as dt_util

from . import couplage_ac as cac, criteres
from .coordinator import UcanessConfigEntry

CONF_COUPLAGE = "couplage_ac"      # options : {"passerelle": entity_id | None, "topologie": "auto" | …}
INTERVALLE = timedelta(seconds=15)
# Valeurs de l'onduleur lues dans le coordinateur (parser.MEASURES), pas dans les entités : leurs
# identifiants varient d'une installation à l'autre (ex. « sensor.uhome_6k_… »), et les puissances
# des MPPT sont inconnues la nuit alors que la puissance solaire y vaut 0.
V_SOLAIRE_UHOME = "solar_power"          # MPPT 1 + 2, 0 la nuit
V_SOLAIRE_CUMUL = "energy_solar_total"   # kWh depuis la mise en service
V_BATTERIE = "battery_power"             # charge > 0
V_SOC = "soc"


def config(options: dict[str, Any]) -> dict[str, Any]:
    cfg = options.get(CONF_COUPLAGE) or {}
    passerelle = cfg.get("passerelle")
    choix = cfg.get("topologie")
    return {"passerelle": passerelle if isinstance(passerelle, str) and passerelle else None,
            "topologie": choix if choix in cac.CHOIX else "auto"}


def candidats(hass: HomeAssistant) -> list[str]:
    """Entités de puissance qui ressemblent à la production d'une passerelle PV."""
    registre = er.async_get(hass)
    entites = []
    for etat in hass.states.async_all("sensor"):
        inscrite = registre.async_get(etat.entity_id)
        entites.append(cac.EntiteCandidate(
            etat.entity_id, inscrite.platform if inscrite else None,
            etat.attributes.get("device_class"), etat.attributes.get("unit_of_measurement")))
    return cac.proposer_passerelles(entites)


def _valeur(valeurs: dict[str, Any], cle: str) -> float | None:
    try:
        return float(valeurs[cle])
    except (KeyError, TypeError, ValueError):
        return None


class SuiviCouplage:
    def __init__(self, hass: HomeAssistant, entry: UcanessConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.cfg = config(dict(entry.options))
        seuils = criteres.depuis_options(entry.options)
        self.controle = cac.ControleCharge(soutirage_max_w=seuils["soutirage_ac_max_w"],
                                           part_max_pct=seuils["soutirage_ac_part_max_pct"])
        self.passerelle = cac.etat_passerelle(None, None, None, None, time.time(), None)
        self.topologie = cac.INCONNUE
        self.solaire_w: float | None = None
        self.maison_w: float | None = None
        self.surplus_ac_w: float | None = None
        self._ecouteurs: list[Callable[[], None]] = []

    @callback
    def demarrer(self) -> Callable[[], None]:
        self._lire()
        return async_track_time_interval(self.hass, self._tick, INTERVALLE)

    @callback
    def ecouter(self, rappel: Callable[[], None]) -> Callable[[], None]:
        self._ecouteurs.append(rappel)
        return lambda: self._ecouteurs.remove(rappel)

    @callback
    def _tick(self, _now: Any = None) -> None:
        self._lire()
        for rappel in list(self._ecouteurs):
            rappel()

    @callback
    def _lire(self) -> None:
        maintenant = time.time()
        entite = self.cfg["passerelle"]
        etat = self.hass.states.get(entite) if entite else None
        plateforme = None
        if entite:
            inscrite = er.async_get(self.hass).async_get(entite)
            plateforme = inscrite.platform if inscrite else None
        self.passerelle = cac.etat_passerelle(
            entite, etat.state if etat else None, etat.attributes.get("unit_of_measurement") if etat else None,
            etat.last_updated.timestamp() if etat else None, maintenant, plateforme)
        coordinator = self.entry.runtime_data
        valeurs = (coordinator.data or {}).get("values", {}) if coordinator.last_update_success else {}
        self.topologie = cac.topologie(self.cfg["topologie"], bool(entite), _valeur(valeurs, V_SOLAIRE_CUMUL))
        mppt_w = _valeur(valeurs, V_SOLAIRE_UHOME)
        passerelle_w = self.passerelle.puissance_w if self.passerelle.connectee else None
        self.solaire_w = cac.solaire_w(self.topologie, mppt_w, passerelle_w)
        # Réseau : compteur au point de raccordement, seulement frais (sinon pas de bilan).
        suivi = getattr(self.entry.runtime_data, "suivi_mesure", None)
        reseau = suivi.mesure.reseau_w if suivi is not None and suivi.mesure.fraiche else None
        batterie = _valeur(valeurs, V_BATTERIE)
        self.maison_w = cac.maison_w(reseau, self.solaire_w, batterie)
        self.surplus_ac_w = cac.surplus_ac_w(self.topologie, passerelle_w, self.maison_w)
        if self.topologie in (cac.AC, cac.MIXTE):
            self.controle.ajouter(cac.Echantillon(maintenant, self.surplus_ac_w, batterie, reseau,
                                                  _valeur(valeurs, V_SOC)),
                                  dt_util.now().date().isoformat())

    def attributs_solaire(self) -> dict[str, Any]:
        p = self.passerelle
        return {
            "topologie": self.topologie,
            "topologie_choisie": self.cfg["topologie"],
            "passerelle": p.entite,
            "passerelle_marque": p.marque,
            "passerelle_connectee": p.connectee,
            "passerelle_etat": p.message,
            "passerelle_puissance_w": None if p.puissance_w is None else round(p.puissance_w),
            "passerelle_derniere_mesure_s": None if p.age_s is None else round(p.age_s),
            "maison_bilan_w": None if self.maison_w is None else round(self.maison_w),
            "surplus_ac_w": None if self.surplus_ac_w is None else round(self.surplus_ac_w),
        }
