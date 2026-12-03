"""Fonctions disponibles et suggestions chiffrées, côté Home Assistant (lot 0 et lot 4).

- `sensor.ucaness_fonctions` : chaque fonction d'Ucan avec son statut (En attente avec ce qui lui
  manque, Détectée, À confirmer, Active), calculé par le registre des capacités (capacites.py) à
  partir de ce qui est réellement présent sur le site.
- `sensor.ucan_suggestions` : pour les fonctions en attente, le gain que le module manquant aurait
  apporté, calculé chaque soir sur les 30 derniers jours mesurés (suggestions.py). Ucan lit ce
  capteur sans recalculer.

Lecture seule : rien n'est commandé ni modifié, en dehors du choix « Ne plus proposer ».
"""
from __future__ import annotations

from datetime import date, timedelta
import logging
import time
from typing import Any, Callable

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_call_later, async_track_time_change
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import capacites as cap, recommandation as reco, reglages, suggestions as sug, vehicule_ha
from .const import CONF_DEVICE_CODE, DOMAIN
from .coordinator import UcanessConfigEntry
from .routage_ha import CONF_ROUTAGE, JOURS_SIMULATION, entite_solaire_absorbe
from .recharge_ha import profil as recharge_profil

_LOGGER = logging.getLogger(__name__)

E_INJECTION = "sensor.uhome_injection_reseau_totale"
E_MAISON = "sensor.uhome_puissance_maison"
E_PREVISION = "sensor.solcast_pv_forecast_prevision_demain"
# Sortie de secours (EPS) raccordée : déclarée par l'utilisateur dans le package jarvis_secours.yaml.
# Ni l'onduleur ni l'API ne disent si des circuits sont branchés sur la sortie LOAD.
E_SECOURS = "input_boolean.jarvis_secours_cablee"
# Mode alerte en service : les automatisations du package jarvis_secours.yaml (repérées par leur `id`,
# l'identifiant d'entité dépend du nom) sont actives et les alertes Jarvis sont autorisées.
SECOURS_AUTOMATISATIONS = frozenset({"jarvis_secours_debut_coupure", "jarvis_secours_suivi_coupure",
                                     "jarvis_secours_fin_coupure", "jarvis_secours_risque"})
E_ALERTES = "input_boolean.jarvis_alertes_actives"
USAGES = {"chauffe_eau": cap.RELAIS_CHAUFFE_EAU, "piscine": cap.RELAIS_PISCINE, "pac": cap.COMMANDE_PAC}
SUIVABLES = ("chauffe_eau", "piscine", "pac")   # modules du routage : cumul solaire par charge
HEURE_ANALYSE = (21, 0)            # avant le résumé du soir
VERSION_STOCKAGE = 1


class Fonctions:
    def __init__(self, hass: HomeAssistant, entry: UcanessConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self._store = Store(hass, VERSION_STOCKAGE, f"{DOMAIN}.suggestions.{entry.data[CONF_DEVICE_CODE]}")
        self.refusees: list[str] = []
        self.annoncees: dict[str, float] = {}
        self.en_vigueur: list[sug.Suggestion] = []
        self.a_annoncer: list[str] = []
        self.derniere_analyse: str | None = None
        self.jours_historique = 0
        self.manques: list[str] = []
        self.recommandation: reco.Recommandation | None = None
        # Suivi après l'ajout (lot 4.8) : dernière estimation par fonction, fonctions en attente lors de
        # la dernière analyse, et suivis ouverts {fonction: {ajout, estimation, resultat}}.
        self.estimees: dict[str, dict[str, Any]] = {}
        self.attente_precedente: set[str] | None = None
        self.suivis: dict[str, dict[str, Any]] = {}
        self.comparaisons: list[dict[str, Any]] = []
        self._ecouteurs: list[Callable[[], None]] = []

    # ------------------------------------------------------------------ cycle de vie
    async def charger(self) -> None:
        donnees = await self._store.async_load() or {}
        self.refusees = list(donnees.get("refusees") or [])
        self.annoncees = {k: float(v) for k, v in (donnees.get("annoncees") or {}).items()}
        self.estimees = dict(donnees.get("estimees") or {})
        self.attente_precedente = set(donnees["attente"]) if "attente" in donnees else None
        self.suivis = dict(donnees.get("suivis") or {})

    @callback
    def demarrer(self) -> Callable[[], None]:
        arrets = [
            async_track_time_change(self.hass, self._sur_heure, hour=HEURE_ANALYSE[0], minute=HEURE_ANALYSE[1], second=0),
            async_call_later(self.hass, 120, self._sur_heure),          # première analyse après le démarrage
            self.entry.runtime_data.async_add_listener(self._notifier),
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

    # ------------------------------------------------------------------ fonctions
    def modules(self) -> list[cap.Module]:
        coordinator = self.entry.runtime_data
        out = [cap.Module("uhome", "uhome", frozenset({cap.MESURE_UHOME}),
                          disponible=bool(coordinator.last_update_success and coordinator.data))]
        suivi = getattr(coordinator, "suivi_mesure", None)
        if suivi is not None and suivi.mesure.pilotable_lent:
            apports = {cap.MESURE_RESEAU}
            if len(suivi.mesure.phases) > 1:
                apports.add(cap.MESURE_PAR_PHASE)
            out.append(cap.Module(",".join(suivi.mesure.sources), "compteur_reseau", frozenset(apports)))
        couplage = getattr(coordinator, "couplage", None)
        if couplage is not None and couplage.passerelle.entite:
            out.append(cap.Module(couplage.passerelle.entite, "passerelle_pv", frozenset({cap.PASSERELLE_PV}),
                                  disponible=couplage.passerelle.connectee))
        prix_hp = reglages.valeur(self.hass, self.entry, "prix_hp")
        if isinstance(prix_hp, (int, float)) and prix_hp > 0:
            out.append(cap.Module("contrat", "tarif", frozenset({cap.TARIF})))
        if self.hass.states.get(E_PREVISION) is not None:
            out.append(cap.Module(E_PREVISION, "prevision_solaire", frozenset({cap.PREVISION_SOLAIRE})))
        secours = self.hass.states.get(E_SECOURS)
        if secours is not None and secours.state == "on":
            out.append(cap.Module(E_SECOURS, "sortie_secours", frozenset({cap.SORTIE_SECOURS})))
        profil = recharge_profil(self.entry)
        if profil.pilotable:
            apport = cap.BORNE_MODULABLE if profil.modulable else cap.PRISE_PILOTEE
            out.append(cap.Module(profil.intensite or profil.commande or "recharge", "recharge", frozenset({apport}),
                                  disponible=self.hass.states.get(profil.intensite or profil.commande or "") is not None))
        for charge in (self.entry.options.get(CONF_ROUTAGE) or {}).get("charges") or []:
            apport = USAGES.get(charge.get("usage"))
            if apport:
                out.append(cap.Module(str(charge.get("id")), str(charge.get("usage")), frozenset({apport}),
                                      disponible=self.hass.states.get(str(charge.get("id"))) is not None))
            capteur = charge.get("sonde") or charge.get("compteur_eau")
            if charge.get("usage") == "chauffe_eau" and capteur:
                out.append(cap.Module(str(capteur), "eau_chaude", frozenset({cap.SONDE_EAU_CHAUDE}),
                                      disponible=self.hass.states.get(str(capteur)) is not None))
        return out

    def essais(self) -> dict[str, str]:
        essais: dict[str, str] = {}
        installation = self.hass.states.get("sensor.ucaness_installation")
        essais["pilotage_nuit"] = cap.ACTIVE if installation is not None and installation.state == "en_service" else cap.DETECTEE
        essais["mode_alerte"] = cap.ACTIVE if self._secours_en_service() else cap.DETECTEE
        routage = getattr(self.entry.runtime_data, "routage", None)
        if routage is not None:
            maintenant = time.time()
            for charge in (self.entry.options.get(CONF_ROUTAGE) or {}).get("charges") or []:
                fonction = {"chauffe_eau": "chauffe_eau", "piscine": "piscine", "pac": "pac"}.get(charge.get("usage"))
                if fonction:
                    depuis = routage.simulation_depuis.get(str(charge.get("id")), maintenant)
                    essais[fonction] = cap.A_CONFIRMER if maintenant - depuis >= JOURS_SIMULATION * 86400 else cap.DETECTEE
        return essais

    def _secours_en_service(self) -> bool:
        """Mode alerte assuré par le package jarvis_secours : ses automatisations de coupure et de
        risque sont actives, et les alertes Jarvis sont autorisées. Lecture seule."""
        alertes = self.hass.states.get(E_ALERTES)
        if alertes is None or alertes.state != "on":
            return False
        actives = {etat.attributes.get("id") for etat in self.hass.states.async_all("automation") if etat.state == "on"}
        return SECOURS_AUTOMATISATIONS <= actives

    def etats(self) -> list[cap.EtatFonction]:
        return cap.evaluer(self.modules(), self.essais())

    # ------------------------------------------------------------------ suggestions
    @callback
    def _sur_heure(self, _now: Any = None) -> None:
        self.entry.async_create_background_task(self.hass, self.analyser(), "ucaness_suggestions")

    async def _par_jour(self, entite: str, type_: str, jours: int) -> dict[date, float]:
        """Somme par jour local des statistiques horaires (« change » en kWh, « mean » en W → kWh)."""
        try:
            from homeassistant.components.recorder import get_instance
            from homeassistant.components.recorder.statistics import statistics_during_period
        except ImportError:
            return {}
        fin = dt_util.start_of_local_day()
        debut = fin - timedelta(days=jours)
        try:
            lignes = await get_instance(self.hass).async_add_executor_job(
                statistics_during_period, self.hass, debut, fin, {entite}, "hour", None, {type_})
        except (KeyError, RuntimeError, AttributeError) as err:     # enregistreur absent ou pas prêt
            _LOGGER.debug("Statistiques indisponibles pour %s : %s", entite, err)
            return {}
        par_jour: dict[date, list[float]] = {}
        for ligne in lignes.get(entite, []):
            valeur = ligne.get(type_)
            if not isinstance(valeur, (int, float)):
                continue
            debut_h = ligne.get("start")
            if isinstance(debut_h, (int, float)):
                debut_h = dt_util.utc_from_timestamp(debut_h)
            jour = dt_util.as_local(debut_h).date()
            par_jour.setdefault(jour, []).append(valeur if type_ == "change" else valeur / 1000)
        # Un jour ne compte que s'il est presque complet (au moins 20 heures relevées).
        return {j: sum(v) for j, v in par_jour.items() if len(v) >= 20}

    async def analyser(self) -> None:
        valeur = lambda cle: reglages.valeur(self.hass, self.entry, cle)  # noqa: E731
        attente = {e.cle for e in cap.en_attente(self.etats())}
        injection = await self._par_jour(E_INJECTION, "change", sug.JOURS_ANALYSE)
        maison = await self._par_jour(E_MAISON, "mean", sug.JOURS_ANALYSE)
        self.jours_historique = min(len(injection), len(maison)) if maison else len(injection)
        self.manques = []
        calculees: list[sug.Suggestion | None] = []
        prix_inj, prix_hp, prix_hc = valeur("prix_injection"), valeur("prix_hp"), valeur("prix_hc")
        heures_creuses = valeur("type_tarif") != reglages.TARIF_BASE and isinstance(prix_hc, (int, float))
        prix_evite = prix_hc if heures_creuses else prix_hp
        if "chauffe_eau" in attente:
            if isinstance(prix_evite, (int, float)) and isinstance(prix_inj, (int, float)):
                declare = next((c for c in (self.entry.options.get(CONF_ROUTAGE) or {}).get("charges") or []
                                if c.get("usage") == "chauffe_eau"), None)
                bas, haut, techno = sug.besoin_ballon(declare.get("type") if declare else None)
                calculees.append(sug.chauffe_eau(injection, (bas, haut), prix_evite, prix_inj, techno))
            else:
                self.manques.append("prix d'achat et de revente (réglages du contrat)")
        if "mode_alerte" in attente:
            capacite, plancher = valeur("capacite"), valeur("plancher")
            if isinstance(capacite, (int, float)) and isinstance(plancher, (int, float)):
                calculees.append(sug.sortie_secours(capacite * (1 - plancher / 100), maison))
            else:
                self.manques.append("capacité et plancher de la batterie")
        for s in calculees:
            if s is not None and s.euros_an is not None:
                self.estimees[s.fonction] = s.vers_dict()
        await self.suivre(attente, prix_evite, prix_inj)
        self.en_vigueur = sug.valides(calculees, self.refusees)
        annonces = sug.a_annoncer(self.en_vigueur, self.annoncees)
        self.a_annoncer = [s.fonction for s in annonces]
        for s in annonces:
            self.annoncees[s.fonction] = s.valeur_reference
        self.recommandation = self.recommander(injection)
        self.derniere_analyse = dt_util.now().isoformat(timespec="minutes")
        await self._store.async_save(self._donnees())
        self._notifier()

    def _donnees(self) -> dict[str, Any]:
        donnees: dict[str, Any] = {"refusees": self.refusees, "annoncees": self.annoncees, "estimees": self.estimees,
                                   "suivis": self.suivis}
        if self.attente_precedente is not None:
            donnees["attente"] = sorted(self.attente_precedente)
        return donnees

    def _charge_de(self, fonction: str) -> dict[str, Any] | None:
        return next((c for c in (self.entry.options.get(CONF_ROUTAGE) or {}).get("charges") or []
                     if c.get("usage") == fonction), None)

    async def suivre(self, attente: set[str], prix_evite: Any, prix_inj: Any) -> None:
        """Ouvre un suivi quand une fonction suivable quitte « En attente », puis compare l'estimation
        au solaire réellement pris par le module sur les 30 jours suivants (suggestions.comparer)."""
        aujourd_hui = dt_util.now().date()
        if self.attente_precedente is not None:
            for fonction in sorted(self.attente_precedente - attente):
                if fonction in SUIVABLES and fonction not in self.suivis and self._charge_de(fonction):
                    self.suivis[fonction] = {"ajout": aujourd_hui.isoformat(), "estimation": self.estimees.get(fonction),
                                             "charge": self._charge_de(fonction).get("id")}
        self.attente_precedente = set(attente)
        routage = getattr(self.entry.runtime_data, "routage", None)
        comparaisons = []
        for fonction, suivi in sorted(self.suivis.items()):
            if suivi.get("resultat"):
                comparaisons.append(suivi["resultat"])
                continue
            ajout = date.fromisoformat(suivi["ajout"])
            jours = min(sug.JOURS_SUIVI + 15, (aujourd_hui - ajout).days + 1)
            solaire = await self._par_jour(entite_solaire_absorbe(str(suivi.get("charge"))), "change", jours) if jours > 1 else {}
            simule = routage is None or (routage.attributs().get("mode") == "simulation")
            resultat = sug.comparer(fonction, ajout, suivi.get("estimation"), solaire, prix_evite, prix_inj,
                                    aujourd_hui, provenance="simule" if simule else "estime")
            if resultat["statut"] == sug.SUIVI_TERMINE:
                suivi["resultat"] = resultat           # figé : la comparaison ne bouge plus
            comparaisons.append(resultat)
        self.comparaisons = comparaisons

    def recommander(self, injection: dict[date, float] | None = None) -> reco.Recommandation:
        """Stratégie de recharge recommandée pour ce foyer (recommandation.py). Calcul seul."""
        valeur = lambda cle: reglages.valeur(self.hass, self.entry, cle)  # noqa: E731
        profil = recharge_profil(self.entry)
        v = vehicule_ha.config(self.entry) or {}
        injection = injection or {}

        def heure(texte: Any):
            try:
                h, m = str(texte).split(":")[:2]
                return dt_util.parse_time(f"{int(h):02d}:{int(m):02d}")
            except (TypeError, ValueError):
                return None
        creuses = None
        if valeur("type_tarif") != reglages.TARIF_BASE and heure(valeur("hc_debut")) and heure(valeur("hc_fin")):
            creuses = (heure(valeur("hc_debut")), heure(valeur("hc_fin")))
        nombre = lambda x: x if isinstance(x, (int, float)) else None  # noqa: E731
        maison = reco.Maison(
            surplus_kwh_j=(sum(injection.values()) / len(injection)) if injection else None,
            jours_mesures=len(injection), heures_creuses=creuses, prix_hp=nombre(valeur("prix_hp")),
            prix_hc=nombre(valeur("prix_hc")) if creuses else None, prix_injection=nombre(valeur("prix_injection")),
            batterie_maison=True,
        )
        vehicule = reco.Vehicule(v.get("capacite_kwh"), v.get("ac_kw"), v.get("phases"), v.get("conso_kwh_100km"))
        usage = reco.Usage(profil.km_jour, profil.presence, heure(profil.depart) if profil.depart else None)
        r = reco.recommander(profil, vehicule, usage, maison)
        if not v:
            r.manquants.insert(0, "véhicule (Options > Votre véhicule)")
        return r

    async def ne_plus_proposer(self, fonction: str, retablir: bool = False) -> None:
        if retablir:
            self.refusees = [f for f in self.refusees if f != fonction]
            self.annoncees.pop(fonction, None)
        elif fonction not in self.refusees:
            self.refusees.append(fonction)
        await self._store.async_save(self._donnees())
        await self.analyser()

    # ------------------------------------------------------------------ publication
    def attributs_fonctions(self) -> dict[str, Any]:
        return {"fonctions": cap.vers_dict(self.etats())}

    def attributs_recommandation(self) -> dict[str, Any]:
        r = self.recommandation or self.recommander()
        return {**r.vers_dict(), "derniere_analyse": self.derniere_analyse}

    def attributs_suggestions(self) -> dict[str, Any]:
        return {
            "suggestions": [{**s.vers_dict(), "a_annoncer": s.fonction in self.a_annoncer} for s in self.en_vigueur],
            "jours_historique": self.jours_historique,
            "jours_minimum": sug.JOURS_MINIMUM,
            "ne_plus_proposer": list(self.refusees),
            "donnees_manquantes": list(self.manques),
            "suivis": self.comparaisons,
            "derniere_analyse": self.derniere_analyse,
        }
