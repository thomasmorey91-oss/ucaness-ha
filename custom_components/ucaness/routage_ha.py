"""Routage du surplus, côté Home Assistant (lot 2) : SIMULATION SEULEMENT.

Les charges déclarées dans les options (chauffe-eau d'abord) sont soumises à la boucle de
décision (routage.py) toutes les 30 s et après une variation significative du surplus. Chaque
changement d'état décidé est écrit au journal des décisions (journal.py) en mode simulation et
publié dans `sensor.ucaness_routage`.

Cette version n'a AUCUN chemin d'envoi : aucun relais n'est commandé. L'activation réelle
viendra après 7 jours de simulation relus et l'accord explicite de Thomas.
"""
from __future__ import annotations

from datetime import timedelta
import time
from typing import Any, Callable

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import criteres, journal, routage
from .const import CONF_DEVICE_CODE, DOMAIN
from .coordinator import UcanessConfigEntry

CONF_ROUTAGE = "routage"            # options : {"charges": [ {...}, … ]}
INTERVALLE = timedelta(seconds=30)
JOURS_SIMULATION = 7
VERSION_STOCKAGE = 1


def charges(entry: UcanessConfigEntry) -> list[routage.Charge]:
    """Charges déclarées dans les options ; une entrée invalide est ignorée (jamais d'exception)."""
    seuils = criteres.depuis_options(entry.options)
    out = []
    for brut in (entry.options.get(CONF_ROUTAGE) or {}).get("charges") or []:
        try:
            plage = tuple(brut["plage"]) if brut.get("plage") else None
            pac = brut.get("type") == "pac"
            out.append(routage.Charge(
                id=str(brut["id"]), nom=str(brut.get("nom") or brut["id"]), priorite=int(brut.get("priorite", 1)),
                puissance_w=float(brut["puissance_w"]), mode=brut.get("mode", routage.SURPLUS)
                if brut.get("mode") in routage.MODES else routage.SURPLUS,
                part_solaire=max(0.0, min(1.0, float(brut.get("part_solaire", 1.0)))), plage=plage,
                programme=tuple(tuple(p) for p in brut.get("programme") or ()),
                marche_min_s=seuils["marche_arret_min_pac_s" if pac else "marche_arret_min_s"],
                arret_min_s=seuils["marche_arret_min_pac_s" if pac else "marche_arret_min_s"],
                bascules_max_h=int(seuils["bascules_par_heure_max"]),
            ))
        except (KeyError, TypeError, ValueError):
            continue
    return out


class RoutageSimule:
    """Boucle de décision du site en simulation : décide, journalise, publie. N'envoie rien."""

    def __init__(self, hass: HomeAssistant, entry: UcanessConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.charges = charges(entry)
        self.seuils = criteres.depuis_options(entry.options)
        self.etats: dict[str, routage.EtatCharge] = {}
        self.decisions: list[routage.Decision] = []
        self.journal = journal.Journal(taille_max=2000)
        self.simulation_depuis: dict[str, float] = {}
        self._store = Store(hass, VERSION_STOCKAGE, f"{DOMAIN}.routage.{entry.data[CONF_DEVICE_CODE]}")
        self._reference_w: float | None = None
        self._variation_depuis: float | None = None
        self._ecouteurs: list[Callable[[], None]] = []

    # ------------------------------------------------------------------ cycle de vie
    async def charger(self) -> None:
        donnees = await self._store.async_load() or {}
        self.journal = journal.Journal.depuis_dict(donnees.get("journal"), taille_max=2000)
        self.simulation_depuis = {k: float(v) for k, v in (donnees.get("simulation_depuis") or {}).items()}

    @callback
    def demarrer(self) -> Callable[[], None]:
        maintenant = time.time()
        for c in self.charges:
            self.simulation_depuis.setdefault(c.id, maintenant)
        arrets = [async_track_time_interval(self.hass, self._sur_minuterie, INTERVALLE)]
        suivi = self.entry.runtime_data.suivi_mesure
        arrets.append(suivi.ecouter(self._sur_mesure))
        self.decider("demarrage")

        @callback
        def arreter() -> None:
            for arret in arrets:
                arret()
        return arreter

    @callback
    def ecouter(self, rappel: Callable[[], None]) -> Callable[[], None]:
        self._ecouteurs.append(rappel)
        return lambda: self._ecouteurs.remove(rappel)

    # ------------------------------------------------------------------ décisions
    @callback
    def _sur_minuterie(self, _now: Any) -> None:
        self.decider("intervalle")

    @callback
    def _sur_mesure(self) -> None:
        """Variation de ±300 W maintenue 60 s : décision sans attendre l'intervalle."""
        m = self.entry.runtime_data.suivi_mesure.mesure
        if m.reseau_w is None or self._reference_w is None:
            return
        if abs(m.reseau_w - self._reference_w) >= self.seuils["variation_surplus_w"]:
            self._variation_depuis = self._variation_depuis or time.time()
            if time.time() - self._variation_depuis >= self.seuils["variation_surplus_duree_s"]:
                self.decider("variation")
        else:
            self._variation_depuis = None

    @callback
    def decider(self, declencheur: str) -> None:
        if not self.charges:
            return
        m = self.entry.runtime_data.suivi_mesure.mesure
        maintenant = time.time()
        self.decisions = routage.decider(
            self.charges, self.etats, m.reseau_w, m.pilotable, maintenant, dt_util.now(),
            hysteresis_w=self.seuils["variation_surplus_w"], appliquer=True,   # état SIMULÉ
            pilotable_lent=m.pilotable_lent,
        )
        self._reference_w, self._variation_depuis = m.reseau_w, None
        for d in self.decisions:
            if d.changement:
                self.journal.ecrire(journal.Decision(
                    maintenant, self.entry.data[CONF_DEVICE_CODE], d.charge, journal.SIMULATION, d.motif,
                    {"etat": "on" if d.allumer else "off"},
                    details={"contrainte": d.contrainte, "declencheur": declencheur,
                             "reseau_w": None if m.reseau_w is None else round(m.reseau_w)},
                ))
        if any(d.changement for d in self.decisions):
            self._store.async_delay_save(self._donnees, 60)
        for rappel in list(self._ecouteurs):
            rappel()

    def _donnees(self) -> dict[str, Any]:
        return {"journal": self.journal.vers_dict(), "simulation_depuis": self.simulation_depuis}

    # ------------------------------------------------------------------ publication
    def attributs(self) -> dict[str, Any]:
        maintenant = time.time()
        par_charge = {d.charge: d for d in self.decisions}
        return {
            "mode": "simulation",
            "charges": [
                {
                    "id": c.id, "nom": c.nom, "priorite": c.priorite, "mode": c.mode, "puissance_w": c.puissance_w,
                    "en_marche_simule": self.etats.get(c.id, routage.EtatCharge()).allumee,
                    "motif": par_charge[c.id].motif if c.id in par_charge else None,
                    "contrainte": par_charge[c.id].contrainte if c.id in par_charge else None,
                    "jours_de_simulation": round((maintenant - self.simulation_depuis.get(c.id, maintenant)) / 86400, 1),
                    "simulation_suffisante": maintenant - self.simulation_depuis.get(c.id, maintenant) >= JOURS_SIMULATION * 86400,
                    "bascules_derniere_heure": self.etats.get(c.id, routage.EtatCharge()).bascules_derniere_heure(maintenant),
                }
                for c in self.charges
            ],
            "journal": [
                {"heure": dt_util.utc_from_timestamp(d.horodatage).isoformat(timespec="seconds"),
                 "charge": d.equipement, "etat": d.consigne.get("etat"), "motif": d.motif}
                for d in self.journal.lire()[-20:]
            ],
        }

    @property
    def en_marche(self) -> int:
        return sum(1 for c in self.charges if self.etats.get(c.id, routage.EtatCharge()).allumee)
