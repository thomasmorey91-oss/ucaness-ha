"""Couplage AC et passerelles PV (lot 1 bis) : l'UHome ajoutée à une maison déjà solaire.

Python pur, sans Home Assistant. Trois topologies, chacune avec UNE source de référence par
branche (aucun double comptage) :

- DC : panneaux sur les MPPT de l'UHome, production = MPPT 1 + MPPT 2 ;
- AC : panneaux sur des micro-onduleurs (ou un onduleur réseau) côté AC, l'UHome n'a rien sur ses
  MPPT ; production = passerelle PV (Enphase Envoy, Hoymiles DTU, APsystems ECU…) ;
- MIXTE : les deux ; production = MPPT + passerelle.

Un site AC est reconnu même quand les MPPT de l'UHome restent à zéro : avec une passerelle
déclarée, des MPPT muets ne veulent pas dire « pas de solaire ».

Recette (plan de développement, critères réglables dans criteres.py) : surplus AC d'au moins
500 W, batterie non pleine ⇒ soutirage moyen ≤ 50 W sur 10 min, et part de l'énergie chargée
prise au réseau ≤ 2 % sur la journée. `ControleCharge` l'évalue sur les mesures, sans rien
commander. Le comportement réel de l'UHome sur un surplus AC externe reste à confirmer par
UCanPower et par un site pilote.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Iterable

DC = "dc"
AC = "ac"
MIXTE = "mixte"
SANS = "sans"
INCONNUE = "inconnue"
TOPOLOGIES = (DC, AC, MIXTE, SANS)
CHOIX = ("auto", DC, AC, MIXTE, SANS)

SURPLUS_AC_MIN_W = 500.0      # fenêtre retenue pour la recette : surplus AC d'au moins 500 W
SOC_PLEIN = 99.0              # batterie considérée pleine (plus de place pour le surplus)
FENETRE_S = 600.0             # 10 min
MPPT_ACTIF_KWH = 1.0          # production cumulée des MPPT au-delà de laquelle ils servent

CONFORME = "conforme"
NON_CONFORME = "non_conforme"
INDETERMINE = "indetermine"


def topologie(choix: str | None, passerelle: bool, mppt_kwh: float | None) -> str:
    """Topologie du site.

    choix : réglage de l'utilisateur (« auto » par défaut) ; un choix explicite l'emporte toujours.
    passerelle : une passerelle PV est déclarée (même muette : suivi dégradé, pas « sans solaire »).
    mppt_kwh : production cumulée des MPPT de l'UHome depuis sa mise en service (None si inconnue).
    """
    if choix in TOPOLOGIES:
        return choix
    mppt = mppt_kwh is not None and mppt_kwh >= MPPT_ACTIF_KWH
    if passerelle and mppt:
        return MIXTE
    if passerelle:
        return AC            # MPPT à zéro ou inconnus : site AC, pas « sans solaire »
    if mppt:
        return DC
    return INCONNUE if mppt_kwh is None else SANS


def solaire_w(topo: str, mppt_w: float | None, passerelle_w: float | None) -> float | None:
    """Production solaire totale, une source par branche ; None si une source attendue manque."""
    if topo == DC:
        return None if mppt_w is None else max(0.0, mppt_w)
    if topo == AC:
        return None if passerelle_w is None else max(0.0, passerelle_w)
    if topo == MIXTE:
        if mppt_w is None or passerelle_w is None:
            return None
        return max(0.0, mppt_w) + max(0.0, passerelle_w)
    if topo == SANS:
        return 0.0
    return None


def maison_w(reseau_w: float | None, solaire: float | None, batterie_w: float | None) -> float | None:
    """Consommation de la maison par bilan : réseau (soutirage > 0) + solaire − batterie (charge > 0).

    Sur un site AC, la consommation estimée par l'UHome ignore la production des micro-onduleurs ;
    ce bilan la recalcule à partir du compteur au point de raccordement."""
    if reseau_w is None or solaire is None or batterie_w is None:
        return None
    return max(0.0, reseau_w + solaire - batterie_w)


def surplus_ac_w(topo: str, passerelle_w: float | None, maison: float | None) -> float | None:
    """Surplus produit côté AC (passerelle − maison), disponible pour charger l'UHome."""
    if topo not in (AC, MIXTE) or passerelle_w is None or maison is None:
        return None
    return max(0.0, passerelle_w - maison)


@dataclass(frozen=True)
class Echantillon:
    t: float                      # secondes Unix
    surplus_ac_w: float | None
    batterie_w: float | None      # > 0 : charge
    reseau_w: float | None        # > 0 : soutirage
    soc: float | None


@dataclass
class ControleCharge:
    """Recette du couplage AC sur les mesures : soutirage pendant les charges sur surplus AC.

    Les échantillons arrivent à pas irrégulier (lectures) ; chaque échantillon pèse la durée qui le
    sépare du suivant, plafonnée à 5 min (une coupure de mesure ne compte pas)."""

    soutirage_max_w: float = 50.0
    part_max_pct: float = 2.0
    pas_max_s: float = 300.0
    _fenetre: deque = field(default_factory=lambda: deque(maxlen=2000))
    _jour: str | None = None
    charge_wh: float = 0.0
    reseau_charge_wh: float = 0.0
    fenetres_conformes: int = 0
    fenetres_non_conformes: int = 0
    pire_soutirage_w: float | None = None
    _precedent: Echantillon | None = None

    def ajouter(self, e: Echantillon, jour: str) -> None:
        if self._jour != jour:
            self._jour = jour
            self.charge_wh = self.reseau_charge_wh = 0.0
            self.fenetres_conformes = self.fenetres_non_conformes = 0
            self.pire_soutirage_w = None
            self._fenetre.clear()
            self._precedent = None        # le dernier point de la veille ne compte pas pour aujourd'hui
        p, self._precedent = self._precedent, e
        if p is None:
            return
        dt = min(max(0.0, e.t - p.t), self.pas_max_s)
        if dt <= 0 or p.batterie_w is None or p.reseau_w is None:
            return
        h = dt / 3600
        # Énergie chargée et part prise au réseau : toute charge, à chaque pas (journée entière).
        charge = max(0.0, p.batterie_w)
        if charge > 0:
            self.charge_wh += charge * h
            self.reseau_charge_wh += min(charge, max(0.0, p.reseau_w)) * h
        # Fenêtres de 10 min : seulement pendant un surplus AC suffisant, batterie non pleine.
        eligible = (p.surplus_ac_w is not None and p.surplus_ac_w >= SURPLUS_AC_MIN_W
                    and p.soc is not None and p.soc < SOC_PLEIN)
        if not eligible:
            self._fenetre.clear()
            return
        self._fenetre.append((p.t, dt, max(0.0, p.reseau_w)))
        debut = self._fenetre[0][0]
        if e.t - debut >= FENETRE_S:
            duree = sum(d for _, d, _ in self._fenetre)
            moyenne = sum(d * r for _, d, r in self._fenetre) / duree if duree else 0.0
            if moyenne <= self.soutirage_max_w:
                self.fenetres_conformes += 1
            else:
                self.fenetres_non_conformes += 1
            self.pire_soutirage_w = moyenne if self.pire_soutirage_w is None else max(self.pire_soutirage_w, moyenne)
            self._fenetre.clear()

    @property
    def part_reseau_pct(self) -> float | None:
        return None if self.charge_wh < 50 else 100 * self.reseau_charge_wh / self.charge_wh

    @property
    def statut(self) -> str:
        part = self.part_reseau_pct
        if self.fenetres_non_conformes or (part is not None and part > self.part_max_pct):
            return NON_CONFORME
        if self.fenetres_conformes and part is not None:
            return CONFORME
        return INDETERMINE

    def attributs(self) -> dict:
        part = self.part_reseau_pct
        return {
            "jour": self._jour,
            "fenetres_conformes": self.fenetres_conformes,
            "fenetres_non_conformes": self.fenetres_non_conformes,
            "pire_soutirage_moyen_w": None if self.pire_soutirage_w is None else round(self.pire_soutirage_w),
            "energie_chargee_kwh": round(self.charge_wh / 1000, 2),
            "dont_reseau_kwh": round(self.reseau_charge_wh / 1000, 2),
            "part_reseau_pct": None if part is None else round(part, 1),
            "seuil_soutirage_w": self.soutirage_max_w,
            "seuil_part_pct": self.part_max_pct,
        }


# ------------------------------------------------------------------------ passerelles PV

# Intégrations Home Assistant reconnues comme passerelles de micro-onduleurs (plateforme de
# l'entité) ; toute autre entité de puissance peut être choisie à la main.
PLATEFORMES = {
    "enphase_envoy": "Enphase Envoy",
    "hoymiles_wifi": "Hoymiles",
    "hoymiles": "Hoymiles",
    "apsystems": "APsystems",
    "apsystems_ecu_r_local": "APsystems ECU",
    "apsystemsapi_local": "APsystems",
}
MOTS_PRODUCTION = ("production", "produc", "solar", "solaire", "pv", "current_power", "power_production")


@dataclass(frozen=True)
class EntiteCandidate:
    entity_id: str
    plateforme: str | None
    device_class: str | None
    unite: str | None


def proposer_passerelles(entites: Iterable[EntiteCandidate]) -> list[str]:
    """Entités de puissance qui ressemblent à la production d'une passerelle PV, les plus sûres d'abord."""
    resultats = []
    for e in entites:
        if e.device_class != "power" or (e.unite or "").lower() not in ("w", "kw"):
            continue
        nom = e.entity_id.lower()
        if e.entity_id.startswith("sensor.uhome_") or e.entity_id.startswith("sensor.ucan"):
            continue
        connue = e.plateforme in PLATEFORMES
        if connue or any(m in nom for m in MOTS_PRODUCTION):
            resultats.append((0 if connue else 1, 0 if "production" in nom else 1, e.entity_id))
    return [eid for *_, eid in sorted(resultats)]


@dataclass(frozen=True)
class EtatPasserelle:
    entite: str | None
    connectee: bool
    puissance_w: float | None
    age_s: float | None
    marque: str | None
    message: str


def etat_passerelle(entite: str | None, valeur: object, unite: str | None, mise_a_jour: float | None,
                    maintenant: float, plateforme: str | None, fraicheur_s: float = 900) -> EtatPasserelle:
    """Test de connexion : valeur lisible, unité connue, mesure récente."""
    marque = PLATEFORMES.get(plateforme or "")
    if not entite:
        return EtatPasserelle(None, False, None, None, None, "aucune passerelle choisie")
    try:
        nombre = float(valeur)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return EtatPasserelle(entite, False, None, None, marque, "valeur illisible ou indisponible")
    facteur = {"w": 1.0, "kw": 1000.0}.get((unite or "").lower())
    if facteur is None:
        return EtatPasserelle(entite, False, None, None, marque, f"unité inconnue ({unite})")
    age = None if mise_a_jour is None else max(0.0, maintenant - mise_a_jour)
    if age is not None and age > fraicheur_s:
        return EtatPasserelle(entite, False, nombre * facteur, age, marque, "mesure trop ancienne")
    return EtatPasserelle(entite, True, nombre * facteur, age, marque, "connectée")
