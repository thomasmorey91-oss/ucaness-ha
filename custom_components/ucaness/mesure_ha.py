"""Mesure au point de raccordement, côté Home Assistant (lot 1).

Lit les entités du compteur choisies dans les options (une totale, ou une par phase), en repli
la puissance réseau de l'UHome, et publie la mesure consolidée (mesure.py) aux entités de
l'intégration. Contrôle passif du sens et de l'échelle par comparaison avec l'UHome ; une
anomalie durable est signalée dans Paramètres > Système > Réparations.

Lecture seule : rien n'est commandé, aucun réglage de l'onduleur n'est modifié.
"""
from __future__ import annotations

from collections import deque
from datetime import timedelta
import time
from typing import Any, Callable

from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval

from . import criteres, mesure
from .const import DOMAIN
from .coordinator import UcanessConfigEntry

CONF_MESURE = "mesure_reseau"      # options : {"entites": [...], "sens": 1 | -1}
INTERVALLE = timedelta(seconds=10)  # recalcul de la fraîcheur même sans nouvelle valeur
DUREE_AVANT_SIGNALEMENT_S = 300     # une mesure locale périmée n'est signalée qu'au-delà de 5 min
ECHANTILLONS = 60                   # paires (compteur, UHome) gardées pour le contrôle passif
ANOMALIES_SIGNALEES = (mesure.PERIMEE, mesure.INVERSEE, mesure.ECHELLE, mesure.UNITE)


def config(entry: UcanessConfigEntry) -> dict[str, Any]:
    cfg = entry.options.get(CONF_MESURE) or {}
    entites = [e for e in (cfg.get("entites") or []) if isinstance(e, str)][:3]
    return {"entites": entites, "sens": -1 if cfg.get("sens") == -1 else 1}


def candidats(hass: HomeAssistant) -> list[str]:
    """Entités de puissance qui ressemblent à un compteur réseau (proposition pour les options)."""
    registre = er.async_get(hass)
    entites = []
    for etat in hass.states.async_all("sensor"):
        inscrite = registre.async_get(etat.entity_id)
        entites.append(mesure.Entite(
            etat.entity_id, inscrite.platform if inscrite else None, etat.attributes.get("device_class"),
            etat.attributes.get("unit_of_measurement"), str(etat.attributes.get("friendly_name") or ""),
        ))
    return mesure.proposer_compteurs(entites)


class SuiviMesure:
    """Mesure consolidée du site, recalculée à chaque nouvelle valeur et toutes les 10 s."""

    def __init__(self, hass: HomeAssistant, entry: UcanessConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.cfg = config(entry)
        self.seuils = criteres.depuis_options(entry.options)
        self.lisseur = mesure.Lisseur(30.0)
        self.mesure = mesure.consolider([], None, time.time())
        self.surplus_lisse: float | None = None
        self._paires: deque[tuple[float, float]] = deque(maxlen=ECHANTILLONS)
        self._controle: str | None = None           # INVERSEE ou ECHELLE, tant qu'il est constaté
        self._perimee_depuis: float | None = None
        self._ecouteurs: list[Callable[[], None]] = []

    # ------------------------------------------------------------------ cycle de vie
    @callback
    def demarrer(self) -> Callable[[], None]:
        arrets = [async_track_time_interval(self.hass, self._sur_minuterie, INTERVALLE)]
        if self.cfg["entites"]:
            arrets.append(async_track_state_change_event(self.hass, self.cfg["entites"], self._sur_changement))
        arrets.append(self.entry.runtime_data.async_add_listener(self._sur_uhome))
        self.recalculer()

        @callback
        def arreter() -> None:
            for arret in arrets:
                arret()
            for anomalie in ANOMALIES_SIGNALEES:
                ir.async_delete_issue(self.hass, DOMAIN, self._issue_id(anomalie))
        return arreter

    @callback
    def ecouter(self, rappel: Callable[[], None]) -> Callable[[], None]:
        self._ecouteurs.append(rappel)
        return lambda: self._ecouteurs.remove(rappel)

    # ------------------------------------------------------------------ lecture
    def _lectures_locales(self) -> list[mesure.Lecture]:
        lectures = []
        for entite in self.cfg["entites"]:
            etat = self.hass.states.get(entite)
            if etat is None:
                lectures.append(mesure.Lecture(entite, None, None, 0.0))
                continue
            lectures.append(mesure.Lecture(entite, etat.state, etat.attributes.get("unit_of_measurement"),
                                           etat.last_reported.timestamp()))
        return lectures

    def _lecture_uhome(self) -> mesure.Lecture | None:
        donnees = self.entry.runtime_data.data or {}
        valeur = (donnees.get("values") or {}).get("grid_power")
        if valeur is None:
            return None
        statut = (((donnees.get("raw") or {}).get("detail") or {}).get("status")) or {}
        heure = statut.get("timestamp") or (donnees.get("raw") or {}).get("now") or 0
        try:
            heure = float(heure)
        except (TypeError, ValueError):
            heure = 0.0
        return mesure.Lecture("uhome", valeur, "W", heure, mesure.CLOUD)

    # ------------------------------------------------------------------ calcul
    @callback
    def recalculer(self) -> None:
        maintenant = time.time()
        connues = [self._controle] if self._controle else []
        self.mesure = mesure.consolider(
            self._lectures_locales(), self._lecture_uhome(), maintenant, self.cfg["sens"],
            self.seuils["fraicheur_locale_s"], self.seuils["fraicheur_cloud_decision_s"], connues,
        )
        self.surplus_lisse = self.lisseur.ajouter(maintenant, self.mesure.surplus_w if self.mesure.fraiche else None)
        self._signaler(maintenant)
        for rappel in list(self._ecouteurs):
            rappel()

    @callback
    def _sur_changement(self, _event: Event) -> None:
        self.recalculer()

    @callback
    def _sur_minuterie(self, _now: Any) -> None:
        self.recalculer()

    @callback
    def _sur_uhome(self) -> None:
        """Nouvelle lecture de l'UHome : une paire de plus pour le contrôle passif du compteur."""
        uhome = self._lecture_uhome()
        if self.mesure.nature == mesure.LOCALE and self.mesure.reseau_w is not None and uhome is not None:
            w = mesure.en_watts(uhome.valeur, uhome.unite)
            if w is not None:
                self._paires.append((self.mesure.reseau_w, w))
                locales, distantes = zip(*self._paires)
                self._controle = mesure.comparer_sens(locales, distantes)
        self.recalculer()

    # ------------------------------------------------------------------ réparations
    def _issue_id(self, anomalie: str) -> str:
        return f"mesure_{anomalie}_{self.entry.entry_id}"

    @callback
    def _signaler(self, maintenant: float) -> None:
        if not self.cfg["entites"]:
            return                                    # pas de compteur choisi : rien à signaler
        anomalies = set(self.mesure.anomalies)
        if mesure.PERIMEE in anomalies and self.mesure.nature != mesure.LOCALE:
            self._perimee_depuis = self._perimee_depuis or maintenant
            if maintenant - self._perimee_depuis < DUREE_AVANT_SIGNALEMENT_S:
                anomalies.discard(mesure.PERIMEE)
        else:
            self._perimee_depuis = None
            anomalies.discard(mesure.PERIMEE)
        for anomalie in ANOMALIES_SIGNALEES:
            if anomalie in anomalies:
                ir.async_create_issue(
                    self.hass, DOMAIN, self._issue_id(anomalie), is_fixable=False, is_persistent=False,
                    severity=ir.IssueSeverity.WARNING, translation_key=f"mesure_{anomalie}",
                    translation_placeholders={"entites": ", ".join(self.cfg["entites"])},
                )
            else:
                ir.async_delete_issue(self.hass, DOMAIN, self._issue_id(anomalie))

    # ------------------------------------------------------------------ attributs publiés
    def attributs(self) -> dict[str, Any]:
        m = self.mesure
        return {
            "source": m.nature,
            "sources": list(m.sources),
            "age_s": None if m.age_s is None else round(m.age_s, 1),
            "fraiche": m.fraiche,
            "pilotable": m.pilotable,
            "phases_w": {k: round(v) for k, v in m.phases.items()},
            "anomalies": list(m.anomalies),
            "sens": self.cfg["sens"],
        }
