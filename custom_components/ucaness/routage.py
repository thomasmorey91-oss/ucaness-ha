"""Routage du surplus vers les usages (lot 2) : une boucle de décision par site.

Python pur, sans Home Assistant. `decider()` reçoit les charges, leur état, la mesure au point
de raccordement (mesure.py) et l'heure ; elle rend UNE décision par charge, avec son motif.
Elle ne commande rien : l'appelant décide d'envoyer (mode réel) ou seulement de journaliser
(simulation, 7 jours avant toute activation, journal.py).

Ordre d'arbitrage (plan d'intégration, règle commune 1) :
1. contraintes du matériel : durées minimales de marche et d'arrêt, bascules par heure ;
2. arrêt ou dérogation de l'utilisateur, mode Manuel ;
3. programme horaire (mode Programmé) ;
4. surplus mesuré, réparti par priorité (mode Surplus) ;
5. coût (lots suivants).
Une mesure inutilisable (périmée, inversée…) coupe les charges en mode Surplus : repli prévu,
motif journalisé.

Modèle d'une charge à relais (tout-ou-rien) : elle démarre quand le surplus disponible couvre
sa part solaire cible, et reste en marche tant que la couverture ne tombe pas sous cette part
moins l'hystérésis (variation significative, 300 W par défaut).
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, time as dtime, timedelta
from typing import Iterable

from .textes import Texte, t

ARRET = "arret"
MANUEL = "manuel"
SURPLUS = "surplus"
PROGRAMME = "programme"
MODES = (ARRET, MANUEL, SURPLUS, PROGRAMME)

DEROGATIONS_H = (2, 4, 10)
LENTE_S = 600

# Contraintes qui ont fixé la décision (journal et explication à l'utilisateur).
C_MATERIEL = "materiel"
C_UTILISATEUR = "utilisateur"
C_DEROGATION = "derogation"
C_PROGRAMME = "programme"
C_SURPLUS = "surplus"
C_MESURE = "mesure"
C_PLAGE = "plage"
C_COMPLEMENT = "complement"
SATISFAIT_PART = 0.10     # puissance mesurée sous 10 % du nominal en marche : thermostat coupé


def _heure(texte: str) -> dtime:
    h, m = str(texte).split(":")[:2]
    return dtime(int(h), int(m))


def dans_plage(instant: datetime, debut: str, fin: str) -> bool:
    """Plage horaire « HH:MM »–« HH:MM », éventuellement à cheval sur minuit."""
    t, d, f = instant.time(), _heure(debut), _heure(fin)
    return d <= t < f if d <= f else (t >= d or t < f)


@dataclass(frozen=True)
class Charge:
    id: str                               # entité de commande (relais)
    nom: str
    priorite: int                         # 1 = la plus prioritaire
    puissance_w: float                    # puissance nominale
    mode: str = SURPLUS
    part_solaire: float = 1.0             # 1 : 100 % du surplus requis ; 0,5 : la moitié peut venir du réseau
    plage: tuple[str, str] | None = None  # créneau autorisé (Surplus), None = toute la journée
    programme: tuple[tuple[str, str], ...] = ()   # créneaux de marche (Programmé)
    marche_min_s: float = 300
    arret_min_s: float = 300
    bascules_max_h: int = 6
    complement: tuple[str, str] | None = None     # créneau heures creuses de complément (ballon)
    objectif_s: float = 0.0                       # chauffe visée par jour, à défaut de mesure d'eau chaude

    @property
    def lente(self) -> bool:
        """Charge lente (marche et arrêt minimaux d'au moins 10 min) : la pince de l'UHome lue par le
        cloud lui suffit (mesure.Mesure.pilotable_lent)."""
        return self.marche_min_s >= LENTE_S and self.arret_min_s >= LENTE_S


@dataclass
class EtatCharge:
    allumee: bool = False
    depuis: float = 0.0                   # heure Unix du dernier changement
    bascules: deque = field(default_factory=lambda: deque(maxlen=64))
    derogation: bool | None = None        # état imposé par l'utilisateur
    derogation_jusqu_a: float | None = None
    puissance_mesuree_w: float | None = None      # mesure de la charge (facultative)
    marche_cumul_s: float = 0.0                   # chauffe effective depuis la fin du dernier complément
    dernier_calcul: float | None = None
    en_complement: bool = False
    besoin_complement: bool | None = None         # fixé par l'analyse d'eau chaude, sinon objectif_s
    sur_surplus: bool = False                     # en marche par décision du surplus (dernière décision)
    solaire_kwh: float = 0.0                      # cumul : énergie prise au surplus (suivi après l'ajout)
    energie_kwh: float = 0.0                      # cumul : énergie totale de la charge

    def satisfaite(self, charge: "Charge") -> bool:
        """En marche mais la charge ne consomme plus (thermostat du ballon coupé)."""
        return (self.allumee and self.puissance_mesuree_w is not None
                and self.puissance_mesuree_w < SATISFAIT_PART * charge.puissance_w)

    def cumuler(self, charge: "Charge", maintenant: float) -> None:
        """Temps de chauffe et énergie depuis le dernier calcul (10 min au plus, pour ne pas compter
        une coupure). Énergie : la mesure de la charge si elle existe, sinon sa puissance nominale ;
        part solaire : la part minimale du surplus exigée par la charge (part_solaire) quand elle est
        en marche sur décision du surplus."""
        if self.dernier_calcul is not None and self.allumee and not self.satisfaite(charge):
            duree = max(0.0, min(maintenant - self.dernier_calcul, 600.0))
            self.marche_cumul_s += duree
            puissance = charge.puissance_w if self.puissance_mesuree_w is None else max(0.0, self.puissance_mesuree_w)
            kwh = puissance * duree / 3.6e6
            self.energie_kwh += kwh
            if self.sur_surplus:
                self.solaire_kwh += kwh * charge.part_solaire
        self.dernier_calcul = maintenant

    def basculer(self, allumee: bool, maintenant: float) -> None:
        if allumee != self.allumee:
            self.allumee = allumee
            self.depuis = maintenant
            self.bascules.append(maintenant)

    def bascules_derniere_heure(self, maintenant: float) -> int:
        return sum(1 for t in self.bascules if maintenant - t < 3600)


@dataclass(frozen=True)
class Decision:
    charge: str
    allumer: bool
    changement: bool
    contrainte: str
    motif: str                            # en clair, pour le journal et l'écran


def deroger(etat: EtatCharge, allumee: bool, heures: float, maintenant: float) -> None:
    """Dérogation temporisée (2 h, 4 h, 10 h) ; le mode de la charge reprend seul à l'échéance."""
    if heures not in DEROGATIONS_H:
        raise ValueError(f"Dérogation de {heures} h : durées possibles {DEROGATIONS_H}")
    etat.derogation = allumee
    etat.derogation_jusqu_a = maintenant + heures * 3600


def lever_derogation(etat: EtatCharge) -> None:
    etat.derogation = None
    etat.derogation_jusqu_a = None


def _souhait(charge: Charge, etat: EtatCharge, maintenant: float, local: datetime,
             mesure_ok: bool) -> tuple[bool | None, str, str]:
    """État voulu hors surplus : (allumer, contrainte, motif). None = à décider par le surplus."""
    if etat.derogation is not None:
        if etat.derogation_jusqu_a is not None and maintenant >= etat.derogation_jusqu_a:
            lever_derogation(etat)
        else:
            fin = datetime.fromtimestamp(etat.derogation_jusqu_a or maintenant, local.tzinfo).strftime("%H:%M")
            return etat.derogation, C_DEROGATION, t("r_derogation", fin=fin)
    if charge.mode == ARRET:
        return False, C_UTILISATEUR, t("r_mode_arret")
    if charge.mode == MANUEL:
        return etat.allumee, C_UTILISATEUR, t("r_mode_manuel")
    if charge.mode == PROGRAMME:
        actif = any(dans_plage(local, d, f) for d, f in charge.programme)
        return actif, C_PROGRAMME, t("r_programme_dans" if actif else "r_programme_hors")
    if charge.complement:
        dedans = dans_plage(local, *charge.complement)
        if etat.en_complement and not dedans:
            etat.marche_cumul_s = 0.0            # nouvelle journée de chauffe
        etat.en_complement = dedans
        if dedans:
            if etat.satisfaite(charge):
                return False, C_COMPLEMENT, t("r_complement_chaud")
            besoin = etat.besoin_complement
            if besoin is None:
                besoin = etat.marche_cumul_s < charge.objectif_s
                motif = t("r_complement_objectif", fait=round(etat.marche_cumul_s / 3600, 1),
                          vise=round(charge.objectif_s / 3600, 1))
            else:
                motif = t("r_complement_besoin" if besoin else "r_complement_couvert")
            if besoin:
                return True, C_COMPLEMENT, motif
            return False, C_COMPLEMENT, motif if etat.besoin_complement is not None else t("r_complement_atteint")
    if charge.plage and not dans_plage(local, *charge.plage):
        return False, C_PLAGE, t("r_hors_creneau", debut=charge.plage[0], fin=charge.plage[1])
    if not mesure_ok:
        return False, C_MESURE, t("r_mesure_absente")
    return None, C_SURPLUS, ""


def _contraintes_materiel(charge: Charge, etat: EtatCharge, voulu: bool, maintenant: float) -> str | None:
    """Motif qui interdit de changer d'état maintenant, ou None."""
    if voulu == etat.allumee:
        return None
    duree = maintenant - etat.depuis
    if etat.allumee and duree < charge.marche_min_s:
        return t("r_marche_min", min=int(charge.marche_min_s // 60))
    if not etat.allumee and etat.bascules and duree < charge.arret_min_s:
        return t("r_arret_min", min=int(charge.arret_min_s // 60))
    if etat.bascules_derniere_heure(maintenant) >= charge.bascules_max_h:
        return t("r_bascules", n=charge.bascules_max_h)
    return None


def decider(charges: Iterable[Charge], etats: dict[str, EtatCharge], reseau_w: float | None,
            pilotable: bool, maintenant: float, local: datetime, hysteresis_w: float = 300.0,
            appliquer: bool = True, pilotable_lent: bool | None = None) -> list[Decision]:
    """Une décision par charge.

    `reseau_w` : puissance mesurée au point de raccordement (soutirage positif, injection négative),
    charges en marche comprises. Le budget réparti est l'injection mesurée (−reseau_w, négative en
    cas de soutirage) PLUS la puissance des charges déjà en marche sur le surplus. appliquer=True met à jour les états
    (l'appelant fait de même en simulation : l'état simulé est celui qu'on aurait obtenu).
    pilotable_lent : mesure suffisante pour les charges lentes seulement (pince de l'UHome) ; par
    défaut, celle des autres charges.
    """
    charges = sorted(charges, key=lambda c: (c.priorite, c.id))
    for c in charges:
        etats.setdefault(c.id, EtatCharge(depuis=maintenant - max(c.marche_min_s, c.arret_min_s)))
    for c in charges:
        etats[c.id].cumuler(c, maintenant)
    lent_ok = pilotable if pilotable_lent is None else pilotable_lent
    souhaits = {
        c.id: _souhait(c, etats[c.id], maintenant, local,
                       reseau_w is not None and (pilotable or (c.lente and lent_ok)))
        for c in charges
    }

    def puissance(c: Charge) -> float:
        """Puissance réellement prise : la mesure si elle existe (thermostat coupé : 0), sinon le nominal."""
        mesuree = etats[c.id].puissance_mesuree_w
        return c.puissance_w if mesuree is None else max(0.0, mesuree)

    budget = -(reseau_w or 0.0) + sum(
        puissance(c) for c in charges if etats[c.id].allumee and souhaits[c.id][0] is None)
    decisions: list[Decision] = []
    for c in charges:
        etat = etats[c.id]
        voulu, contrainte, motif = souhaits[c.id]
        if voulu is None:
            besoin = c.part_solaire * c.puissance_w
            seuil = besoin - hysteresis_w if etat.allumee else besoin
            voulu = budget >= seuil
            if voulu and etat.satisfaite(c):
                budget += c.puissance_w          # rendu ci-dessous : la charge ne prend rien
                motif_satisfait = t("r_thermostat")
            else:
                motif_satisfait = None
            motif = motif_satisfait or t("r_surplus_ok" if voulu else "r_surplus_insuffisant",
                                         dispo=round(budget), besoin=round(besoin), priorite=c.priorite)
        # Le matériel passe en premier, y compris avant un arrêt ou une dérogation : la demande de
        # l'utilisateur s'applique dès que la durée minimale est atteinte (quelques minutes).
        veto = _contraintes_materiel(c, etat, voulu, maintenant)
        if veto:
            voulu, contrainte, motif = etat.allumee, C_MATERIEL, veto
        if voulu and souhaits[c.id][0] is None:
            budget -= c.puissance_w   # satisfaite : compensé plus haut, la mesure réelle reste dans reseau_w
        changement = voulu != etat.allumee
        if appliquer:
            etat.basculer(voulu, maintenant)
            etat.sur_surplus = bool(voulu) and contrainte == C_SURPLUS
        decisions.append(Decision(c.id, voulu, changement, contrainte, motif))
    return decisions


def prochaine_action(charge: Charge, etat: EtatCharge, local: datetime) -> Texte | None:
    """Prochain changement prévu, en clair (affichage) ; None si rien de prévu."""
    if etat.derogation is not None and etat.derogation_jusqu_a is not None:
        fin = datetime.fromtimestamp(etat.derogation_jusqu_a, local.tzinfo).strftime("%H:%M")
        return t("p_fin_derogation", fin=fin)
    if charge.mode == PROGRAMME and charge.programme:
        bornes = sorted({b for p in charge.programme for b in p})
        prochaine = next((b for b in bornes if _heure(b) > local.time()), bornes[0])
        return t("p_programme", heure=prochaine)
    if charge.mode != SURPLUS:
        return None
    if charge.complement and not dans_plage(local, *charge.complement):
        return t("p_complement", heure=charge.complement[0])
    if charge.plage and not dans_plage(local, *charge.plage):
        return t("p_creneau", heure=charge.plage[0])
    return t("p_surplus")
