"""Mesure au point de raccordement, côté Home Assistant (lot 1).

Lit les entités du compteur choisies dans les options (une totale, ou une par phase). Sans
compteur local (ou s'il se tait), lit toutes les 15 s la puissance réseau MESURÉE par la pince de
l'UHome (/api/v1/device/status), suffisante pour les charges lentes ; en dernier repli,
l'estimation du portail. Publie la mesure consolidée (mesure.py) aux entités de
l'intégration. Contrôle passif du sens et de l'échelle par comparaison avec l'UHome ; une
anomalie durable est signalée dans Paramètres > Système > Réparations.

Lecture seule : rien n'est commandé, aucun réglage de l'onduleur n'est modifié.
"""
from __future__ import annotations

from collections import deque
from datetime import timedelta
import time
from typing import Any, Callable

import logging

from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval

from . import criteres, mesure
from .api import UcanessAuthError, UcanessError
from .const import CONF_DEVICE_CODE, DOMAIN

_LOGGER = logging.getLogger(__name__)
from .coordinator import UcanessConfigEntry

CONF_MESURE = "mesure_reseau"      # options : {"entites": [...], "sens": 1 | -1}
INTERVALLE = timedelta(seconds=10)  # recalcul de la fraîcheur même sans nouvelle valeur
DUREE_AVANT_SIGNALEMENT_S = 300     # une mesure locale périmée n'est signalée qu'au-delà de 5 min
ECHANTILLONS = 60                   # paires (compteur, UHome) gardées pour le contrôle passif
PINCE_PAUSE_MAX_S = 900             # lectures en échec : attente doublée à chaque fois, 15 min au plus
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
        # Pince de l'UHome par l'API tierce : dernière lecture, contrôle de sens contre l'estimation.
        self._pince: mesure.Lecture | None = None
        self._pince_en_cours = False
        self._pince_paires: deque[tuple[float, float]] = deque(maxlen=ECHANTILLONS)
        self._pince_controle: str | None = None
        self.pince_erreur: str | None = None
        self._pince_echecs = 0                      # échecs de suite, pour espacer les essais
        self._pince_reprise = 0.0                   # time.monotonic() avant lequel on ne relit pas
        self._arret_pince: Callable[[], None] | None = None

    # ------------------------------------------------------------------ cycle de vie
    @callback
    def demarrer(self) -> Callable[[], None]:
        arrets = [async_track_time_interval(self.hass, self._sur_minuterie, INTERVALLE)]
        if self.cfg["entites"]:
            arrets.append(async_track_state_change_event(self.hass, self.cfg["entites"], self._sur_changement))
        arrets.append(self.entry.runtime_data.async_add_listener(self._sur_uhome))
        if self.entry.runtime_data.client.has_app_key:
            self._arret_pince = async_track_time_interval(
                self.hass, self._sur_minuterie_pince, timedelta(seconds=self.seuils["intervalle_mesure_uhome_s"]))
            self._sur_minuterie_pince(None)
        self.recalculer()

        @callback
        def arreter() -> None:
            for arret in arrets:
                arret()
            self._arreter_pince()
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

    # ------------------------------------------------------------------ pince de l'UHome (API tierce)
    @callback
    def _arreter_pince(self) -> None:
        if self._arret_pince is not None:
            self._arret_pince()
            self._arret_pince = None

    @callback
    def _sur_minuterie_pince(self, _now: Any) -> None:
        if self._pince_en_cours:
            return                                   # lecture précédente pas terminée : on n'empile pas
        if time.monotonic() < self._pince_reprise:
            return                                   # échecs récents : on espace les essais
        self._pince_en_cours = True
        self.entry.async_create_background_task(self.hass, self._lire_pince(), "ucaness_mesure_pince")

    async def _lire_pince(self) -> None:
        client = self.entry.runtime_data.client
        try:
            device_id, _ = await client.resolve_device_v1(self.entry.data[CONF_DEVICE_CODE])
            statut = await client.get_status_v1(device_id)
        except UcanessAuthError as err:
            # Mot de passe refusé : ne jamais le renvoyer en boucle. La lecture reprend au
            # rechargement de l'intégration, après la nouvelle saisie.
            self.pince_erreur = str(err)
            self._arreter_pince()
            self.entry.async_start_reauth(self.hass)
            return
        except UcanessError as err:
            if self.pince_erreur != str(err):
                _LOGGER.debug("Pince UHome illisible par l'API tierce : %s", err)
            self.pince_erreur = str(err)
            self._pince_echecs += 1
            pause = min(self.seuils["intervalle_mesure_uhome_s"] * 2 ** min(self._pince_echecs, 10), PINCE_PAUSE_MAX_S)
            self._pince_reprise = time.monotonic() + pause - 1      # 1 s de marge sur la minuterie
            return
        finally:
            self._pince_en_cours = False
        self.pince_erreur = None
        self._pince_echecs, self._pince_reprise = 0, 0.0
        if statut.get("is_online") is False:
            return
        valeur = statut.get("grid_power")
        if valeur is None:
            # Le cloud omet les valeurs nulles (constat du 29/11/2026 : grid_power et grid_current
            # absents quand la batterie absorbe tout le surplus). Absente dans une réponse qui porte
            # bien les autres puissances, elle vaut 0.
            if statut.get("load_power") is None and statut.get("solar_power") is None:
                return
            valeur = 0
        try:
            heure = float(statut.get("timestamp") or 0)
        except (TypeError, ValueError):
            return
        self._pince = mesure.Lecture("uhome_pince", valeur, "W", heure, mesure.CLOUD_MESURE)
        estimee = self._lecture_uhome()
        if estimee is not None:
            a, b = mesure.en_watts(self._pince.valeur, "W"), mesure.en_watts(estimee.valeur, "W")
            if a is not None and b is not None and abs(heure - estimee.mise_a_jour) <= 120:
                self._pince_paires.append((a, b))
                self._pince_controle = mesure.comparer_sens(*zip(*self._pince_paires))
        self.recalculer()

    # ------------------------------------------------------------------ calcul
    @callback
    def recalculer(self) -> None:
        maintenant = time.time()
        connues = [self._controle] if self._controle else []
        self.mesure = mesure.consolider(
            self._lectures_locales(), self._lecture_uhome(), maintenant, self.cfg["sens"],
            self.seuils["fraicheur_locale_s"], self.seuils["fraicheur_cloud_decision_s"], connues,
            cloud_mesure=self._pince, fraicheur_cloud_mesure_s=self.seuils["fraicheur_cloud_mesure_s"],
            anomalies_uhome=[self._pince_controle] if self._pince_controle else [],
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
            "pilotable_charges_lentes": m.pilotable_lent,
            "pince_uhome": {
                "derniere_lecture_age_s": None if self._pince is None else round(time.time() - self._pince.mise_a_jour),
                "controle_sens": self._pince_controle or "ok" if len(self._pince_paires) >= 10 else "en_cours",
                "releves": len(self._pince_paires),
                "erreur": self.pince_erreur,
            },
            "phases_w": {k: round(v) for k, v in m.phases.items()},
            "anomalies": list(m.anomalies),
            "sens": self.cfg["sens"],
        }
