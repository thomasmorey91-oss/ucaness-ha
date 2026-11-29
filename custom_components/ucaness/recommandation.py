"""Recharge recommandée par Ucan (lot 3) : la stratégie qui convient à CET utilisateur, expliquée.

Python pur, déterministe. À partir de ce que l'utilisateur a déclaré (profil de recharge neutre,
véhicule, kilomètres par jour, présence de la voiture, heure de départ) et de ce que la maison a
mesuré (surplus réellement injecté, contrat), Ucan propose une stratégie, la justifie, donne ses
hypothèses, ses alternatives et des conseils d'équipement. Comme un conseiller : il raisonne à
voix haute, il ne décide rien. Rien n'est commandé ; l'utilisateur choisit.

Le texte est rédigé ici (français) pour que la conversation d'Ucan le reprenne tel quel ; chaque
élément porte aussi une clé stable pour d'autres langues.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import time
from typing import Any

from .recharge import AUCUN, BORNE, PRISE, SUIVI, TENSION_V, Profil

# Stratégies proposées
OBSERVER = "observer"                    # rien à piloter : on mesure, on apprend
SURPLUS_SEUL = "surplus_seul"            # le soleil suffit, filet de sécurité avant le départ
SURPLUS_PUIS_CREUSES = "surplus_puis_creuses"
HEURES_CREUSES = "heures_creuses"
SURPLUS_PUIS_PROGRAMME = "surplus_puis_programme"   # contrat sans heures creuses : soleil d'abord, le reste avant le départ
TITRES = {
    OBSERVER: "Observer la recharge et apprendre vos habitudes",
    SURPLUS_SEUL: "Recharger au soleil, avec un complément de sécurité avant le départ",
    SURPLUS_PUIS_CREUSES: "Soleil d'abord, complément en heures creuses",
    HEURES_CREUSES: "Recharger en heures creuses",
    SURPLUS_PUIS_PROGRAMME: "Soleil d'abord, complément programmé avant le départ",
}

# Hypothèses de part de surplus captée (seuil de démarrage) et de présence : validées par Thomas
# le 29/11/2026. À revoir avec les mesures réelles de recharge.
PRESENCES = ("journee", "soir", "variable")   # voiture à la maison en journée (semaine), le soir seulement, variable
PART_PRESENCE = {"journee": 1.0, "soir": 2 / 7, "variable": 0.5}   # part des jours où le surplus de journée est accessible
RENDEMENT = 0.90
CONSO_DEFAUT_KWH_100 = 17.0
CIBLE_QUOTIDIENNE = 80
RESERVE = 20


@dataclass
class Vehicule:
    capacite_kwh: float | None = None
    ac_kw: float | None = None
    phases: int | None = None
    conso_kwh_100km: float | None = None


@dataclass
class Maison:
    surplus_kwh_j: float | None = None        # injection moyenne mesurée (après la batterie de la maison)
    jours_mesures: int = 0
    heures_creuses: tuple[time, time] | None = None
    prix_hp: float | None = None
    prix_hc: float | None = None
    prix_injection: float | None = None
    batterie_maison: bool = False


@dataclass
class Usage:
    km_jour: float | None = None
    presence: str | None = None
    depart: time | None = None


@dataclass
class Recommandation:
    strategie: str
    titre: str
    resume: str
    puissance_max_w: float | None = None
    seuil_demarrage_w: float | None = None
    besoin_kwh_j: float | None = None
    couverture_solaire: float | None = None     # part du besoin couverte par le surplus (estimée)
    cible_pct: int = CIBLE_QUOTIDIENNE
    reserve_pct: int = RESERVE
    depart: str | None = None
    niveau: str = "observation"
    preserver_batterie_maison: bool = True
    gain_euros_an: tuple[float, float] | None = None
    motifs: list[str] = field(default_factory=list)
    conseils: list[dict[str, str]] = field(default_factory=list)
    alternatives: list[dict[str, str]] = field(default_factory=list)
    hypotheses: list[str] = field(default_factory=list)
    manquants: list[str] = field(default_factory=list)

    def vers_dict(self) -> dict[str, Any]:
        d = asdict(self)
        if self.gain_euros_an:
            d["gain_euros_an"] = {"bas": round(self.gain_euros_an[0]), "haut": round(self.gain_euros_an[1])}
        if self.couverture_solaire is not None:
            d["couverture_solaire"] = round(self.couverture_solaire, 2)
        for cle in ("puissance_max_w", "seuil_demarrage_w"):
            if d[cle] is not None:
                d[cle] = round(d[cle])
        if d["besoin_kwh_j"] is not None:
            d["besoin_kwh_j"] = round(d["besoin_kwh_j"], 1)
        return d


def _duree_h(debut: time, fin: time) -> float:
    d = (fin.hour * 60 + fin.minute) - (debut.hour * 60 + debut.minute)
    return (d % 1440) / 60


def _kw(w: float) -> str:
    return f"{w / 1000:.1f}".replace(".", ",") + " kW"


def recommander(profil: Profil, vehicule: Vehicule, usage: Usage, maison: Maison) -> Recommandation:
    manquants: list[str] = []
    motifs: list[str] = []
    conseils: list[dict[str, str]] = []
    hypotheses: list[str] = []

    # ------------------------------------------------------------ rien à piloter
    if profil.type in (AUCUN, SUIVI):
        r = Recommandation(OBSERVER, TITRES[OBSERVER], "", niveau="observation")
        if profil.type == AUCUN:
            r.resume = "Pas de recharge déclarée à la maison : Ucan n'a rien à piloter pour l'instant."
        else:
            r.resume = ("La recharge est mesurée mais pas commandable : Ucan l'observe, apprend vos habitudes "
                        "et chiffre ce qu'un pilotage rapporterait.")
            conseils.append({"cle": "rendre_pilotable", "texte": "Une prise commandée ou une borne pilotable "
                             "permettrait de recharger sur le surplus solaire."})
        r.conseils = conseils
        return r

    # ------------------------------------------------------------ puissance réellement disponible
    phases_vehicule = vehicule.phases or 1
    if profil.type == BORNE:
        phases_eff = min(profil.phases, phases_vehicule) if vehicule.phases else profil.phases
        p_max = profil.intensite_max_a * TENSION_V * phases_eff
        p_min = profil.intensite_min_a * TENSION_V * phases_eff if profil.modulable else p_max
        if profil.phases == 3 and vehicule.phases == 1:
            motifs.append("La voiture ne charge que sur une phase : la borne triphasée travaille en monophasé, "
                          "ce qui abaisse le seuil de démarrage (bon pour le surplus).")
        if profil.phases == 3 and phases_vehicule == 3 and profil.modulable:
            conseils.append({"cle": "commutation_1p3p", "texte": "En triphasé, la recharge ne démarre qu'à partir "
                             f"de {_kw(p_min)} de surplus. Si la borne sait passer en monophasé, le seuil tombe "
                             f"à {_kw(profil.intensite_min_a * TENSION_V)}."})
    else:
        p_max = p_min = profil.puissance_prise_w
        if profil.modulable:
            p_min = 6 * TENSION_V
    if vehicule.ac_kw:
        p_max = min(p_max, vehicule.ac_kw * 1000)
        p_min = min(p_min, p_max)
    else:
        manquants.append("puissance de charge du véhicule")
    plafond = profil.plafond_w()
    if plafond:
        p_max = min(p_max, plafond)
        if profil.puissance_max_w() > plafond:
            motifs.append(f"La recharge sera plafonnée à {_kw(plafond)} pour ne pas dépasser la puissance souscrite.")
    elif profil.type in (BORNE, PRISE):
        manquants.append("puissance souscrite")

    # ------------------------------------------------------------ besoin et soleil
    conso = vehicule.conso_kwh_100km or CONSO_DEFAUT_KWH_100
    if not vehicule.conso_kwh_100km:
        hypotheses.append(f"Consommation du véhicule supposée à {CONSO_DEFAUT_KWH_100:g} kWh/100 km")
    besoin = None
    if usage.km_jour:
        besoin = usage.km_jour * conso / 100 / RENDEMENT
    else:
        manquants.append("kilomètres par jour")
    presence = usage.presence if usage.presence in PRESENCES else "variable"
    if usage.presence not in PRESENCES:
        manquants.append("présence de la voiture en journée")
    if p_min <= 1500:
        captation = 1.0
    elif p_min <= 3700:
        captation = 0.7
    else:
        captation = 0.4
    hypotheses.append(f"Part du surplus captée avec un seuil de démarrage de {_kw(p_min)} : {captation:.0%}")
    surplus_utile = None
    if maison.surplus_kwh_j is not None and maison.jours_mesures >= 14:
        surplus_utile = maison.surplus_kwh_j * PART_PRESENCE[presence] * captation
        hypotheses.append(f"Surplus mesuré {maison.surplus_kwh_j:.1f} kWh/j sur {maison.jours_mesures} jours "
                          "(après la batterie de la maison), sans correction de saison")
    else:
        manquants.append("14 jours de mesures du surplus")
    couverture = None
    if besoin and surplus_utile is not None:
        couverture = min(1.0, surplus_utile / besoin)

    # ------------------------------------------------------------ choix de la stratégie
    creuses = maison.heures_creuses is not None and maison.prix_hc is not None
    if couverture is not None and couverture >= 0.8:
        strategie = SURPLUS_SEUL
        motifs.insert(0, f"Le surplus solaire couvre environ {couverture:.0%} de vos besoins quotidiens.")
    elif couverture is not None and couverture >= 0.2:
        strategie = SURPLUS_PUIS_CREUSES if creuses else SURPLUS_PUIS_PROGRAMME
        motifs.insert(0, f"Le soleil couvre environ {couverture:.0%} du besoin ; le reste est complété "
                         + ("en heures creuses." if creuses else "avant le départ, au moment le moins cher."))
    elif creuses:
        strategie = HEURES_CREUSES
        motifs.insert(0, "Le surplus disponible quand la voiture est là est faible : les heures creuses sont "
                         "la source la moins chère." if couverture is not None else
                         "En attendant assez de mesures, les heures creuses sont le choix le plus sûr.")
    else:
        strategie = SURPLUS_PUIS_PROGRAMME
        motifs.insert(0, "Sans heures creuses, Ucan prend le surplus quand il y en a et complète avant le départ.")

    if creuses and besoin:
        energie_hc = p_max * _duree_h(*maison.heures_creuses) / 1000
        if energie_hc < besoin:
            conseils.append({"cle": "puissance_insuffisante", "texte": f"En heures creuses, l'équipement charge "
                             f"au plus {energie_hc:.0f} kWh pour un besoin de {besoin:.0f} kWh par jour : "
                             "une prise renforcée ou une borne plus puissante serait utile."})
    if profil.type == PRISE and profil.type_prise == "classique":
        conseils.append({"cle": "prise_classique", "texte": "Une prise classique n'est pas faite pour des recharges "
                         "longues et répétées : une prise renforcée ou une borne est plus sûre (avis d'un électricien)."})
    if profil.type == PRISE and not profil.modulable:
        motifs.append(f"La prise charge en tout-ou-rien à {_kw(p_max)} : Ucan ne la lance que si le surplus couvre "
                      "cette puissance pendant quelques minutes.")
        if profil.reprise_apres_coupure is not True:
            conseils.append({"cle": "reprise", "texte": "Vérifiez que la voiture reprend seule la charge après une "
                             "coupure : sinon le pilotage par la prise peut laisser la voiture non chargée."})
    if not profil.puissance:
        conseils.append({"cle": "mesure", "texte": "Une mesure de la puissance de recharge permettrait de vérifier "
                         "chaque ordre et d'apprendre vos habitudes plus vite."})
    if maison.batterie_maison:
        motifs.append("La batterie de la maison n'est pas vidée dans la voiture : elle reste pour la maison le soir.")

    # ------------------------------------------------------------ gain estimé
    gain = None
    if couverture is not None and besoin and maison.prix_injection is not None:
        prix_evite = maison.prix_hc if creuses else maison.prix_hp
        if prix_evite is not None:
            kwh_an = besoin * couverture * 365
            ecart = prix_evite - maison.prix_injection
            if ecart > 0:
                gain = (kwh_an * ecart * 0.7, kwh_an * ecart)
                hypotheses.append(f"Gain : kWh solaires mis dans la voiture × (prix évité − revente), "
                                  "fourchette basse à 70 % pour les jours où la voiture est absente")

    # ------------------------------------------------------------ alternatives
    alternatives = []
    for alt in (SURPLUS_SEUL, SURPLUS_PUIS_CREUSES, HEURES_CREUSES, SURPLUS_PUIS_PROGRAMME):
        if alt == strategie or (alt in (SURPLUS_PUIS_CREUSES, HEURES_CREUSES) and not creuses):
            continue
        pour, contre = {
            SURPLUS_SEUL: ("Coût le plus bas", "Charge incertaine les jours sans soleil"),
            SURPLUS_PUIS_CREUSES: ("Bon compromis coût et sécurité", "Une partie achetée au réseau"),
            HEURES_CREUSES: ("Charge garantie chaque matin", "Le surplus solaire part sur le réseau"),
            SURPLUS_PUIS_PROGRAMME: ("Soleil d'abord sans heures creuses", "Complément au prix plein"),
        }[alt]
        alternatives.append({"strategie": alt, "titre": TITRES[alt], "pour": pour, "contre": contre})

    depart = usage.depart.strftime("%H:%M") if usage.depart else None
    if not depart:
        manquants.append("heure de départ habituelle")
    resume = TITRES[strategie]
    if besoin:
        resume += f" : environ {besoin:.0f} kWh par jour"
        resume += f", dont {couverture:.0%} au soleil" if couverture is not None else ""
        resume += f", {CIBLE_QUOTIDIENNE} % visés au départ" + (f" de {depart}" if depart else "") + "."
    else:
        resume += "."
    return Recommandation(
        strategie, TITRES[strategie], resume, puissance_max_w=p_max, seuil_demarrage_w=p_min,
        besoin_kwh_j=besoin, couverture_solaire=couverture, depart=depart,
        preserver_batterie_maison=True, gain_euros_an=gain, motifs=motifs, conseils=conseils,
        alternatives=alternatives, hypotheses=hypotheses, manquants=manquants,
    )
