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
import logging
import time
from typing import Any, Callable

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util, slugify

from . import criteres, eau_chaude, journal, routage
from .textes import code as code_texte, simple
from .const import CONF_DEVICE_CODE, DOMAIN
from .coordinator import UcanessConfigEntry

_LOGGER = logging.getLogger(__name__)

CONF_ROUTAGE = "routage"            # options : {"charges": [ {...}, … ]}
INTERVALLE = timedelta(seconds=30)
JOURS_SIMULATION = 7
FENETRE_SOLAIRE_H = 11      # heure à partir de laquelle le surplus revient en hiver comme en été
VERSION_STOCKAGE = 1


def _nombre(hass: HomeAssistant, entite: str | None) -> float | None:
    etat = hass.states.get(entite) if entite else None
    try:
        return float(etat.state) if etat is not None else None
    except (TypeError, ValueError):
        return None


def _derogation(valeur: bool | None) -> str | None:
    return None if valeur is None else ("marche" if valeur else "arret")


def _iso(horodatage: float | None) -> str | None:
    return None if horodatage is None else dt_util.utc_from_timestamp(horodatage).isoformat(timespec="seconds")


def entite_solaire_absorbe(charge_id: str) -> str:
    """Entité du cumul solaire d'une charge routée (switch.relais_ballon → sensor.ucan_solaire_absorbe_relais_ballon)."""
    return f"sensor.ucan_solaire_absorbe_{slugify(charge_id.split('.', 1)[-1])}"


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
                marche_min_s=max(float(brut.get("marche_min_s") or 0),
                                 seuils["marche_arret_min_pac_s" if pac else "marche_arret_min_s"]),
                arret_min_s=max(float(brut.get("marche_min_s") or 0),
                                seuils["marche_arret_min_pac_s" if pac else "marche_arret_min_s"]),
                bascules_max_h=int(seuils["bascules_par_heure_max"]),
                complement=tuple(brut["complement"]) if brut.get("complement") else None,
                objectif_s=float(brut.get("objectif_s") or 0),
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
        self.profils_eau: dict[str, eau_chaude.Profil] = {}
        self.mesures: dict[str, float | None] = {}

    # ------------------------------------------------------------------ cycle de vie
    async def charger(self) -> None:
        donnees = await self._store.async_load() or {}
        self.journal = journal.Journal.depuis_dict(donnees.get("journal"), taille_max=2000)
        self.simulation_depuis = {k: float(v) for k, v in (donnees.get("simulation_depuis") or {}).items()}
        for cid, cumul in (donnees.get("cumuls") or {}).items():
            etat = self.etats.setdefault(cid, routage.EtatCharge())
            etat.solaire_kwh = float(cumul.get("solaire_kwh") or 0)
            etat.energie_kwh = float(cumul.get("energie_kwh") or 0)

    @callback
    def demarrer(self) -> Callable[[], None]:
        maintenant = time.time()
        for c in self.charges:
            self.simulation_depuis.setdefault(c.id, maintenant)
        arrets = [async_track_time_interval(self.hass, self._sur_minuterie, INTERVALLE),
                  async_track_time_interval(self.hass, self._sur_jour, timedelta(hours=24))]
        self.entry.async_create_background_task(self.hass, self.analyser_eau_chaude(), "ucaness_eau_chaude")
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
    def _sur_jour(self, _now: Any) -> None:
        self.entry.async_create_background_task(self.hass, self.analyser_eau_chaude(), "ucaness_eau_chaude")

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
        local = dt_util.now()
        self._lire_charges(local)
        reseau_w = self.reseau_simule(m.reseau_w)
        self.decisions = routage.decider(
            self.charges, self.etats, reseau_w, m.pilotable, maintenant, local,
            hysteresis_w=self.seuils["variation_surplus_w"], appliquer=True,   # état SIMULÉ
            pilotable_lent=m.pilotable_lent,
        )
        self._reference_w, self._variation_depuis = m.reseau_w, None
        for d in self.decisions:
            if d.changement:
                self.journal.ecrire(journal.Decision(
                    maintenant, self.entry.data[CONF_DEVICE_CODE], d.charge, journal.SIMULATION, simple(d.motif),
                    {"etat": "on" if d.allumer else "off"},
                    details={"contrainte": d.contrainte, "motif_code": code_texte(d.motif), "declencheur": declencheur,
                             "reseau_w": None if m.reseau_w is None else round(m.reseau_w),
                             "reseau_simule_w": None if reseau_w is None else round(reseau_w)},
                ))
        # Sauvegarde différée : changements d'état et cumuls d'énergie (regroupés sur 5 min au plus).
        self._store.async_delay_save(self._donnees, 60 if any(d.changement for d in self.decisions) else 300)
        for rappel in list(self._ecouteurs):
            rappel()

    def deroger(self, charge_id: str, allumer: bool | None, heures: float | None) -> None:
        """Dérogation de l'utilisateur sur une charge (simulation) ; allumer=None la lève. Décision immédiate."""
        charge = next((c for c in self.charges if c.id == charge_id), None)
        if charge is None:
            raise KeyError(charge_id)
        etat = self.etats.setdefault(charge_id, routage.EtatCharge(depuis=time.time() - charge.marche_min_s))
        if allumer is None:
            routage.lever_derogation(etat)
        else:
            routage.deroger(etat, allumer, heures, time.time())
        self.decider("derogation")

    def puissance_simulee(self, priorite_max: int | None = None) -> float:
        """Puissance nominale des charges simulées en marche, de priorité ≤ priorite_max."""
        return sum(c.puissance_w for c in self.charges
                   if (e := self.etats.get(c.id)) is not None and e.allumee
                   and (priorite_max is None or c.priorite <= priorite_max))

    def reseau_de_base(self, reseau_w: float | None) -> float | None:
        """Mesure du site sans la consommation réelle des charges déclarées (quand elle est mesurée)."""
        if reseau_w is None:
            return None
        return reseau_w - sum(v for v in self.mesures.values() if v)

    def reseau_simule(self, reseau_w: float | None) -> float | None:
        """Mesure corrigée pour la simulation : rien n'étant commandé, la maison sans les charges déclarées,
        plus les charges simulées en marche, plus la recharge simulée d'un véhicule prioritaire."""
        base = self.reseau_de_base(reseau_w)
        if base is None:
            return None
        ajout = self.puissance_simulee()
        recharge = getattr(self.entry.runtime_data, "recharge_sim", None)
        if recharge is not None and recharge.decision is not None and self.charges \
                and recharge.profil.priorite < min(c.priorite for c in self.charges):
            ajout += recharge.decision.puissance_w
        return base + ajout

    def _brut(self, charge_id: str) -> dict[str, Any]:
        return next((c for c in (self.entry.options.get(CONF_ROUTAGE) or {}).get("charges") or []
                     if str(c.get("id")) == charge_id), {})

    def _lire_charges(self, local: Any) -> None:
        """Mesure de puissance de chaque charge (facultative) et besoin de complément du ballon."""
        for c in self.charges:
            etat = self.etats.setdefault(c.id, routage.EtatCharge(depuis=time.time() - c.marche_min_s))
            brut = self._brut(c.id)
            # Simulation : la charge n'est pas commandée, sa mesure réelle ne reflète pas l'état simulé.
            # Elle sert à retirer sa consommation réelle de la mesure du site (reseau_de_base), pas à décider.
            self.mesures[c.id] = _nombre(self.hass, brut.get("mesure"))
            etat.puissance_mesuree_w = None
            etat.besoin_complement = None
            plan = self.plan_eau_chaude(c.id, local.hour)
            prof = self.profils_eau.get(c.id)
            if plan is not None:
                etat.besoin_complement = plan.complement
            elif prof is not None and prof.suffisant and c.complement:
                # Compteur d'eau chaude sans sonde : chauffe du jour comparée au puisage moyen (+15 %).
                chauffe_kwh = etat.marche_cumul_s * c.puissance_w / 3.6e6
                etat.besoin_complement = chauffe_kwh < prof.kwh_jour * (1 + eau_chaude.RESERVE_CONFORT_PART)

    def plan_eau_chaude(self, charge_id: str, heure: int) -> eau_chaude.Plan | None:
        """Plan de complément si le ballon a une sonde, un volume et un profil de puisage suffisant."""
        brut, prof = self._brut(charge_id), self.profils_eau.get(charge_id)
        temp, volume = _nombre(self.hass, brut.get("sonde")), brut.get("volume_l")
        if prof is None or not prof.suffisant or temp is None or not volume or not brut.get("complement"):
            return None
        capacite = eau_chaude.energie_stockee(float(brut.get("consigne_c") or 55), float(volume))
        return eau_chaude.planifier(prof, eau_chaude.energie_stockee(temp, float(volume)), capacite, heure,
                                    FENETRE_SOLAIRE_H)

    async def analyser_eau_chaude(self) -> None:
        """Profil de puisage sur 30 jours : compteur d'eau chaude (litres par heure) ou sonde du ballon."""
        for c in self.charges:
            brut = self._brut(c.id)
            if not (brut.get("sonde") or brut.get("compteur_eau")):
                continue
            puisages = await self._puisages(brut)
            if puisages:
                self.profils_eau[c.id] = eau_chaude.profil(puisages)

    async def _puisages(self, brut: dict[str, Any]) -> dict[Any, float]:
        try:
            from homeassistant.components.recorder import get_instance, history
            from homeassistant.components.recorder.statistics import statistics_during_period
        except ImportError:
            return {}
        fin = dt_util.now()
        debut = fin - timedelta(days=30)
        consigne = float(brut.get("consigne_c") or 55)
        try:
            if brut.get("compteur_eau"):
                entite = brut["compteur_eau"]
                lignes = await get_instance(self.hass).async_add_executor_job(
                    statistics_during_period, self.hass, debut, fin, {entite}, "hour", None, {"change"})
                out = {}
                for ligne in lignes.get(entite, []):
                    instant = ligne.get("start")
                    if isinstance(instant, (int, float)):
                        instant = dt_util.utc_from_timestamp(instant)
                    if isinstance(ligne.get("change"), (int, float)):
                        out[dt_util.as_local(instant)] = eau_chaude.kwh_depuis_litres(ligne["change"], consigne)
                return out
            if brut.get("sonde") and brut.get("volume_l"):
                entite = brut["sonde"]
                etats = await get_instance(self.hass).async_add_executor_job(
                    history.state_changes_during_period, self.hass, debut, fin, entite)
                releves = []
                for e in etats.get(entite, []):
                    try:
                        releves.append((dt_util.as_local(e.last_changed), float(e.state), False))
                    except (TypeError, ValueError):
                        continue
                return eau_chaude.puisages_depuis_temperature(releves, float(brut["volume_l"]))
        except (KeyError, RuntimeError, AttributeError) as err:     # enregistreur absent ou pas prêt
            _LOGGER.debug("Historique d'eau chaude indisponible : %s", err)
        return {}

    def _donnees(self) -> dict[str, Any]:
        return {"journal": self.journal.vers_dict(), "simulation_depuis": self.simulation_depuis,
                "cumuls": {cid: {"solaire_kwh": round(e.solaire_kwh, 4), "energie_kwh": round(e.energie_kwh, 4)}
                           for cid, e in self.etats.items()}}

    def solaire_kwh(self, charge_id: str) -> float:
        """Cumul de l'énergie prise au surplus par une charge (kWh, ne fait que croître)."""
        return self.etats.get(charge_id, routage.EtatCharge()).solaire_kwh

    # ------------------------------------------------------------------ publication
    def attributs(self) -> dict[str, Any]:
        maintenant = time.time()
        par_charge = {d.charge: d for d in self.decisions}
        return {
            "mode": "simulation",
            "charges": [
                {
                    "id": c.id, "nom": c.nom, "usage": self._brut(c.id).get("usage"), "priorite": c.priorite,
                    "mode": c.mode, "puissance_w": c.puissance_w,
                    "en_marche_simule": self.etats.get(c.id, routage.EtatCharge()).allumee,
                    "motif": simple(par_charge[c.id].motif) if c.id in par_charge else None,
                    "motif_code": code_texte(par_charge[c.id].motif) if c.id in par_charge else None,
                    "contrainte": par_charge[c.id].contrainte if c.id in par_charge else None,
                    "jours_de_simulation": round((maintenant - self.simulation_depuis.get(c.id, maintenant)) / 86400, 1),
                    "simulation_suffisante": maintenant - self.simulation_depuis.get(c.id, maintenant) >= JOURS_SIMULATION * 86400,
                    "bascules_derniere_heure": self.etats.get(c.id, routage.EtatCharge()).bascules_derniere_heure(maintenant),
                    "puissance_mesuree_w": self.mesures.get(c.id),
                    "derogation": _derogation(self.etats.get(c.id, routage.EtatCharge()).derogation),
                    "derogation_fin": _iso(self.etats.get(c.id, routage.EtatCharge()).derogation_jusqu_a),
                    "prochaine_action": simple(pa := routage.prochaine_action(c, self.etats.get(c.id, routage.EtatCharge()), dt_util.now())),
                    "prochaine_action_code": code_texte(pa),
                    "solaire_absorbe_kwh": round(self.etats.get(c.id, routage.EtatCharge()).solaire_kwh, 3),
                    "chauffe_cumulee_h": round(self.etats.get(c.id, routage.EtatCharge()).marche_cumul_s / 3600, 2),
                    "complement": list(c.complement) if c.complement else None,
                    "eau_chaude": self.profils_eau[c.id].vers_dict() if c.id in self.profils_eau else None,
                }
                for c in self.charges
            ],
            "journal": [
                {"heure": dt_util.utc_from_timestamp(d.horodatage).isoformat(timespec="seconds"),
                 "charge": d.equipement, "etat": d.consigne.get("etat"), "motif": d.motif,
                 "motif_code": (d.details or {}).get("motif_code")}
                for d in self.journal.lire()[-20:]
            ],
        }

    @property
    def en_marche(self) -> int:
        return sum(1 for c in self.charges if self.etats.get(c.id, routage.EtatCharge()).allumee)
