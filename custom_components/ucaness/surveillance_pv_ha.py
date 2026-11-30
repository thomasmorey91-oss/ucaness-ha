"""Surveillance de la production solaire, côté Home Assistant (surveillance_pv.py). Lecture seule.

- Champ arrêté : à chaque lecture de l'onduleur (puissance de MPPT 1 et 2).
- Écart entre les champs : chaque soir à 21 h 05 (et 2 min 30 après le démarrage), sur les
  statistiques horaires des deux puissances (moyenne en W, de 10 h à 15 h, 45 derniers jours).
- Rendement par ciel clair : même heure, production du jour face à la prévision du jour (lue de 6 h
  à 10 h), les jours où la couverture nuageuse reste sous 20 % de 10 h à 15 h. La couverture vient de
  l'entité météo qui la donne (met.no de préférence) et la prévision de Solcast : l'intégration les
  recopie dans deux capteurs pour en garder les statistiques.

Publié par binary_sensor.ucan_defaut_solaire. Rien n'est commandé.
"""
from __future__ import annotations

from datetime import date, timedelta
import logging
import time
from typing import Any, Callable

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_call_later, async_track_time_change
from homeassistant.util import dt as dt_util

from . import surveillance_pv as spv
from .coordinator import UcanessConfigEntry

_LOGGER = logging.getLogger(__name__)

E_MPPT = ("sensor.uhome_puissance_mppt_1", "sensor.uhome_puissance_mppt_2")
# Copies enregistrées par l'intégration (sensor.py) : statistiques horaires pour le ciel clair.
E_NUAGES = "sensor.ucan_couverture_nuageuse"
E_PREVISION_JOUR = "sensor.ucan_prevision_solaire_du_jour"
SOURCE_PREVISION_JOUR = "sensor.solcast_pv_forecast_prevision_aujourdhui"
HEURES_PREVISION = range(6, 10)      # prévision du jour lue le matin, avant la production


def meteo_nuages(hass: HomeAssistant) -> str | None:
    """Entité météo qui donne la couverture nuageuse (met.no de préférence), ou None."""
    candidats = [e.entity_id for e in hass.states.async_all("weather")
                 if isinstance(e.attributes.get("cloud_coverage"), (int, float))]
    return next((c for c in candidats if "met_no" in c), candidats[0] if candidats else None)
HEURE_ANALYSE = (21, 5)
JOURS_ANALYSE = 45
HEURES_MIDI = range(10, 15)          # heures de début 10 h à 14 h : énergie de 10 h à 15 h


class SurveillancePV:
    def __init__(self, hass: HomeAssistant, entry: UcanessConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.champ_arrete = spv.ChampArrete()
        self.deux_champs: bool | None = None          # inconnu avant la première analyse
        self.ecart: dict[str, Any] = {"statut": spv.INCONNU, "defaut": None}
        self.ciel_clair: dict[str, Any] = {"statut": spv.INCONNU, "defaut": None}
        self.derniere_analyse: str | None = None
        self._ecouteurs: list[Callable[[], None]] = []

    @callback
    def demarrer(self) -> Callable[[], None]:
        arrets = [
            self.entry.runtime_data.async_add_listener(self._sur_lecture),
            async_track_time_change(self.hass, self._sur_heure, hour=HEURE_ANALYSE[0], minute=HEURE_ANALYSE[1], second=0),
            async_call_later(self.hass, 150, self._sur_heure),
        ]

        @callback
        def arreter() -> None:
            for arret in arrets:
                arret()
        return arreter

    @callback
    def ecouter(self, rappel: Callable[[], None]) -> Callable[[], None]:
        self._ecouteurs.append(rappel)
        return lambda: self._ecouteurs.remove(rappel)

    @callback
    def _notifier(self) -> None:
        for rappel in list(self._ecouteurs):
            rappel()

    # ------------------------------------------------------------------ champ arrêté
    @callback
    def _sur_lecture(self) -> None:
        valeurs = ((self.entry.runtime_data.data or {}).get("values") or {})
        avant = self.champ_arrete.defaut
        self.champ_arrete.observer(
            valeurs.get("pv1_power"), valeurs.get("pv2_power"), time.time(), bool(self.deux_champs),
            heure=lambda ts: dt_util.as_local(dt_util.utc_from_timestamp(ts)).strftime("%H:%M"))
        if self.champ_arrete.defaut is not avant:
            self._notifier()

    # ------------------------------------------------------------------ écart entre les champs
    @callback
    def _sur_heure(self, _now: Any = None) -> None:
        self.entry.async_create_background_task(self.hass, self.analyser(), "ucaness_surveillance_pv")

    async def _horaires(self, jours: int, entites: tuple[str, ...] = E_MPPT) -> dict[str, list[tuple[Any, float]]]:
        """Moyennes horaires des entités (W pour les MPPT) : {entité: [(début local, valeur)]}."""
        try:
            from homeassistant.components.recorder import get_instance
            from homeassistant.components.recorder.statistics import statistics_during_period
        except ImportError:
            return {}
        fin = dt_util.start_of_local_day()
        debut = fin - timedelta(days=jours)
        try:
            lignes = await get_instance(self.hass).async_add_executor_job(
                statistics_during_period, self.hass, debut, fin, set(entites), "hour", None, {"mean"})
        except (KeyError, RuntimeError, AttributeError) as err:     # enregistreur absent ou pas prêt
            _LOGGER.debug("Statistiques des MPPT indisponibles : %s", err)
            return {}
        out: dict[str, list[tuple[Any, float]]] = {}
        for entite in entites:
            for ligne in lignes.get(entite, []):
                valeur, debut_h = ligne.get("mean"), ligne.get("start")
                if not isinstance(valeur, (int, float)):
                    continue
                if isinstance(debut_h, (int, float)):
                    debut_h = dt_util.utc_from_timestamp(debut_h)
                out.setdefault(entite, []).append((dt_util.as_local(debut_h), max(0.0, valeur)))
        return out

    @staticmethod
    def energies(horaires: dict[str, list[tuple[Any, float]]]) -> tuple[dict[date, tuple[float, float]],
                                                                      dict[date, tuple[float, float]]]:
        """(énergie du jour, énergie de 10 h à 15 h) par champ, en kWh. Midi : jours complets seulement."""
        jour: dict[date, list[float]] = {}
        midi: dict[date, list[float]] = {}
        heures: dict[date, list[set[int]]] = {}
        for i, entite in enumerate(E_MPPT):
            for instant, w in horaires.get(entite, []):
                d = instant.date()
                jour.setdefault(d, [0.0, 0.0])[i] += w / 1000
                heures.setdefault(d, [set(), set()])[i].add(instant.hour)
                if instant.hour in HEURES_MIDI:
                    midi.setdefault(d, [0.0, 0.0])[i] += w / 1000
        complets = {d for d, h in heures.items() if all(set(HEURES_MIDI) <= s for s in h)}
        return ({d: (v[0], v[1]) for d, v in jour.items()},
                {d: (v[0], v[1]) for d, v in midi.items() if d in complets})

    @staticmethod
    def jours_ciel_clair(par_jour: dict[date, tuple[float, float]], ciel: dict[str, list[tuple[Any, float]]]
                         ) -> dict[date, tuple[float, float, float]]:
        """{date: (production kWh, prévision du jour kWh, nuages % de 10 h à 15 h)} pour les jours complets."""
        nuages: dict[date, list[float]] = {}
        prevision: dict[date, list[float]] = {}
        for instant, v in ciel.get(E_NUAGES, []):
            if instant.hour in HEURES_MIDI:
                nuages.setdefault(instant.date(), []).append(v)
        for instant, v in ciel.get(E_PREVISION_JOUR, []):
            if instant.hour in HEURES_PREVISION:
                prevision.setdefault(instant.date(), []).append(v)
        return {d: (sum(par_jour[d]), sum(prevision[d]) / len(prevision[d]), sum(nuages[d]) / len(nuages[d]))
                for d in par_jour
                if d in prevision and len(nuages.get(d, [])) == len(HEURES_MIDI)}

    async def analyser(self) -> None:
        horaires = await self._horaires(JOURS_ANALYSE)
        par_jour, midi = self.energies(horaires)
        self.deux_champs = spv.deux_champs_utilises(par_jour)
        self.ecart = spv.ecart_champs(midi) if self.deux_champs else {"statut": spv.INCONNU, "defaut": None}
        ciel = await self._horaires(JOURS_ANALYSE, (E_NUAGES, E_PREVISION_JOUR))
        jours_ciel = self.jours_ciel_clair(par_jour, ciel)
        recents = sorted(par_jour)[-30:]
        moyenne = sum(sum(par_jour[j]) for j in recents) / len(recents) if recents else None
        self.ciel_clair = spv.rendement_ciel_clair(jours_ciel, moyenne)
        self.derniere_analyse = dt_util.now().isoformat(timespec="minutes")
        self._notifier()

    # ------------------------------------------------------------------ publication
    @property
    def defauts(self) -> list[spv.Defaut]:
        return [d for d in (self.champ_arrete.defaut, self.ecart.get("defaut"), self.ciel_clair.get("defaut"))
                if d is not None]

    def attributs(self) -> dict[str, Any]:
        return {
            "defauts": [d.vers_dict() for d in self.defauts],
            "deux_champs": self.deux_champs,
            "ecart_champs": {k: v for k, v in self.ecart.items() if k != "defaut"},
            "ciel_clair": {k: v for k, v in self.ciel_clair.items() if k != "defaut"},
            "meteo": meteo_nuages(self.hass),
            "derniere_analyse": self.derniere_analyse,
            "provenance": "mesure",
        }
