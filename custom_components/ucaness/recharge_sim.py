"""Stratégies de recharge du véhicule (lot 3) : une décision toutes les 30 s, SIMULATION SEULEMENT.

Python pur, sans Home Assistant. `decider()` reçoit le profil de recharge (recharge.py), la
stratégie recommandée (recommandation.py), la mesure au point de raccordement et l'état du
véhicule ; elle rend la puissance (et l'intensité) qu'Ucan demanderait, avec son motif. Elle ne
commande rien.

Ordre d'arbitrage (règle commune des lots 2 et 3) :
1. véhicule absent ou débranché, cible atteinte : rien ;
2. contraintes du matériel : prise en tout-ou-rien (marche 15 min, arrêt 10 min, 4 bascules par
   heure), borne réglable par pas d'1 A entre son minimum et son maximum ;
3. plafond de soutirage (puissance souscrite) : jamais dépassé, maison comprise ;
4. départ : si le temps restant ne suffit plus, recharge à la puissance permise ;
5. heures creuses (selon la stratégie) ;
6. surplus mesuré.

Mesure : une borne modulée suit le surplus avec la mesure locale (30 s). Avec la seule pince de
l'UHome (lue toutes les 15 s, fraîcheur 60 s), la borne est traitée comme une charge lente en
tout-ou-rien à son intensité minimale.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from . import recharge
from .recommandation import HEURES_CREUSES, OBSERVER, SURPLUS_PUIS_CREUSES, SURPLUS_PUIS_PROGRAMME, SURPLUS_SEUL
from .routage import DEROGATIONS_H, dans_plage

RENDEMENT = 0.90
MARGE_DEPART_S = 1800          # le complément démarre 30 min plus tôt que le strict nécessaire
HYSTERESIS_W = 300.0
MARCHE_MIN_BORNE_S, ARRET_MIN_BORNE_S, BASCULES_BORNE_H = 300, 300, 6

C_VEHICULE = "vehicule"
C_MATERIEL = "materiel"
C_PLAFOND = "plafond"
C_DEPART = "depart"
C_CREUSES = "heures_creuses"
C_SURPLUS = "surplus"
C_MESURE = "mesure"
C_STRATEGIE = "strategie"
C_DEROGATION = "derogation"


@dataclass
class EtatRecharge:
    puissance_w: float = 0.0               # puissance demandée (simulée)
    depuis: float = 0.0
    bascules: deque = field(default_factory=lambda: deque(maxlen=32))
    derogation: bool | None = None         # recharge imposée (True) ou arrêtée (False) par l'utilisateur
    derogation_jusqu_a: float | None = None

    @property
    def en_charge(self) -> bool:
        return self.puissance_w > 0

    def regler(self, puissance_w: float, maintenant: float) -> None:
        if (puissance_w > 0) != self.en_charge:
            self.depuis = maintenant
            self.bascules.append(maintenant)
        self.puissance_w = puissance_w

    def bascules_derniere_heure(self, maintenant: float) -> int:
        return sum(1 for t in self.bascules if maintenant - t < 3600)


@dataclass(frozen=True)
class Vehicule:
    soc: float | None = None               # %
    cible: float = 80.0
    capacite_kwh: float | None = None
    branche: bool | None = None            # None : inconnu
    depart: datetime | None = None         # prochain départ


@dataclass(frozen=True)
class DecisionRecharge:
    puissance_w: float
    intensite_a: int | None
    changement: bool
    contrainte: str
    motif: str

    @property
    def en_charge(self) -> bool:
        return self.puissance_w > 0


def energie_manquante_kwh(v: Vehicule) -> float | None:
    if v.soc is None or v.capacite_kwh is None:
        return None
    return max(0.0, (v.cible - v.soc) / 100 * v.capacite_kwh / RENDEMENT)


def _intensite(p: recharge.Profil, puissance_w: float) -> int:
    return int(puissance_w // (recharge.TENSION_V * p.phases))


def _palier(p: recharge.Profil, budget_w: float, modulee: bool) -> float:
    """Puissance réalisable sous un budget : pas d'1 A pour une borne modulée, sinon tout-ou-rien."""
    if not modulee:
        return p.puissance_min_w() if budget_w >= p.puissance_min_w() else 0.0
    i = min(_intensite(p, budget_w), p.intensite_max_a)
    return i * recharge.TENSION_V * p.phases if i >= p.intensite_min_a else 0.0


def decider(p: recharge.Profil, strategie: str, etat: EtatRecharge, v: Vehicule, reseau_w: float | None,
            pilotable: bool, pilotable_lent: bool, maintenant: float, local: datetime,
            heures_creuses: tuple[str, str] | None = None, appliquer: bool = True) -> DecisionRecharge:
    """Puissance que demanderait Ucan maintenant. `reseau_w` : soutirage positif, injection négative,
    recharge simulée NON comprise (elle n'est pas réellement commandée en simulation)."""
    def fin(puissance: float, contrainte: str, motif: str) -> DecisionRecharge:
        puissance = max(0.0, puissance)
        veto = _veto(p, etat, puissance, maintenant)
        if veto:
            puissance, contrainte, motif = etat.puissance_w, C_MATERIEL, veto
        changement = (puissance > 0) != etat.en_charge or abs(puissance - etat.puissance_w) >= recharge.TENSION_V
        if appliquer:
            etat.regler(puissance, maintenant)
        intensite = _intensite(p, puissance) if p.type == recharge.BORNE and puissance > 0 else None
        return DecisionRecharge(puissance, intensite, changement, contrainte, motif)

    if not p.pilotable or strategie == OBSERVER:
        return fin(0, C_STRATEGIE, "Recharge observée seulement : rien à piloter")
    if v.branche is False:
        return fin(0, C_VEHICULE, "Véhicule débranché")
    if v.soc is not None and v.soc >= v.cible:
        return fin(0, C_VEHICULE, f"Cible de {v.cible:.0f} % atteinte")

    if etat.derogation is not None and etat.derogation_jusqu_a is not None and maintenant >= etat.derogation_jusqu_a:
        etat.derogation = etat.derogation_jusqu_a = None
    derogation = etat.derogation
    modulee = p.modulable and pilotable
    plafond = p.plafond_w()
    maison_w = reseau_w if reseau_w is not None else None     # la recharge simulée n'y est pas
    permis = p.puissance_max_w()
    if plafond is not None and maison_w is not None:
        permis = min(permis, plafond - max(0.0, maison_w))
    plein = _palier(p, permis, p.modulable)
    motif_plafond = (f"plafond de soutirage {plafond:.0f} W, maison {max(0.0, maison_w):.0f} W"
                     if plafond is not None and maison_w is not None else "plafond de soutirage inconnu")

    if derogation is not None:
        fin_txt = datetime.fromtimestamp(etat.derogation_jusqu_a, local.tzinfo).strftime("%H:%M")
        if not derogation:
            return fin(0, C_DEROGATION, f"Recharge arrêtée par l'utilisateur jusqu'à {fin_txt}")
        if not plein:
            return fin(0, C_PLAFOND, f"Recharge immédiate demandée : impossible sous le {motif_plafond}")
        return fin(plein, C_DEROGATION, f"Recharge immédiate demandée jusqu'à {fin_txt} : {plein:.0f} W ({motif_plafond})")

    # Départ : temps nécessaire à pleine puissance permise
    manque = energie_manquante_kwh(v)
    if v.depart is not None and manque:
        reste_s = (v.depart - local).total_seconds()
        puissance_ref = plein or p.puissance_min_w()
        besoin_s = manque * 3.6e6 / puissance_ref if puissance_ref else float("inf")
        if 0 < reste_s <= besoin_s + MARGE_DEPART_S:
            if not plein:
                return fin(0, C_PLAFOND, f"Départ à {v.depart:%H:%M} : recharge impossible sous le {motif_plafond}")
            return fin(plein, C_DEPART, f"Départ à {v.depart:%H:%M} : {manque:.1f} kWh à prendre, "
                                        f"recharge à {plein:.0f} W ({motif_plafond})")

    creuses = heures_creuses is not None and dans_plage(local, *heures_creuses)
    if strategie in (HEURES_CREUSES, SURPLUS_PUIS_CREUSES) and creuses:
        if not plein:
            return fin(0, C_PLAFOND, f"Heures creuses : puissance indisponible sous le {motif_plafond}")
        return fin(plein, C_CREUSES, f"Heures creuses : recharge à {plein:.0f} W")
    if strategie == HEURES_CREUSES:
        return fin(0, C_STRATEGIE, "Hors heures creuses : attente")

    if strategie in (SURPLUS_SEUL, SURPLUS_PUIS_CREUSES, SURPLUS_PUIS_PROGRAMME):
        if reseau_w is None or not (pilotable or pilotable_lent):
            return fin(0, C_MESURE, "Mesure au point de raccordement indisponible : pas de recharge au soleil")
        surplus = -reseau_w
        if modulee:
            # Hystérésis : en charge, on garde l'intensité minimale tant que le manque reste sous 300 W.
            budget = surplus + (HYSTERESIS_W if etat.en_charge else 0.0)
            puissance = min(_palier(p, budget, True), plein if plein else 0.0)
            if puissance:
                return fin(puissance, C_SURPLUS, f"Surplus {surplus:.0f} W : recharge à {_intensite(p, puissance)} A")
            return fin(0, C_SURPLUS, f"Surplus {surplus:.0f} W insuffisant pour {p.puissance_min_w():.0f} W")
        seuil = p.puissance_min_w() - (HYSTERESIS_W if etat.en_charge else 0.0)
        if surplus >= seuil and plein:
            mesure = "" if pilotable else " (pince de la batterie : charge lente)"
            return fin(p.puissance_min_w(), C_SURPLUS, f"Surplus {surplus:.0f} W : recharge à {p.puissance_min_w():.0f} W{mesure}")
        return fin(0, C_SURPLUS, f"Surplus {surplus:.0f} W insuffisant pour {p.puissance_min_w():.0f} W")
    return fin(0, C_STRATEGIE, "Stratégie inconnue : rien")


def _veto(p: recharge.Profil, etat: EtatRecharge, puissance: float, maintenant: float) -> str | None:
    """Contraintes du matériel sur un passage marche ↔ arrêt (un changement d'intensité est libre)."""
    if (puissance > 0) == etat.en_charge or not etat.bascules:
        return None
    prise = p.type == recharge.PRISE
    marche_min = recharge.MARCHE_MIN_PRISE_S if prise else MARCHE_MIN_BORNE_S
    arret_min = recharge.ARRET_MIN_PRISE_S if prise else ARRET_MIN_BORNE_S
    bascules = recharge.BASCULES_PRISE_H if prise else BASCULES_BORNE_H
    duree = maintenant - etat.depuis
    if etat.en_charge and duree < marche_min:
        return f"Marche minimale de {marche_min // 60} min non atteinte"
    if not etat.en_charge and duree < arret_min:
        return f"Arrêt minimal de {arret_min // 60} min non atteint"
    if etat.bascules_derniere_heure(maintenant) >= bascules:
        return f"{bascules} bascules dans l'heure : état maintenu"
    return None


def prochain_depart(local: datetime, depart: str | None) -> datetime | None:
    """Prochaine occurrence de l'heure de départ « HH:MM » (aujourd'hui ou demain)."""
    if not depart:
        return None
    h, m = (int(x) for x in depart.split(":")[:2])
    d = local.replace(hour=h, minute=m, second=0, microsecond=0)
    return d if d > local else d + timedelta(days=1)


def deroger(etat: EtatRecharge, recharger: bool, heures: float, maintenant: float) -> None:
    """Recharge immédiate (True) ou arrêt (False) pendant 2, 4 ou 10 h ; la stratégie reprend seule ensuite."""
    if heures not in DEROGATIONS_H:
        raise ValueError(f"Dérogation de {heures} h : durées possibles {DEROGATIONS_H}")
    etat.derogation = recharger
    etat.derogation_jusqu_a = maintenant + heures * 3600


def lever_derogation(etat: EtatRecharge) -> None:
    etat.derogation = etat.derogation_jusqu_a = None
