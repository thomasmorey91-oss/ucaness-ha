"""Recharge du véhicule, côté Home Assistant (lot 3) : SIMULATION SEULEMENT.

Toutes les 30 s, Ucan calcule ce qu'il demanderait à la borne ou à la prise selon la stratégie
recommandée (recommandation.py) et le profil saisi (recharge.py), écrit chaque changement au
journal des décisions en mode simulation et le publie dans `sensor.ucan_recharge_simulee`.

Cette version n'a AUCUN chemin d'envoi : ni borne, ni prise, ni véhicule ne sont commandés.
L'activation réelle viendra après 7 jours de simulation relus et l'accord explicite de Thomas.
"""
from __future__ import annotations

from datetime import timedelta
import time
from typing import Any, Callable

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import journal, recharge_sim, recommandation, reglages, vehicule_ha
from .const import CONF_DEVICE_CODE, DOMAIN
from .coordinator import UcanessConfigEntry
from .textes import code as code_texte, simple, t
from .recharge_ha import branche as branche_vehicule, profil as profil_recharge

INTERVALLE = timedelta(seconds=30)
JOURS_SIMULATION = 7
VERSION_STOCKAGE = 1
EQUIPEMENT = "recharge_vehicule"
SEUIL_BRANCHE_W = 50        # puissance mesurée au-delà de laquelle le véhicule est tenu pour branché


def _nombre(hass: HomeAssistant, entite: str | None) -> float | None:
    etat = hass.states.get(entite) if entite else None
    if etat is None:
        return None
    try:
        valeur = float(etat.state)
    except (TypeError, ValueError):
        return None
    return valeur * 1000 if etat.attributes.get("unit_of_measurement") == "kW" else valeur


class RechargeSimulee:
    """Décide, journalise, publie. N'envoie rien."""

    def __init__(self, hass: HomeAssistant, entry: UcanessConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.profil = profil_recharge(entry)
        self.etat = recharge_sim.EtatRecharge()
        self.decision: recharge_sim.DecisionRecharge | None = None
        self.strategie = recommandation.OBSERVER
        self.journal = journal.Journal(taille_max=2000)
        self.simulation_depuis: float | None = None
        self._store = Store(hass, VERSION_STOCKAGE, f"{DOMAIN}.recharge.{entry.data[CONF_DEVICE_CODE]}")
        self._ecouteurs: list[Callable[[], None]] = []
        self.vehicule_branche: bool | None = None

    @property
    def active(self) -> bool:
        return self.profil.pilotable

    async def charger(self) -> None:
        donnees = await self._store.async_load() or {}
        self.journal = journal.Journal.depuis_dict(donnees.get("journal"), taille_max=2000)
        self.simulation_depuis = donnees.get("simulation_depuis")

    @callback
    def demarrer(self) -> Callable[[], None]:
        if not self.active:
            return lambda: None
        self.simulation_depuis = self.simulation_depuis or time.time()
        arret = async_track_time_interval(self.hass, self._sur_minuterie, INTERVALLE)
        self.decider("demarrage")
        return arret

    @callback
    def ecouter(self, rappel: Callable[[], None]) -> Callable[[], None]:
        self._ecouteurs.append(rappel)
        return lambda: self._ecouteurs.remove(rappel)

    @callback
    def _sur_minuterie(self, _now: Any) -> None:
        self.decider("intervalle")

    def _vehicule(self, local: Any) -> recharge_sim.Vehicule:
        cfg = vehicule_ha.config(self.entry) or {}
        branche = branche_vehicule(self.hass, self.profil)
        if branche is None:     # repli : la recharge consomme, le véhicule est donc branché
            puissance = _nombre(self.hass, self.profil.puissance)
            branche = True if puissance is not None and puissance > SEUIL_BRANCHE_W else None
        capacite = cfg.get("capacite_kwh")
        return recharge_sim.Vehicule(
            soc=vehicule_ha.soc_mesure(self.hass, cfg) if cfg else None,
            cible=float(cfg.get("soc_cible") or vehicule_ha.DEFAUTS["soc_cible"]),
            capacite_kwh=float(capacite) if capacite else None, branche=branche,
            depart=recharge_sim.prochain_depart(local, self.profil.depart))

    def _heures_creuses(self) -> tuple[str, str] | None:
        valeur = lambda cle: reglages.valeur(self.hass, self.entry, cle)  # noqa: E731
        if valeur("type_tarif") == reglages.TARIF_BASE:
            return None
        debut, fin = valeur("hc_debut"), valeur("hc_fin")
        return (debut[:5], fin[:5]) if isinstance(debut, str) and isinstance(fin, str) else None

    @callback
    def decider(self, declencheur: str) -> None:
        if not self.active:
            return
        fonctions = getattr(self.entry.runtime_data, "fonctions", None)
        reco = getattr(fonctions, "recommandation", None)
        self.strategie = reco.strategie if reco is not None else recommandation.OBSERVER
        m = self.entry.runtime_data.suivi_mesure.mesure
        maintenant, local = time.time(), dt_util.now()
        vehicule = self._vehicule(local)
        self.vehicule_branche = vehicule.branche
        reseau_w = m.reseau_w
        routage = getattr(self.entry.runtime_data, "routage", None)
        if reseau_w is not None and routage is not None:
            # Arbitrage : les charges du routage au moins aussi prioritaires que le véhicule se servent d'abord.
            reseau_w = routage.reseau_de_base(reseau_w) + routage.puissance_simulee(priorite_max=self.profil.priorite)
        d = recharge_sim.decider(self.profil, self.strategie, self.etat, vehicule, reseau_w,
                                 m.pilotable, m.pilotable_lent, maintenant, local, self._heures_creuses())
        self.decision = d
        if d.changement:
            self.journal.ecrire(journal.Decision(
                maintenant, self.entry.data[CONF_DEVICE_CODE], EQUIPEMENT, journal.SIMULATION, simple(d.motif),
                {"puissance_w": round(d.puissance_w), "intensite_a": d.intensite_a},
                details={"contrainte": d.contrainte, "motif_code": code_texte(d.motif), "strategie": self.strategie, "declencheur": declencheur,
                         "reseau_w": None if m.reseau_w is None else round(m.reseau_w),
                         "reseau_simule_w": None if reseau_w is None else round(reseau_w)},
            ))
            self._store.async_delay_save(self._donnees, 60)
        for rappel in list(self._ecouteurs):
            rappel()

    def deroger(self, recharger: bool | None, heures: float | None) -> None:
        """Recharge immédiate ou arrêt (simulation) ; recharger=None lève la dérogation. Décision immédiate."""
        if recharger is None:
            recharge_sim.lever_derogation(self.etat)
        else:
            recharge_sim.deroger(self.etat, recharger, heures, time.time())
        self.decider("derogation")

    def _prochaine_action(self):
        local = dt_util.now()
        if self.etat.derogation is not None and self.etat.derogation_jusqu_a:
            fin = dt_util.as_local(dt_util.utc_from_timestamp(self.etat.derogation_jusqu_a)).strftime("%H:%M")
            return t("vp_fin_derogation", fin=fin)
        depart = recharge_sim.prochain_depart(local, self.profil.depart)
        creuses = self._heures_creuses()
        if self.strategie in (recommandation.HEURES_CREUSES, recommandation.SURPLUS_PUIS_CREUSES) and creuses:
            return (t("vp_creuses_depart", heure=creuses[0], depart=f"{depart:%H:%M}") if depart
                    else t("vp_creuses", heure=creuses[0]))
        if depart:
            return t("vp_depart", depart=f"{depart:%H:%M}")
        return None

    def _donnees(self) -> dict[str, Any]:
        return {"journal": self.journal.vers_dict(), "simulation_depuis": self.simulation_depuis}

    def attributs(self) -> dict[str, Any]:
        maintenant = time.time()
        depuis = self.simulation_depuis or maintenant
        d = self.decision
        return {
            "mode": "simulation",
            "strategie": self.strategie,
            "equipement": self.profil.type,
            "modulable": self.profil.modulable,
            "priorite": self.profil.priorite,
            "branche": self.vehicule_branche,
            "source_branche": "entite" if self.profil.branche else "puissance",
            "en_charge_simule": bool(d and d.en_charge),
            "intensite_a": d.intensite_a if d else None,
            "motif": simple(d.motif) if d else None,
            "motif_code": code_texte(d.motif) if d else None,
            "contrainte": d.contrainte if d else None,
            "derogation": None if self.etat.derogation is None else ("recharge" if self.etat.derogation else "arret"),
            "derogation_fin": None if self.etat.derogation_jusqu_a is None
            else dt_util.utc_from_timestamp(self.etat.derogation_jusqu_a).isoformat(timespec="seconds"),
            "prochaine_action": simple(pa := self._prochaine_action()),
            "prochaine_action_code": code_texte(pa),
            "jours_de_simulation": round((maintenant - depuis) / 86400, 1),
            "simulation_suffisante": maintenant - depuis >= JOURS_SIMULATION * 86400,
            "journal": [
                {"heure": dt_util.utc_from_timestamp(j.horodatage).isoformat(timespec="seconds"),
                 "puissance_w": j.consigne.get("puissance_w"), "motif": j.motif,
                 "motif_code": (j.details or {}).get("motif_code")}
                for j in self.journal.lire()[-20:]
            ],
        }
